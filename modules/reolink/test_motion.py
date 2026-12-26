import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw

import reolink_camera as camera
from motion import Monitor, Detector, changes, limits


class MotionTest(unittest.TestCase):
    def test_low_contrast_motion(self):
        previous = np.zeros((120, 320), dtype=np.uint8)
        for delta in (15, 16):
            current = previous.copy()
            current[32:56, 48:72] = delta
            boxes, _ = changes(previous, current, limits(self.boxes))
            self.assertEqual(bool(boxes), delta == 16)

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'motion.sqlite3'
        profile = patch.object(camera, 'PROFILE', self.path.with_name('login.json'))
        profile.start()
        self.addCleanup(profile.stop)
        self.boxes = [[0,0,.03,.04],[.1,.1,.5,.5]]

    def test_restart_and_invalid(self):
        make = lambda: Monitor(self.path, camera.motion_gallery, None)
        op = dict(op='monitor', enabled=True, revision=0)
        for boxes in ([None,None], self.boxes[::-1], [[1,0,1,1],None]):
            with self.assertRaises(ValueError):
                make().control(dict(op, boxes=boxes))
        make().control(dict(op, boxes=self.boxes))
        restored = make().control(dict(op='monitor'))
        self.assertTrue(restored['enabled'])
        self.assertEqual(restored['boxes'],self.boxes)
        monitor = make()
        monitor.busy = True
        d = Detector(self.boxes,monitor.save)
        d.uid = 'a'*32
        d.last = Image.new('RGB',(960,360)),[],1000
        d.write('start')
        with self.assertRaises(ValueError):
            monitor.control(dict(op='clear'))
        monitor.control(dict(op='clear',confirm='CLEAR EVENTS'))
        d.finish()
        self.assertTrue(monitor.settings['enabled'])
        self.assertFalse(monitor.alerts)
        self.assertFalse(camera.motion_gallery(dict(op='list'))['events'])
        d.uid = 'b'*32
        d.write('start')
        d.finish()
        self.assertEqual(len(camera.motion_gallery(dict(op='list'))['events']),1)

    def test_filter(self):
        dark = np.zeros((120,320),dtype=np.uint8)
        dust = dark.copy()
        dust.flat[::53] = 160
        for current in (dust,dark+90):
            self.assertFalse(changes(dark,current,[0,1])[0])
        pair = dark.copy()
        pair[48:60,50:66] = pair[48:60,180:196] = 80
        self.assertEqual(len(changes(dark,pair,[.005,.005])[0]),2)
        self.assertFalse(changes(dark,pair,[.006,1])[0])
        self.assertFalse(changes(dark,pair,[0,.004])[0])

    def test_browserless_crossing(self):
        monitor = Monitor(self.path, camera.motion_gallery, None)
        d = Detector(self.boxes, monitor.save)
        for i,x in enumerate([None,40,60,80,100,120,140,140,160,160,160,160,160,160]):
            image = Image.new('RGB',(960,360))
            if x:
                ImageDraw.Draw(image).rectangle((x,80,x+60,140),fill='white')
            live = d.sample(image,1000+200*i)
            if i < 6:
                self.assertFalse(live)
                self.assertFalse(monitor.alerts)
            elif i == 6:
                self.assertTrue(live)
        self.assertEqual([a[1] for a in monitor.alerts],['start','end'])
        uid,start,end = camera.motion_gallery(dict(op='list'))['events'][0]
        self.assertEqual((start,end),(1200,2600))
        self.assertEqual(len(camera.motion_gallery(dict(op='view',id=uid))['frames']),2)

    def test_short_flashes_do_not_accumulate(self):
        d = Detector(self.boxes, self.fail)
        for i,x in enumerate([0,40,60,80,100,120,120,140,160,180,200,220]):
            image = Image.new('RGB',(960,360))
            if x:
                ImageDraw.Draw(image).rectangle((x,80,x+60,140),fill='white')
            self.assertFalse(d.sample(image,1000+200*i))
        d.finish()
