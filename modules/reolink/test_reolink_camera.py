import unittest
from pathlib import Path
import tempfile
from unittest.mock import patch
import reolink_camera as service
from unittest.mock import Mock
from reolink_camera import Camera, Unsupported


class CameraTest(unittest.TestCase):
    def setUp(self):
        self.cam = Camera({})
        self.cam.call = Mock()

    def test_camera_recording(self):
        def response(enabled, timing):
            return {'value': {'Rec': {'enable': enabled, 'overwrite': 1, 'schedule':
                    {'channel': 0, 'table': {'TIMING': timing, 'MD': '0'*168}}}}}
        self.cam.call.return_value = response(1, '10'*84)
        self.assertEqual(self.cam.recording()['mode'], 'custom')
        self.cam.call.assert_called_once_with('GetRecV20', {'channel': 0})
        for enabled in (False, True):
            timing = '1'*168 if enabled else '10'*84
            self.cam.call.side_effect = [response(1, '10'*84), {}, response(int(enabled), timing)]
            self.assertEqual(self.cam.recording(enabled)['mode'], 'always' if enabled else 'off')
            self.assertEqual(self.cam.call.call_args_list[-2].args,
                             ('SetRecV20', response(int(enabled), timing)['value']))
        self.cam.call.side_effect = None
        self.cam.call.return_value = response(1, '0'*24)
        with self.assertRaises(Unsupported):
            self.cam.recording(True)

    def test_stitch(self):
        self.cam.call.return_value = {'value': {'stitch': {'distance': 8, 'stitchXMove': 0, 'stitchYMove': 1}}}
        self.cam.section('Stitch', {'distance': 4.5})
        self.cam.call.assert_any_call('SetStitch', {'stitch': {'distance': 4.5, 'stitchXMove': 0, 'stitchYMove': 1}})
        with self.assertRaises(ValueError):
            self.cam.section('Stitch', {'distance': 99})

    def test_day_night(self):
        modes = ['Auto', 'Color', 'Black&White']
        self.cam.call.return_value = {'range': {'Isp': {'dayNight': modes}},
                                      'value': {'Isp': {'dayNight': 'Auto', 'exposure': 'Auto'}}}
        self.assertEqual(self.cam.section('Isp'), {'dayNight': ['Auto', modes]})
        for mode in modes:
            self.cam.section('Isp', {'dayNight': mode})
            self.cam.call.assert_any_call('SetIsp', {'Isp': {'channel': 0, 'dayNight': mode}})
        for invalid in ({'dayNight': 'On'}, {'dayNight': 'Auto', 'exposure': 'Manual'}):
            with self.assertRaises(ValueError):
                self.cam.section('Isp', invalid)

    def test_independent_light_controls(self):
        mode = 'Color'
        self.cam.section = Mock(return_value={'dayNight':[mode]})
        with self.assertRaises(ValueError):
            self.cam.update_section('IrLights', {'state':'Auto'})
        self.cam.section.assert_called_once_with('Isp')
        self.cam.section = Mock(return_value={'state':['Auto']})
        with self.assertRaises(ValueError):
            self.cam.update_section('Isp', {'dayNight':mode})
        self.cam.section.assert_called_once_with('IrLights')
        self.cam.section.return_value = {'state':['Off']}
        self.cam.update_section('Isp', {'dayNight':mode})
        self.cam.section.assert_called_with('Isp', {'dayNight':mode})

    def test_ir_and_monochrome_in_both_directions(self):
        self.cam.section = Mock(return_value={'dayNight':['Black&White']})
        self.cam.update_section('IrLights', {'state':'Auto'})
        self.cam.section.assert_called_with('IrLights', {'state':'Auto'})
        self.cam.section.reset_mock()
        self.cam.update_section('Isp', {'dayNight':'Black&White'})
        self.cam.section.assert_called_once_with('Isp', {'dayNight':'Black&White'})

    def test_infrared_auto_never_writes_color(self):
        self.cam.section = Mock(return_value={'dayNight':['Auto']})
        self.cam.update_section('IrLights', {'state':'Auto'})
        self.assertEqual([c.args for c in self.cam.section.call_args_list],
                         [('Isp',), ('IrLights', {'state':'Auto'})])

    def test_ir(self):
        self.cam.call.return_value = {'value': {'IrLights': {'channel': 0, 'state': 'Auto'}}}
        self.cam.section('IrLights', {'state': 'Off'})
        self.cam.call.assert_any_call('SetIrLights', {'IrLights': {'channel': 0, 'state': 'Off'}})

    def test_numbered_camera_sd_slot(self):
        card = dict(capacity=59191, number=0, mount=1, storageType=2, size=34217)
        self.cam.call.return_value = {'value': {'HddInfo': [card]}}
        self.cam.config['sd_id'] = 0
        self.assertFalse(self.cam.storage()['formatAllowed'])
        self.cam.config['sd_use_number'] = True
        for changes in (dict(number=1),dict(number=False),dict(id=1),dict(storageType=1),dict(mount=0)):
            self.cam.call.return_value['value']['HddInfo'] = [card | changes]
            with self.assertRaises(ValueError):
                self.cam.storage('FORMAT')
        self.assertTrue(all(c.args[0]=='GetHddInfo' for c in self.cam.call.call_args_list))
        self.cam.call.return_value['value']['HddInfo'] = [card]
        self.assertTrue(self.cam.storage()['formatAllowed'])
        self.cam.storage('FORMAT')
        self.cam.call.assert_called_with('Format', {'HddInfo': {'id': [0]}})

    def test_format_guards(self):
        card = {'capacity': 32000, 'id': 0, 'mount': 1}
        self.cam.call.return_value = {'value': {'HddInfo': [card]}}
        with self.assertRaises(ValueError):
            self.cam.storage('FORMAT')
        self.cam.config['sd_id'] = 0
        with self.assertRaises(ValueError):
            self.cam.storage('yes')
        self.assertTrue(all(c.args[0]=='GetHddInfo' for c in self.cam.call.call_args_list))
        self.cam.storage('FORMAT')
        self.cam.call.assert_called_with('Format', {'HddInfo': {'id': [0]}})
        self.cam.call.return_value = {'value': {'HddInfo': [card, card]}}
        with self.assertRaises(Unsupported):
            self.cam.storage('FORMAT')



class LoginTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        files = patch.multiple(service, CONFIG=root/'policy', PROFILE=root/'profile', _camera=None)
        files.start()
        self.addCleanup(files.stop)
        self.payload = dict(action='login', host='192.168.1.8', user='operator',
                            password='example-only', fingerprint='ab'*32)

    def test_first_use_replace_and_restore(self):
        self.assertFalse(service.execute({'action':'profile'})['ready'])
        with patch.object(Camera, 'request', return_value={'value':{'Token':{'name':'abc','leaseTime':60}}}):
            self.assertEqual(service.execute(self.payload), {'ok':True})
            service._camera = None
            info = service.execute({'action':'profile'})
            self.assertEqual(info, dict(ready=True, host=self.payload['host'],
                                        user='operator', fingerprint='ab'*32))
            service.execute(dict(self.payload, user='replacement', password='changed'))
            self.assertEqual(service.execute({'action':'profile'})['user'], 'replacement')
        before = service.PROFILE.read_bytes()
        with patch.object(Camera, 'request', side_effect=ValueError('Rejected')):
            with self.assertRaises(ValueError):
                service.execute(self.payload)
        self.assertEqual(before, service.PROFILE.read_bytes())

    def test_no_save_on_failed_or_invalid_login(self):
        with patch.object(Camera, 'request', side_effect=OSError('Offline')) as request:
            for item in [dict(host='127.0.0.1'), dict(password=''), dict(fingerprint='invalid'), {}]:
                with self.assertRaises(ValueError):
                    service.execute(dict(self.payload, **item))
            request.assert_called_once()
        self.assertFalse(service.PROFILE.exists())

class SpotlightTests(unittest.TestCase):
    def setUp(self):
        self.cam = Camera({})
        self.cam.call = Mock(return_value={'value': {'WhiteLed': {
            'channel':0, 'mode':3, 'state':0, 'bright':18,
            'LightingSchedule':dict(StartHour=23, StartMin=45, EndHour=7, EndMin=0)}}})

    def test_schedule(self):
        fields = self.cam.section('WhiteLed')
        self.assertEqual(fields['mode'][0], 'Timer')
        self.assertEqual(fields['Start'], ['23:45'])
        self.cam.section('WhiteLed', {'bright':20,'End':'06:45'})
        sent = self.cam.call.call_args_list[-2].args[1]['WhiteLed']
        self.assertEqual(sent['mode'],3)
        self.assertEqual(sent['LightingSchedule']['EndMin'],45)
        self.assertNotIn('state',sent)

    def test_conflicts(self):
        for change in [{'mode':'Off','Start':'20:00'}, {'End':'23:45'}, {'bright':101}, {'mode':'Unknown'}]:
            with self.assertRaises(ValueError):
                self.cam.section('WhiteLed',change)
        self.assertTrue(all(c.args[0]=='GetWhiteLed' for c in self.cam.call.call_args_list))

    def test_on(self):
        self.cam.section('WhiteLed', {'mode':'On'})
        self.cam.call.assert_any_call('SetWhiteLed',{'WhiteLed':{'channel':0,'mode':0,'state':1,'bright':18}})
