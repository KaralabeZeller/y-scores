import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw

import reolink_camera as camera
from motion import Monitor, Detector, changes, limits


class MotionTest(unittest.TestCase):
    def test_display_padding(self):
        from motion import display_box, draw_boxes
        box = (100, 40, 140, 64)
        self.assertEqual(display_box(box), (95, 37, 145, 67))
        self.assertEqual(display_box((0,0,320,120)), (0,0,320,120))
        self.assertAlmostEqual(display_box((10,10,13,15))[0], 9.625)
        for scale in (3, 12):
            im = Image.new('RGB',(320*scale,120*scale))
            draw_boxes(im,[box])
            self.assertEqual(im.getbbox(),(95*scale,37*scale,145*scale,67*scale))
            self.assertEqual(im.getpixel((100*scale,40*scale)),(0,0,0))

    def test_sync_preserves_camera_preferences_and_reads_back(self):
        from unittest.mock import Mock
        from datetime import datetime
        device = Mock()
        settings = dict(Time=dict(timeZone=21600,hourFmt=0,timeFmt='YYYY/MM/DD',isDst=0),
                        Dst=dict(enable=0))
        device.call.return_value = dict(value=settings)
        with patch('datetime.datetime') as dt, patch.object(camera,'clock_snapshot') as read:
            dt.now.return_value = datetime(2026,12,27,1,23,45)
            read.return_value = dict(difference=0)
            self.assertEqual(camera.sync_clock(device)['applied'],'2026-12-27 01:23:45')
            read.assert_called_once_with(device)
        device.call.assert_called_with('SetTime',dict(Dst=settings['Dst'],Time=dict(
            timeZone=21600,hourFmt=0,timeFmt='YYYY/MM/DD',year=2026,mon=12,day=27,hour=1,min=23,sec=45)))

    def test_faint_motion_extends_only_a_confirmed_track(self):
        for confirmed in (False,True):
            events = []
            detector = Detector(self.boxes,events.append)
            for i in range(24):
                im = Image.new('RGB',(960,360))
                if 1<=i<=17:
                    x = 60+i*15
                    level = 90 if confirmed and i<=7 else 14
                    ImageDraw.Draw(im).rectangle((x,120,x+39,164),fill=(level,)*3)
                detector.sample(im,i*200)
            self.assertEqual([e['time'] for e in events],[200,3400] if confirmed else [])

    def test_exit_and_distant_motion_keep_last_visible_frame(self):
        events = []
        d = Detector([[0,0,.01,.01],[0,0,.5,.5]],events.append)
        for i in range(17):
            im = Image.new('RGB',(960,360))
            if 1<=i<=10:
                ImageDraw.Draw(im).rectangle((720+24*(i-1),150,743+24*(i-1),197),fill='white')
            if i == 12:
                ImageDraw.Draw(im).rectangle((50,50,100,100),fill='white')
            d.sample(im,i*200)
        self.assertEqual([e['time'] for e in events],[200,2000])
        self.assertGreaterEqual(events[-1]['boxes'][0][0],310)

    def test_frame_match_prefers_subject_and_rejects_empty(self):
        import numpy as np
        from motion import MainFrames
        frames = np.zeros((3,120,320),np.uint8)
        frames[1,30:44,80:92] = 180
        event = dict(reference=frames[1].copy(),boxes=[(80,30,92,44)])
        self.assertEqual(MainFrames.match(event,frames),1)
        self.assertIsNone(MainFrames.match(event,frames[:1]))

    def test_preview_and_delete_one(self):
        import base64, io
        monitor = Monitor(self.path, camera.motion_gallery, None)
        d = Detector(self.boxes, monitor.save)
        for key in ('a','b'):
            d.uid = key*32
            d.last = Image.new('RGB',(960,360)),[],1000
            d.write('start')
            if key=='a':
                d.finish()
        call = camera.motion_gallery
        uid = 'a'*32
        preview = call(dict(op='preview',id=uid))['frames']
        self.assertEqual(len(preview),2)
        self.assertEqual(Image.open(io.BytesIO(base64.b64decode(preview[0][1]))).width,768)
        self.assertEqual(call(dict(op='original',id=uid,side='start'))['jpeg'],
                         call(dict(op='view',id=uid))['frames'][0][1])
        with self.assertRaises(ValueError):
            monitor.control(dict(op='delete',id=uid))
        monitor.control(dict(op='delete',id='b'*32,confirm='DELETE EVENT'))
        d.finish()
        self.assertEqual([e[0] for e in call(dict(op='list'))['events']], [uid])
        self.assertTrue(all(a[0]==uid for a in monitor.alerts))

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

    def test_sound_survives_restart_without_resetting_detector(self):
        make = lambda: Monitor(self.path, camera.motion_gallery, None)
        m = make()
        m.control(dict(op='monitor', enabled=True, boxes=self.boxes, revision=0))
        settings = m.settings
        change = dict(op='monitor', sound=True, soundRevision=0)
        m.control(change)
        self.assertIs(m.settings, settings)
        restored = make()
        with self.assertRaises(ValueError):
            restored.control(change)
        data = restored.control(dict(op='monitor'))
        self.assertTrue(data['sound'] and data['enabled'])
        self.assertEqual(data['boxes'], self.boxes)
        restored.control(dict(change, sound=False, soundRevision=1))
        self.assertFalse(make().control(dict(op='monitor'))['sound'])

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
