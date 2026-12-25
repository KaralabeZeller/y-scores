import unittest
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
import reolink_camera as camera


class GalleryTest(unittest.TestCase):
    def test_preset_uses_confirmed_calibration(self):
        from unittest.mock import Mock
        with TemporaryDirectory() as temp, patch.object(camera,'PROFILE',Path(temp)/'login.json'):
            cam = Mock()
            values = dict(distance=5.2, stitchXMove=-4, stitchYMove=3)
            cam.section.return_value = {key: [value] for key,value in values.items()}
            payload = dict(op='save', name='Court', height=2.4, tilt=12, values=values)
            call = camera.stitching_presets
            call(payload, cam)
            for changes in ({}, {'tilt':91}, {'height':0}, {'values':{}}):
                with self.assertRaises(ValueError):
                    call(payload | changes, cam)
            self.assertEqual(call({}, cam)['presets'][0], {k:v for k,v in payload.items() if k!='op'})
            cam.update_section.assert_not_called()

    def test_independent_preview_guides(self):
        with TemporaryDirectory() as temp, patch.object(camera,'PROFILE',Path(temp)/'login.json'):
            call = camera.preview_guides
            self.assertEqual(call({}), dict(horizontal=False, vertical=False))
            for axis in ('vertical', 'horizontal'):
                call(dict(axis=axis, enabled=True))
            call(dict(axis='vertical', enabled=False))
            with self.assertRaises(ValueError):
                call(dict(axis='horizontal', enabled='false'))
            self.assertEqual(call({}), dict(horizontal=True, vertical=False))
            self.assertFalse(camera.PROFILE.exists())

    def test_pair_and_clear(self):
        with TemporaryDirectory() as temp, patch.object(camera,'PROFILE',Path(temp)/'login.json'):
            other = Path(temp)/'recording.ts'
            other.write_bytes(b'untouched')
            event = dict(id='1'*32, jpeg='/9j//9k=')
            call = camera.motion_gallery
            for op,ts in [('start',1000),('start',1000),('end',3000)]:
                call(dict(event,op=op,time=ts))
            self.assertEqual(call(dict(op='list'))['events'],[(event['id'],1000,3000)])
            self.assertEqual(len(call(dict(event,op='view'))['frames']),2)
            with self.assertRaises(ValueError):
                call(dict(op='clear'))
            call(dict(op='clear',confirm='CLEAR EVENTS'))
            self.assertFalse(call(dict(op='list'))['events'])
            self.assertEqual(other.read_bytes(),b'untouched')
