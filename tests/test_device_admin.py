import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
import threading
from urllib.error import HTTPError
from urllib.request import Request,urlopen
from device_model import DEFAULTS, validate_config, save_config, select_court
from device_admin import Auth, Server, Handler, Device, ROOT, existing_installation
from device_identity import Identity

A='11111111-1111-4111-8111-111111111111'
B='22222222-2222-4222-8222-222222222222'
class SettingsTests(unittest.TestCase):
    def test_invalid_settings_never_replace_saved_config(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'config.json'; save_config(path,DEFAULTS)
            original=path.read_text()
            for values in [dict(mode='court',court_id=''),dict(mode='oops'),dict(brightness=float('nan')),dict(match_id='oops'),dict(timezone='No/SuchZone')]:
                with self.subTest(values=values), self.assertRaises(ValueError): save_config(path,DEFAULTS|values)
                self.assertEqual(path.read_text(),original)
    def test_new_device_starts_on_logo_with_bundled_assets(self):
        with tempfile.TemporaryDirectory() as folder:
            device=Device(Path(folder)/'config.json','https://example.invalid',ROOT/'fonts')
            image,brightness=device.render()
            self.assertEqual(device.settings()['mode'],'logo')
            self.assertEqual(device.settings()['match_id'],'')
            self.assertEqual(image.size,(192,64))
            self.assertIsNotNone(image.getbbox())
            self.assertEqual(brightness,.08)
    def test_pin_is_created_once_and_preserved_on_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'pin.txt'
            first=Auth(path); second=Auth(path)
            self.assertEqual(first.pin,second.pin)
            self.assertEqual(len(first.pin),6)
            self.assertTrue(first.pin.isdigit())
    def test_existing_pin_without_config_suppresses_first_run_disclosure(self):
        with tempfile.TemporaryDirectory() as folder:
            config=Path(folder)/'config.json'; pin=Path(folder)/'pin.txt'
            self.assertFalse(existing_installation(config,pin))
            pin.write_text('123456')
            identity=Identity(Path(folder)/'identity.json',legacy=existing_installation(config,pin))
            self.assertTrue(identity.public()['setupComplete'])
            self.assertFalse(config.exists())
    def test_roundtrip_settings(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'config.json'; config=DEFAULTS|dict(mode='court',court_id=A,tournament_id=B)
            save_config(path,config); self.assertEqual(validate_config(json.loads(path.read_text())),config)
    def test_court_prefers_paused_live_match_over_earlier_scheduled(self):
        matches=[dict(id='early',court=dict(id=A),status='SCHEDULED',matchTime='2026-01-01'),
                 dict(id='live',court=dict(id=A),status='in_progress',matchTime='2026-01-02'),
                 dict(id='other',court=dict(id=B),status='RUNNING',matchTime='2025')]
        selected,live=select_court(matches,A); self.assertEqual(selected['id'],'live'); self.assertTrue(live)
        selected,live=select_court(matches,A,finished={'live'}); self.assertEqual(selected['id'],'early'); self.assertFalse(live)
    def test_completed_court_has_no_upcoming_and_retains_current_live(self):
        matches=[dict(id='done',court=dict(id=A),status='finished')]
        self.assertEqual(select_court(matches,A),(None,False))
        matches += [dict(id=x,court=dict(id=A),status='PAUSED') for x in ('one','two')]
        self.assertEqual(select_court(matches,A,'two')[0]['id'],'two')

class AdminTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); path=Path(self.tmp.name)/'pin.txt'; path.write_text('123456')
        self.server=Server(('127.0.0.1',0),Handler); self.server.auth=Auth(path)
        self.server.device=Mock(); self.server.device.state.return_value={'config':DEFAULTS}
        self.server.device.apply.side_effect=lambda value: validate_config(value)
        self.server.identity=Identity(Path(self.tmp.name)/'device-identity.json')
        self.server.platform=Mock(); self.server.platform.public.return_value={'status':None,'claim':None}
        self.server.network=Mock(); self.server.network.status.return_value={'available':False,'state':'UNAVAILABLE'}
        self.worker=threading.Thread(target=self.server.serve_forever,daemon=True); self.worker.start()
        self.base='http://127.0.0.1:'+str(self.server.server_port)
        self.csrf=''
    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.worker.join(); self.tmp.cleanup()
    def request(self,path,body=None,cookie=None,origin=None,marker=True,request_id=None):
        headers={'Content-Type':'application/json'}
        if request_id: headers['X-Scoreboard-Request-ID']=request_id
        if marker: headers['X-Scoreboard-Request']='1'
        if self.csrf: headers['X-Scoreboard-CSRF']=self.csrf
        if cookie: headers['Cookie']=cookie
        if origin: headers['Origin']=origin
        return urlopen(Request(self.base+path,headers=headers,data=json.dumps(body).encode() if body is not None else None),timeout=3)
    def login(self):
        with self.request('/api/login',{'pin':'123456'}) as response:
            self.csrf=json.load(response)['csrfToken']
            return response.headers['Set-Cookie'].split(';')[0]
    def test_change_pin_persists_and_revokes_sessions(self):
        first=self.login()
        cookie=self.login()
        for current,new in [('123455','123457'),('123456','123456'),('123456','12345x')]:
            with self.assertRaises(HTTPError) as error:
                self.request('/api/admin-pin',dict(current=current,new=new),cookie)
            self.assertEqual(error.exception.code,400)
            error.exception.close()
        with self.request('/api/admin-pin',dict(current='123456',new='012345'),cookie) as response:
            self.assertTrue(json.load(response)['ok'])
        for header in (first,cookie):
            self.assertFalse(self.server.auth.csrf(header))
        restored=Auth(Path(self.tmp.name)/'pin.txt')
        with self.assertRaises(ValueError):
            restored.login('123456','test')
        self.assertTrue(restored.login('012345','test'))

    def test_saved_source_requires_explicit_authenticated_request(self):
        self.server.device.path=Path(self.tmp.name)/'config.json'
        url='rtsp://user:secret@camera:8554/private?key=hidden'
        (self.server.device.path.parent/'video-settings.json').write_text(json.dumps(
            dict(source=url,revision='r1')))
        cookie=self.login()
        with self.request('/api/video',cookie=cookie) as response:
            data=json.load(response)
            self.assertEqual(data['settings']['sourceEndpoint'],'rtsp://camera:8554')
            self.assertNotIn('secret',json.dumps(data))
            self.assertNotIn('private?',json.dumps(data))
        with self.request('/api/video/source',dict(revision='r1'),cookie) as response:
            self.assertEqual(json.load(response)['source'],url)
            self.assertEqual(response.headers['Cache-Control'],'no-store')
        self.csrf=''
        with self.assertRaises(HTTPError) as error:
            self.request('/api/video/source',dict(revision='r1'),cookie)
        self.assertEqual(error.exception.code,403)
        error.exception.close()

    def test_duplicate_requests_replay_only_the_same_authenticated_operation(self):
        cookie=self.login()
        key='e'*32
        with self.request('/api/session',cookie=cookie) as response:
            self.assertTrue(json.load(response)['retryIds'])
        with self.request('/api/config',DEFAULTS,cookie,request_id=key) as response:
            result=response.read()
        with self.request('/api/config',DEFAULTS,cookie,request_id=key) as response:
            self.assertEqual(result,response.read())
        self.server.device.apply.assert_called_once()
        with self.assertRaises(HTTPError) as error:
            self.request('/api/config',{},cookie,request_id=key)
        self.assertEqual(error.exception.code,400)
        error.exception.close()
        self.csrf=''
        with self.assertRaises(HTTPError) as error:
            self.request('/api/config',DEFAULTS,cookie,request_id=key)
        self.assertEqual(error.exception.code,403)
        error.exception.close()
        self.server.device.apply.assert_called_once()

    def test_authenticated_mutations_require_csrf(self):
        cookie=self.login(); self.csrf=''
        with self.assertRaises(HTTPError) as error: self.request('/api/config',DEFAULTS,cookie)
        self.assertEqual(error.exception.code,403); error.exception.close()
        self.server.device.apply.assert_not_called()

    def test_reolink_requires_installed_unit_and_panel(self):
        from unittest.mock import patch
        import device_admin
        root = Path(self.tmp.name)
        unit, panel = root/'camera.service', root/'camera.js'
        with patch.object(device_admin, 'REOLINK_UNIT', unit), patch.object(device_admin, 'REOLINK_PANEL', panel):
            panel.write_bytes(b'// camera')
            self.assertFalse(device_admin.reolink_installed())
            with self.assertRaises(ValueError):
                device_admin.camera_request({'action': 'read'})
            cookie = self.login()
            with self.assertRaises(HTTPError) as error:
                self.request('/api/reolink/panel.js', cookie=cookie)
            self.assertEqual(error.exception.code, 404)
            error.exception.close()
            unit.touch()
            with self.request('/api/reolink/panel.js', cookie=cookie) as response:
                self.assertEqual(response.read(), b'// camera')
            panel.unlink()
            self.assertFalse(device_admin.reolink_installed())

    def test_video_preview_stream(self):
        from unittest.mock import patch
        import video_recorder
        path = '/api/video/preview'
        self.server.device = Device(Path(self.tmp.name)/'config.json', 'https://example.invalid', ROOT/'fonts')
        with self.assertRaises(HTTPError) as error:
            self.request(path, {})
        self.assertEqual(error.exception.code, 401)
        error.exception.close()
        cookie = self.login()
        with video_recorder.PREVIEW_LOCK, self.assertRaises(HTTPError) as error:
            self.request(path, {}, cookie)
        self.assertEqual(error.exception.code, 409)
        error.exception.close()
        with patch.object(video_recorder, 'preview_frames', return_value=(x for x in [b'a', b'b'])):
            with self.request(path, {}, cookie) as response:
                self.assertEqual(response.headers['Cache-Control'], 'no-store')
                self.assertEqual(response.read(), b'YQ==\nYg==\n')
        self.assertFalse(video_recorder.PREVIEW_LOCK.locked())

    def test_video_controls_require_login_and_csrf_and_preserve_scoreboard_settings(self):
        from unittest.mock import patch
        import time
        import video_recorder
        root = Path(self.tmp.name)
        device = Device(root/'config.json', 'https://example.invalid', ROOT/'fonts')
        self.server.device = device
        with self.assertRaises(HTTPError) as error:
            self.request('/api/video')
        self.assertEqual(error.exception.code, 401)
        error.exception.close()
        cookie = self.login()
        with patch.object(video_recorder, 'RUNTIME', root):
            video_recorder.write_json(root/'video-status.json', dict(at=time.time(), state='idle'))
            with self.request('/api/video', cookie=cookie) as response:
                self.assertEqual(json.load(response)['mode'], 'off')
            with self.request('/api/video', {'mode':'continuous'}, cookie) as response:
                self.assertEqual(json.load(response)['mode'], 'continuous')
            cleanup = dict(scope='verified', token='snapshot', confirm=True)
            video_recorder.write_json(root/'video-status.json', dict(at=time.time(),
                cleanup={'verified': dict(count=2, token='snapshot')}))
            with self.request('/api/video/cleanup', cleanup, cookie) as response:
                self.assertEqual(json.load(response)['id'], video_recorder.read_json(root/'cleanup.json')['id'])
            self.csrf = ''
            with self.assertRaises(HTTPError) as error:
                self.request('/api/video/cleanup', cleanup, cookie)
            self.assertEqual(error.exception.code, 403)
            error.exception.close()
            with self.assertRaises(HTTPError) as error:
                self.request('/api/video', {'mode':'off'}, cookie)
            self.assertEqual(error.exception.code, 403)
            error.exception.close()
            self.assertEqual(video_recorder.status(root)['mode'], 'continuous')
            self.assertEqual(device.settings()['mode'], 'logo')

    def test_confirmed_protocol_start_takes_control_only_after_validation(self):
        device = Device(Path(self.tmp.name)/'config.json', 'https://example.invalid', ROOT/'fonts')
        self.server.device = device
        cookie = self.login()
        roster = self.server.platform.roster
        roster.lock = threading.RLock()
        start = dict(action='startPrepared',matchId=A,revision=0,takeControl=True)
        before = device.settings()
        roster.binding.side_effect = ValueError('No grant')
        with self.assertRaises(HTTPError) as denied:
            self.request('/api/manual', start, cookie)
        self.assertEqual(denied.exception.code,400)
        denied.exception.close()
        self.assertEqual(device.settings(),before)
        roster.binding.side_effect = None
        roster.binding.return_value = dict(matchId=A,grantId=B,device='test',ownershipRevision=3,
            teams=[dict(id=A,name='Home',players=[]),dict(id=B,name='Away',players=[])])
        with self.request('/api/manual',start,cookie) as response:
            state = json.load(response)
        self.assertEqual(state['platformMatchId'], A)
        self.assertFalse(state['running'])
        self.assertEqual(device.settings()['mode'],'manual')
        self.assertTrue(device.control.value['localTakeover'])

    def test_prepared_recording_starts_and_finishes_from_manual_http_controls(self):
        device = Device(Path(self.tmp.name)/'config.json', 'https://example.invalid', ROOT/'fonts')
        self.server.device = device
        cookie = self.login()
        roster = self.server.platform.roster
        roster.lock = threading.RLock()
        roster.binding.return_value = dict(matchId=A, grantId=B, device='test', ownershipRevision=3,
                                          teams=[dict(id=A,name='Home'),dict(id=B,name='Away')])
        start = dict(action='startPrepared',matchId=A,revision=0)
        with self.assertRaises(HTTPError) as denied:
            self.request('/api/manual', start, cookie)
        self.assertEqual(denied.exception.code,400)
        denied.exception.close()
        with self.request('/api/config', {'mode':'manual'},cookie):
            pass
        with self.request('/api/manual',start,cookie) as response:
            state=json.load(response)
            self.assertEqual(state['platformMatchId'],A)
            self.assertEqual(state['platformTeamIds'],[A,B])
        with self.request('/api/manual',dict(action='finish',revision=1),cookie) as response:
            self.assertTrue(json.load(response)['finished'])
        self.assertEqual(device.manual.journal.pending('test',3)[0][1:],(A,B,0))

    def test_friendly_match_and_read_only_overlay(self):
        device = Device(Path(self.tmp.name)/'config.json', 'https://example.invalid', ROOT/'fonts')
        self.server.device = device
        cookie = self.login()
        self.server.platform.roster.public.return_value = {'matchId': A, 'teams': []}
        with self.assertRaises(HTTPError) as denied:
            self.request('/api/prepared-roster')
        self.assertEqual(denied.exception.code, 401)
        denied.exception.close()
        with self.request('/api/prepared-roster', cookie=cookie) as response:
            self.assertEqual(json.load(response)['roster']['matchId'], A)
        with self.assertRaises(HTTPError) as denied:
            self.request('/api/overlay-link')
        self.assertEqual(denied.exception.code, 401)
        denied.exception.close()
        with self.request('/api/overlay-link', cookie=cookie) as response:
            key = json.load(response)['path'].split('#')[1]
        request = Request(self.base+'/api/overlay', headers={'Authorization':'Bearer '+key})
        with urlopen(request) as response:
            self.assertEqual(json.load(response), {'active':False})
        with self.request('/api/config', {'mode':'manual'}, cookie):
            pass
        with self.request('/api/manual', {'action':'teamPenalty', 'team':0, 'revision':0}, cookie) as response:
            penalty = json.load(response)['teams'][0]['penalties'][0]
            self.assertIsNone(penalty['number'])
        with self.request('/api/manual', {'action':'goal', 'team':1, 'delta':1, 'revision':1}, cookie):
            pass
        with self.assertRaises(HTTPError) as denied:
            self.request('/api/manual/games')
        self.assertEqual(denied.exception.code, 401)
        denied.exception.close()
        with self.request('/api/manual/games', cookie=cookie) as response:
            game = json.load(response)['games'][0]
            self.assertTrue(game['active'])
        with self.request('/api/manual/games/'+game['id']+'?after=1', cookie=cookie) as response:
            self.assertEqual([e['action'] for e in json.load(response)['events']], ['teamPenalty','goal'])
        device.render()
        with urlopen(request) as response:
            teams = json.load(response)['teams']
            self.assertEqual(teams[0], {'name':'Team A', 'score':0, 'penalties':[120]})
            self.assertEqual(teams[1]['score'], 1)
        restarted = Device(device.path, device.base, ROOT/'fonts')
        self.assertEqual(restarted.overlay_key(), key)
        self.assertEqual(restarted.friendly_overlay()['teams'], teams)
        with self.request('/api/manual', {'action':'removePenalty', 'team':0, 'id':penalty['id'], 'revision':2}, cookie):
            pass
        with urlopen(request) as response:
            self.assertEqual(json.load(response)['teams'][0]['penalties'], [])
        with self.assertRaises(HTTPError) as denied:
            self.request('/api/overlay')
        self.assertEqual(denied.exception.code, 403)
        denied.exception.close()
    def test_display_test_requires_session_and_csrf(self):
        self.server.device.set_display_test.return_value={'active':True}
        with self.assertRaises(HTTPError) as error: self.request('/api/display-test',{'action':'start'})
        self.assertEqual(error.exception.code,401); error.exception.close()
        cookie=self.login(); token=self.csrf; self.csrf=''
        with self.assertRaises(HTTPError) as error: self.request('/api/display-test',{'action':'start'},cookie)
        self.assertEqual(error.exception.code,403); error.exception.close()
        self.server.device.set_display_test.assert_not_called()
        self.csrf=token
        with self.request('/api/display-test',{'action':'start'},cookie) as response:
            self.assertTrue(json.load(response)['active'])
        self.server.device.set_display_test.assert_called_once_with({'action':'start'})
    def test_admin_has_offline_guide_and_qr_assets(self):
        with self.request('/') as response:
            html = response.read().decode()
        for asset in ('/assets/admin-guide.js', '/assets/wifi-qr.js'):
            self.assertIn(asset, html)
            with self.request(asset) as response:
                self.assertEqual(response.headers.get_content_type(), 'text/javascript')
                self.assertGreater(len(response.read()), 100)
        self.assertIn('/assets/admin.css', html)
        for path, mime in (('/assets/admin.css', 'text/css'), ('/overlay', 'text/html'),
                           ('/overlay.js', 'text/javascript')):
            with self.request(path) as response:
                self.assertEqual(response.headers.get_content_type(), mime)
                self.assertGreater(len(response.read()), 100)
        self.assertIn('id="hotspotQR"', html)
        self.assertNotIn('WIFI:T:WPA;', html)
        with self.assertRaises(HTTPError) as error:
            self.request('/assets/other.js')
        self.assertIn(error.exception.code, (401,404))
        error.exception.close()

    def test_return_to_platform_requires_pin_session_and_csrf(self):
        self.server.device.resume_platform.return_value={'local_takeover':False}
        with self.assertRaises(HTTPError) as error: self.request('/api/platform/resume',{})
        self.assertEqual(error.exception.code,401); error.exception.close()
        cookie=self.login(); token=self.csrf; self.csrf=''
        with self.assertRaises(HTTPError) as error: self.request('/api/platform/resume',{},cookie)
        self.assertEqual(error.exception.code,403); error.exception.close()
        self.server.device.resume_platform.assert_not_called()
        self.csrf=token
        with self.request('/api/platform/resume',{},cookie) as response:
            self.assertFalse(json.load(response)['local_takeover'])
        self.server.device.resume_platform.assert_called_once()
    def test_dns_rebinding_host_blocked(self):
        request=Request(self.base+'/api/login',data=json.dumps({'pin':'123456'}).encode(),headers={'Content-Type':'application/json','X-Scoreboard-Request':'1','Host':'attacker.example:'+str(self.server.server_port)})
        with self.assertRaises(HTTPError) as error: urlopen(request,timeout=3)
        self.assertEqual(error.exception.code,403); error.exception.close()
    def test_setup_returns_numeric_address_using_the_actual_bound_port(self):
        cookie=self.login()
        with self.request('/api/setup',cookie=cookie) as response:value=json.load(response)
        self.assertEqual(value['access']['urls'],[self.base+'/'])
        self.assertIsNone(value['access']['hostnameUrl'])
    def test_setup_status_never_exposes_device_secret_or_initial_admin_pin(self):
        cookie=self.login()
        with self.request('/api/setup',cookie=cookie) as response:
            raw=response.read().decode(); value=json.loads(raw)
        self.assertNotIn(self.server.identity.snapshot()['credential'],raw)
        self.assertNotIn('123456',raw)
        self.assertFalse(value['identity']['setupComplete'])
    def test_identity_locked_and_setup_completion_requires_name(self):
        cookie=self.login()
        with self.assertRaises(HTTPError) as error: self.request('/api/setup/complete',{},cookie)
        self.assertEqual(error.exception.code,400); error.exception.close()
        with self.request('/api/identity',{'name':'Court A','id':A},cookie) as response:
            self.assertEqual(json.load(response)['id'],A)
        with self.assertRaises(HTTPError) as error: self.request('/api/identity',{'name':'Court B','id':B},cookie)
        self.assertEqual(error.exception.code,400); error.exception.close()
        with self.request('/api/setup/complete',{},cookie) as response:
            self.assertTrue(json.load(response)['setupComplete'])
    def test_pairing_and_network_actions_require_local_session_and_csrf(self):
        cookie=self.login(); self.csrf=''
        self.server.network.reset_mock()
        for route in ('/api/platform/claim','/api/network/connect'):
            with self.assertRaises(HTTPError) as error: self.request(route,{},cookie)
            self.assertEqual(error.exception.code,403); error.exception.close()
        self.server.platform.create_claim.assert_not_called()
        self.server.network.request.assert_not_called()
    def test_admin_requires_pin_and_allows_authenticated_apply(self):
        with self.assertRaises(HTTPError) as error: self.request('/api/status')
        self.assertEqual(error.exception.code,401); error.exception.close()
        cookie=self.login()
        with self.request('/api/config',DEFAULTS|dict(mode='logo'),cookie) as response:
            self.assertEqual(json.load(response)['mode'],'logo')
        self.server.device.apply.assert_called_once()
    def test_cross_origin_configuration_blocked(self):
        cookie=self.login()
        with self.assertRaises(HTTPError) as error: self.request('/api/config',DEFAULTS,cookie,origin='https://unrelated.example')
        self.assertEqual(error.exception.code,403); error.exception.close(); self.server.device.apply.assert_not_called()
    def test_pin_rate_limit(self):
        for _ in range(5):
            with self.assertRaises(ValueError): self.server.auth.login('000000','test')
        with self.assertRaisesRegex(ValueError,'Too many'): self.server.auth.login('123456','test')
    def test_logout_invalidates_session(self):
        cookie=self.login()
        with self.request('/api/logout',{},cookie): pass
        with self.assertRaises(HTTPError) as error: self.request('/api/status',cookie=cookie)
        self.assertEqual(error.exception.code,401); error.exception.close()
    def test_catalog_endpoints_are_removed_without_public_requests(self):
        from device_admin import PlatformRequired
        cookie=self.login()
        self.server.device.require_platform.side_effect=PlatformRequired('Pair this device')
        for path in ('/api/catalog','/api/tournaments'):
            with self.assertRaises(HTTPError) as error: self.request(path,cookie=cookie)
            self.assertEqual(error.exception.code,404); error.exception.close()
        self.server.device.catalog.get.assert_not_called()
        self.server.device.catalog.schedule.assert_not_called()
    def test_manual_requires_pin_csrf_active_mode_and_current_revision(self):
        from manual_match import ManualMatch
        self.server.device.manual=ManualMatch(Path(self.tmp.name)/'manual.json')
        self.server.device.apply_lock=threading.Lock()
        self.server.device.settings.return_value=DEFAULTS|dict(mode='manual')
        command=dict(action='goal',team=0,delta=1,revision=0)
        with self.assertRaises(HTTPError) as error: self.request('/api/manual',command)
        self.assertEqual(error.exception.code,401); error.exception.close()
        cookie=self.login(); token=self.csrf; self.csrf=''
        with self.assertRaises(HTTPError) as error: self.request('/api/manual',command,cookie)
        self.assertEqual(error.exception.code,403); error.exception.close(); self.csrf=token
        with self.request('/api/manual',command,cookie) as response:
            self.assertEqual(json.load(response)['teams'][0]['score'],1)
        with self.assertRaises(HTTPError) as error: self.request('/api/manual',command,cookie)
        self.assertEqual(error.exception.code,409); error.exception.close()
        self.server.device.settings.return_value=DEFAULTS
        with self.assertRaises(HTTPError) as error: self.request('/api/manual',command|dict(revision=1),cookie)
        self.assertEqual(error.exception.code,400); error.exception.close()
        self.assertEqual(self.server.device.manual.snapshot()['teams'][0]['score'],1)
    def test_credential_recovery_requires_local_pin_and_csrf(self):
        request={'recoveryPin':'000012345678'}
        with self.assertRaises(HTTPError) as error: self.request('/api/platform/recover',request)
        self.assertEqual(error.exception.code,401); error.exception.close()
        cookie=self.login(); token=self.csrf; self.csrf=''
        with self.assertRaises(HTTPError) as error: self.request('/api/platform/recover',request,cookie)
        self.assertEqual(error.exception.code,403); error.exception.close()
        self.server.platform.recover_credential.assert_not_called(); self.csrf=token
        self.server.platform.recover_credential.return_value={'recoveryRequired':False,'claim':None}
        with self.request('/api/platform/recover',request,cookie) as response:
            self.assertFalse(json.load(response)['recoveryRequired'])
        self.server.platform.recover_credential.assert_called_once_with('000012345678')

if __name__=='__main__': unittest.main()
