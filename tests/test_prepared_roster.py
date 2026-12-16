import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from uuid import uuid4

from device_identity import Identity
from platform_client import Platform
from prepared_roster import PreparedRoster
from manual_match import ManualMatch


class PreparedRosterTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)/'roster.json'
        self.identity = Identity(Path(folder.name)/'identity.json')
        self.identity.save('Court one')
        self.identity.update(platformEnabled=True, setupComplete=True)
        self.platform = Platform(self.identity, 'https://example.invalid')
        self.roster = self.platform.roster = self.reopen()
        self.match = str(uuid4())
        self.assignment = dict(kind='MATCH', matchId=self.match, offlineRoster=True)
        self.control = dict(baseAssignment=self.assignment, effectiveMatchId=self.match)
        self.status = dict(id=self.identity.public()['id'], lifecycle='REGISTERED', revision=3,
                           owner=dict(realm='local', subject='owner'), desiredControl=self.control)
        team = dict(id=str(uuid4()), name='Home', players=[dict(id=str(uuid4()), playerNumber=4,
                    displayName='Player A', ignored='private')])
        self.snapshot = dict(matchId=self.match, participants=dict(teamA=team, teamB=dict(id=str(uuid4()), name='Away', players=[])))

    def reopen(self):
        return PreparedRoster(self.path, self.identity, self.platform.base)

    def test_number_only_players_recorded_against_bound_team(self):
        player = self.snapshot['participants']['teamA']['players'][0]
        player['displayName'] = None
        self.snapshot['participants']['teamB']['players'] = [
            dict(id=str(uuid4()),playerNumber=4,displayName='  ')]
        self.assignment['protocolUpload'] = True
        self.platform.accept(self.status)
        self.roster.refresh(lambda *_: self.snapshot | dict(uploadGrantId=str(uuid4())))
        binding = self.roster.binding(self.match)
        self.assertEqual([t['players'][0]['displayName'] for t in binding['teams']], ['', ''])
        manual = ManualMatch(self.path.with_name('manual-match.json'))
        manual.command(dict(action='reset',revision=0),binding)
        goal = dict(action='goal',revision=1,team=0,delta=1,playerId=player['id'],number=88)
        with self.assertRaises(ValueError):
            manual.command(goal | dict(team=1))
        manual.command(goal)
        manual.command(dict(action='penalty',team=0,revision=2,playerId=player['id']))
        events = manual.journal.events(manual.game_id,0)['events']
        for event in events[1:]:
            self.assertEqual(event['details']['number'],4)
            self.assertEqual(event['details']['playerId'],player['id'])

    def test_assigned_game_retries_same_events_after_restart_and_reassignment(self):
        manual_path = self.path.with_name('manual-match.json')
        manual = ManualMatch(manual_path)
        self.assignment['protocolUpload'] = True
        grant = str(uuid4())
        self.platform.accept(self.status)
        self.roster.refresh(lambda *_: self.snapshot | dict(uploadGrantId=grant))
        value = manual.command(dict(action='reset',revision=0),self.roster.binding(self.match))
        self.assertEqual(value['settings']['teamA'],'Home')
        manual.command(dict(action='goal',revision=1,team=0,delta=1))
        # Resetting would discard the scorer's chance to submit a final result.
        with self.assertRaises(ValueError):
            manual.command(dict(action='reset',revision=2))
        manual.command(dict(action='finish',revision=2))
        manual.command(dict(action='reset',revision=3))
        self.platform.journal = ManualMatch(manual_path).journal
        self.platform.accept(self.status | dict(desiredControl=None))
        self.platform.request = Mock(side_effect=TimeoutError())
        self.platform.upload_once()
        sent = self.platform.request.call_args.args[2]
        self.assertEqual([e['action'] for e in sent['events']],['open','goal'])
        self.assertEqual(sent['grantId'],grant)
        answer = dict(localGameId=sent['localGameId'],matchId=self.match,acknowledged=2)
        self.platform.request = Mock(return_value=answer)
        self.platform.upload_once()
        self.assertEqual(self.platform.request.call_args.args[2],sent)
        self.platform.request.return_value=answer | dict(acknowledged=4)
        self.platform.upload_once()
        self.assertEqual([e['action'] for e in self.platform.request.call_args.args[2]['events']],['finish','archive'])
        self.assertEqual(self.platform.journal.pending(self.roster.device_scope(),3),[])

    def test_roster_alone_never_enables_upload(self):
        self.platform.accept(self.status)
        self.roster.refresh(lambda *_: self.snapshot | dict(uploadGrantId=str(uuid4())))
        self.assertFalse(self.roster.public()['canUpload'])
        with self.assertRaises(ValueError):
            self.roster.binding(self.match)

    def test_scoped_download_and_offline_restart(self):
        self.platform.accept(self.status)
        get = Mock(return_value=self.snapshot)
        self.roster.refresh(get)
        get.assert_called_once_with('GET', '/matches/'+self.match+'/roster')
        roster = self.roster.public()
        self.assertEqual(self.reopen().public(), roster)
        self.assertNotIn('private', self.path.read_text())
        self.assertNotIn(self.identity.snapshot()['credential'], self.path.read_text())
        self.assertEqual(roster['teams'][0]['players'][0]['playerNumber'], 4)
        self.control['effectiveMatchId'] = None
        self.platform.accept(self.status)
        self.roster.refresh(get)
        self.assertEqual(get.call_count, 2)
        self.assertEqual(self.roster.public(), roster)
        self.assignment.pop('offlineRoster')
        self.platform.accept(self.status)
        self.assertIsNone(self.reopen().public())

    def test_unrelated_or_late_snapshot_cannot_replace_assignment(self):
        self.platform.accept(self.status)
        with self.assertRaises(ValueError):
            self.roster.refresh(lambda *_: self.snapshot | dict(matchId=str(uuid4())))
        def reassign(*_):
            self.status['owner'] = None
            self.platform.accept(self.status)
            return self.snapshot
        self.roster.refresh(reassign)
        self.assertIsNone(self.roster.public())
        self.assertFalse(self.path.exists())

    def test_local_disable_and_ownership_epoch(self):
        self.platform.accept(self.status)
        self.roster.refresh(lambda *_:self.snapshot)
        self.status['revision'] += 1
        self.platform.accept(self.status)
        self.assertIsNone(self.roster.public())
        self.roster.refresh(lambda *_:self.snapshot)
        self.platform.request = Mock()
        self.platform.disable()
        self.assertIsNone(self.reopen().public())

    def test_disconnect_preserves_last_copy_and_denied_grant_removes_it(self):
        self.platform.accept(self.status)
        self.roster.refresh(lambda *_: self.snapshot)
        saved = self.roster.public()
        with self.assertRaises(TimeoutError):
            self.roster.refresh(Mock(side_effect=TimeoutError()))
        self.assertEqual(self.reopen().public(), saved)
        self.roster.deny_roster('/matches/' + str(uuid4()) + '/roster')
        self.assertEqual(self.roster.public(), saved)
        self.roster.deny_roster('/matches/' + self.match + '/roster')
        self.assertIsNone(self.reopen().public())

    def test_heartbeat_prepares_during_local_takeover(self):
        self.control.update(effectiveMatchId=None, state='LOCAL_CONTROL')
        self.platform.ensure_registration = Mock()
        self.platform.request = Mock(side_effect=[self.status, self.snapshot])
        self.platform.tick()
        self.assertEqual([call.args[1] for call in self.platform.request.call_args_list],
                         ['/heartbeat', '/matches/' + self.match + '/roster'])
        self.assertEqual(self.reopen().public()['matchId'], self.match)
