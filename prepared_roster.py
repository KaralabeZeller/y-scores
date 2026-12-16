"""Private offline copy of the explicitly assigned match participants."""
import copy
import hashlib
import json
import threading
from datetime import datetime, timezone
from uuid import UUID

from device_identity import protected_write


def participant_team(team):
    players = team['players']
    if not isinstance(players, list) or len(players) > 256:
        raise ValueError('Invalid roster size')
    cleaned = []
    for player in players:
        number = player.get('playerNumber')
        if number is not None and type(number) is not int:
            raise ValueError('Invalid shirt number')
        # Shirt-number-only registrations have no display name in Y-Sports.
        name = player.get('displayName')
        if name is None or (isinstance(name, str) and not name.strip()):
            name = ''
        else:
            name = label(name)
        cleaned.append(dict(id=str(UUID(player['id'])), playerNumber=number, displayName=name))
    return dict(id=str(UUID(team['id'])), name=label(team['name']), players=cleaned)


def label(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 256:
        raise ValueError('Invalid participant name')
    return value


class PreparedRoster:
    def __init__(self, path, identity, origin):
        self.path = path
        self.identity = identity
        self.origin = origin
        self.lock = threading.RLock()
        self.target = None
        self.saved = None
        if path.exists():
            try:
                cached = json.loads(path.read_text(encoding='utf-8'))
                if self.device_scope() and cached['scope']['device'] == self.device_scope():
                    self.saved = cached
                else:
                    self.clear()
            except (TypeError, KeyError, ValueError):
                self.clear()

    def device_scope(self):
        identity = self.identity.snapshot()
        if identity['locked'] and identity['platformEnabled'] and identity['setupComplete']:
            return hashlib.sha256(json.dumps([self.origin, identity['id'], identity['credential']]).encode()).hexdigest()

    def clear(self):
        with self.lock:
            self.saved = self.target = None
            self.path.unlink(missing_ok=True)

    def observe(self, status):
        with self.lock:
            control = status.get('desiredControl') or {}
            assignment = control.get('baseAssignment') or {}
            owner = status.get('owner') or {}
            device = self.device_scope()
            if not (device and status['lifecycle'] == 'REGISTERED' and owner.get('realm') and owner.get('subject')
                    and assignment.get('kind') == 'MATCH' and assignment.get('offlineRoster') is True):
                self.clear()
                return
            match_id = str(UUID(assignment['matchId']))
            scope = dict(device=device, realm=owner['realm'], subject=owner['subject'],
                         ownershipRevision=status['revision'], matchId=match_id)
            if assignment.get('protocolUpload') is True:
                scope['protocolUpload'] = True
            if self.saved and self.saved['scope'] != scope:
                self.clear()
            self.target = scope

    def deny_roster(self, path):
        with self.lock:
            if self.target and path == '/matches/' + self.target['matchId'] + '/roster':
                self.clear()

    def refresh(self, request):
        with self.lock:
            target = self.target
        if target is None:
            return
        snapshot = request('GET', '/matches/' + target['matchId'] + '/roster')
        if snapshot['matchId'] != target['matchId']:
            raise ValueError('Roster does not match assignment')
        teams = [participant_team(snapshot['participants'][side]) for side in ('teamA','teamB')]
        grant = snapshot.get('uploadGrantId') if target.get('protocolUpload') else None
        if grant is not None:
            grant = str(UUID(grant))
        with self.lock:
            if self.target != target or self.device_scope() != target['device']:
                return
            if self.saved and self.saved['teams'] == teams and self.saved.get('uploadGrantId') == grant:
                return
            saved = dict(scope=target, teams=teams, uploadGrantId=grant, savedAt=datetime.now(timezone.utc).isoformat())
            protected_write(self.path, saved)
            self.saved = saved

    def public(self):
        with self.lock:
            if self.saved and self.saved['scope']['device'] == self.device_scope():
                return dict(matchId=self.saved['scope']['matchId'], teams=copy.deepcopy(self.saved['teams']),
                            canUpload=bool(self.saved.get('uploadGrantId')),
                            savedAt=self.saved['savedAt'])
            return None

    def binding(self, match_id):
        with self.lock:
            roster = self.public()
            if not roster or roster['matchId'] != match_id or not roster['canUpload']:
                raise ValueError('Prepare this fixture with protocol upload enabled in Y-Sports')
            return self.saved['scope'] | dict(grantId=self.saved['uploadGrantId'],teams=roster['teams'])
