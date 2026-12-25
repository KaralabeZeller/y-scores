import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch

import video_recorder as video


class RecorderTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        runtime = patch.object(video, 'RUNTIME', self.root)
        runtime.start()
        self.addCleanup(runtime.stop)

    def test_idle_push_survives_timeout_but_stalled_connection_expires(self):
        with patch.object(video.subprocess, 'Popen') as proc, patch.object(video, 'waiting_for_publisher') as idle:
            proc.return_value.poll.return_value = None
            capture = video.Capture(self.root, video.command('rtmp://localhost/live/court', True, 2), {})
            capture.last_change -= 60
            idle.return_value = True
            self.assertTrue(capture.poll({}))
            idle.return_value = False
            self.assertTrue(capture.poll({}))
            capture.last_change -= 31
            self.assertFalse(capture.poll({}))

    @unittest.skipUnless(Path('/proc/net/tcp').is_file(), 'Linux socket table')
    def test_real_listener_detection(self):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            sock.listen()
            self.assertTrue(video.waiting_for_publisher(os.getpid()))

    def test_push_address_tracks_network_without_exposing_custom_keys(self):
        source = 'rtmp://192.168.0.228:1935/live/court2'
        config = dict(listen=True, source=source)
        radios = [('wlan1', '192.168.0.171'), ('wlan0', '192.168.0.228')]
        with patch.dict(os.environ, Y_SCORES_WIFI_INTERFACE='wlan0'):
            info = video.listener_info(config, radios)
        self.assertEqual(info['addresses'][0]['ip'], info['ip'])
        self.assertEqual(info['port'], 1935)
        self.assertTrue(info['standard'])
        custom = video.listener_info(dict(config,source=source+'?token=secret'), [])
        self.assertFalse(custom['standard'])
        self.assertNotIn('secret',json.dumps(custom))
        self.assertNotIn('ip',video.listener_info(dict(config,listen=False), []))
        self.assertNotIn('ip',video.listener_info(dict(config,source='rtmp://bad:port'), []))

    def test_default_off_and_no_arming_dead_service(self):
        self.assertEqual(video.status(self.root)['mode'], 'off')
        with self.assertRaises(ValueError):
            video.set_mode(self.root, 'continuous')
        video.write_json(self.root / 'video-status.json', dict(at=time.time()))
        self.assertEqual(video.set_mode(self.root, 'match')['mode'], 'match')
        with self.assertRaises(ValueError):
            video.set_mode(self.root, 'invalid')
        self.assertEqual(video.status(self.root)['mode'], 'match')

    def test_private_settings_and_rotation(self):
        data = dict(revision='', source='rtsp://user:secret@camera/live', court='main',
                    provider='gcs', destination='my-bucket/court', limit='1M',
                    key=dict(type='service_account', private_key='secret', client_email='test@example.org'))
        result = video.save_settings(self.root, data)
        self.assertNotIn('secret', json.dumps(result))
        self.assertTrue(result['settings']['hasKey'])
        remote, env = video.upload_target(video.settings(self.root))
        self.assertEqual(remote, 'ysvideo:my-bucket/court')
        self.assertIn('secret', env['RCLONE_CONFIG_YSVIDEO_SERVICE_ACCOUNT_CREDENTIALS'])
        with self.assertRaises(ValueError):
            video.save_settings(self.root, data)
        update = dict(result['settings'], provider='local', source='')
        video.save_settings(self.root, update)
        self.assertEqual(video.settings(self.root)['source'], data['source'])
        self.assertEqual(video.upload_target(video.settings(self.root)), ('', None))

    def test_windows_destination_and_private_password(self):
        data = dict(revision='', source='rtmp://192.168.4.1:1935/live/court2', listen=True,
                    provider='smb', smbHost='pc', smbUser='operator', smbPassword='private',
                    destination='Recordings/court2', limit='1M')
        with patch.object(subprocess,'run',return_value=subprocess.CompletedProcess([],0,'masked')) as run:
            public = video.save_settings(self.root,data)['settings']
            self.assertNotIn('private',str(run.call_args.args))
        self.assertNotIn('masked',str(public))
        self.assertNotIn('private',str(public))
        target,env = video.upload_target(video.settings(self.root))
        self.assertEqual(target,'yswindows:Recordings/court2')
        self.assertEqual(env['RCLONE_CONFIG_YSWINDOWS_PASS'],'masked')
        with self.assertRaises(ValueError):
            video.save_settings(self.root,dict(public,smbHost='different'))
        with patch.object(subprocess,'run',return_value=subprocess.CompletedProcess([],0,b'bad')):
            with self.assertRaises(ValueError): video.test_delivery(self.root,public,'upload')
        self.assertEqual(public,video.status(self.root)['settings'])

    def test_reject_invalid_settings(self):
        data = dict(revision='', source='rtsp://cam/1', provider='existing', destination='store:folder', limit='1M')
        for change in [dict(source='file:///tmp/x'), dict(listen=True), dict(destination='/tmp'),
                       dict(destination='store:../folder'), dict(limit='--debug'), dict(provider='gcs', destination='bucket')]:
            with self.assertRaises(ValueError):
                video.save_settings(self.root, data | change)
        self.assertFalse((self.root / 'video-settings.json').exists())

    def test_legacy_defaults_and_progress(self):
        video.write_json(self.root / 'video-status.json', dict(active=dict(
            video.public_settings(video.settings(self.root)), hasSource=True)))
        for court in ('one', 'two'):
            data = video.status(self.root)['settings']
            video.save_settings(self.root, dict(data, court=court))
        with patch.dict(os.environ, VIDEO_SOURCE='rtsp://legacy/live'):
            self.assertEqual(video.settings(self.root)['source'], 'rtsp://legacy/live')
        report = {}
        video.update_stats([b'not json', b'{"stats":{"bytes":40,"totalBytes":100,"speed":5,"eta":12}}'], report)
        self.assertEqual(report, dict(done=40, size=100, speed=5, eta=12))

    def test_live_queue_includes_new_segments_during_transfer(self):
        for name in ('one.ready', 'two.verified', 'three.capture', 'four.part'):
            (self.root / name).mkdir()
        self.assertEqual(video.queue_counts(self.root), dict(pending=1, verified=1))
        (self.root / 'four.part').rename(self.root / 'four.ready')
        self.assertEqual(video.queue_counts(self.root), dict(pending=2, verified=1))
        (self.root / 'one.ready').rename(self.root / 'one.verified')
        self.assertEqual(video.queue_counts(self.root), dict(pending=1, verified=2))

    def test_retry_uses_oldest_remaining_folder(self):
        for n in range(6):
            (self.root / f'{n}.ready').mkdir()
        calls = []
        class Stop:
            def is_set(self):
                return len(calls) >= 6
            def wait(self, seconds):
                return False
        def send(folder, *args):
            calls.append(folder.stem)
            if folder.stem == '2':
                raise OSError('temporary disconnect')
            folder.rename(folder.with_suffix('.verified'))
        config = dict(revision=1,destination='test',provider='rclone',limit='')
        with patch.object(video,'settings',return_value=config), patch.object(
                video,'upload_target',return_value=('test',{})), patch.object(
                video,'transfer',side_effect=send):
            video.uploads(self.root, Stop(), {})
        self.assertEqual(calls, ['0','1','2','2','3','4'])
        self.assertTrue((self.root/'2.ready').exists())

    def test_automatic(self):
        local = dict(mode='manual', started=True, running=False)
        self.assertTrue(video.wanted('match', local))
        self.assertFalse(video.wanted('match', dict(local, finished=True)))
        self.assertFalse(video.wanted('match', dict(local, started=False)))
        self.assertTrue(video.wanted('match', dict(mode='match', matchId='abc')))
        self.assertFalse(video.wanted('match', dict(mode='logo')))
        self.assertFalse(video.wanted('off', local))
        self.assertTrue(video.wanted('continuous', {}))

    def segment(self, number, suffix='ready', session=None, root=None):
        session = session or '20261221T080000Z-' + 'a'*32
        folder = (root or self.root) / f'{session}-{number:08d}.{suffix}'
        folder.mkdir()
        (folder/'metadata.json').write_bytes(b'{}')
        (folder/'video.ts').write_bytes(b'video')
        return folder

    def test_cleanup_all_closes_open_segment(self):
        session = '20261221T090000Z-' + 'b'*32
        preview, _ = video.inventory(self.root, session, {})
        video.write_json(self.root/'video-status.json', dict(at=time.time(), cleanup=preview))
        video.request_cleanup(dict(scope='all', token=preview['all']['token'], confirm=True, confirmAll=True))
        report = {}
        with patch.object(video, 'Capture') as capture:
            capture.close.side_effect = lambda: self.segment(1, session=session)
            video.process_cleanup(self.root, session, report, capture)
            capture.close.assert_called_once()
        self.assertTrue(report['cleanupResult']['closed'])
        self.assertEqual(report['cleanupResult']['removed'], 1)

    def test_cleanup_scopes(self):
        for scope in video.SCOPES:
            with self.subTest(scope=scope), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                ready = self.segment(1, root=root)
                verified = self.segment(2, 'verified', root=root)
                live = '20261221T090000Z-' + 'b'*32
                closed = self.segment(4, session=live, root=root)
                uploaded = self.segment(6, 'verified', session=live, root=root)
                protected = [self.segment(3, root=root), self.segment(5, 'part', root=root)]
                report = dict(uploading=True, segment=protected[0].stem)
                preview, _ = video.inventory(root, live, report)
                self.assertEqual(set(preview), {'verified','all'})
                self.assertEqual(preview['all']['bytes'], 35)
                self.assertEqual(preview['verified']['count'], 2)
                video.write_json(self.root/'video-status.json', dict(at=time.time(), cleanup=preview))
                job = video.request_cleanup(dict(scope=scope, token=preview[scope]['token'], confirm=True, confirmAll=scope=='all'))
                video.process_cleanup(root, live, report)
                self.assertEqual(report['cleanupResult']['id'], job['id'])
                self.assertEqual(report['cleanupResult']['removed'], preview[scope]['count'])
                self.assertEqual(ready.exists(), scope=='verified')
                self.assertFalse(verified.exists())
                self.assertFalse(uploaded.exists())
                self.assertEqual(closed.exists(), scope=='verified')
                self.assertEqual(protected[0].exists(), scope=='verified')
                self.assertTrue((protected[1]/'video.ts').exists())

    def test_cleanup_rejects_unconfirmed_stale_and_unrelated_files(self):
        first = self.segment(1)
        extra = self.segment(2)
        (extra/'keep.txt').touch()
        preview, _ = video.inventory(self.root, None, {})
        self.assertEqual(preview['all']['count'], 1)
        video.write_json(self.root/'video-status.json', dict(at=time.time(), cleanup=preview))
        data = dict(scope='all', token=preview['all']['token'])
        with self.assertRaises(ValueError):
            video.request_cleanup(data)
        with self.assertRaises(ValueError):
            video.request_cleanup(dict(data, confirm=True))
        video.request_cleanup(dict(data, confirm=True, confirmAll=True))
        second = self.segment(3)
        report = {}
        video.process_cleanup(self.root, None, report)
        self.assertTrue(report['cleanupResult']['stale'])
        self.assertTrue(all(p.exists() for p in (first, second, extra)))

    def test_remember_inputs_separately(self):
        pull = 'rtsp://camera:secret@host/live'
        push = 'rtmp://localhost/live/private-key'
        data = dict(revision='', source=pull, court='main', provider='local', limit='1M')
        for source in (pull, push, '/dev/video0', 'android:usb'):
            result = video.save_settings(self.root, dict(data, source=source, listen=source==push))
            self.assertNotIn('secret', json.dumps(result))
            self.assertNotIn('private-key', json.dumps(result))
            data = result['settings']
        self.assertEqual(data['lastUsbDevice'], '/dev/video0')
        self.assertEqual(data['inputEndpoints']['pull'], 'rtsp://host')
        for kind,source in [('pull',pull), ('push',push)]:
            data = video.save_settings(self.root, dict(data, source='', restoreInput=kind, listen=kind=='push'))['settings']
            self.assertEqual(video.settings(self.root)['source'],source)
        with self.assertRaises(ValueError):
            video.save_settings(self.root,dict(data,source='',restoreInput='pull',listen=True))

    def test_android_camera_is_distinct_from_v4l2(self):
        data = dict(revision='', source='android:usb', court='main', provider='local', limit='1M')
        saved = video.save_settings(self.root, data)['settings']
        self.assertTrue(saved['androidPhone'])
        self.assertEqual(saved['usbDevice'], '')
        for bad in (dict(source='android:usb;noop'), dict(source='android://host'), dict(listen=True)):
            with self.assertRaises(ValueError):
                video.save_settings(self.root, dict(saved, source='android:usb') | bad)
        args = video.command('android:usb', False)
        self.assertIn('h264', args)
        self.assertNotIn('v4l2', args)
        with patch.object(video.android_camera, 'SERVER', self.root / 'absent'):
            with self.assertRaises(ValueError):
                video.Capture(self.root, args, {})
        self.assertFalse(list(self.root.glob('*.capture')))
        self.assertFalse(video.save_settings(self.root,dict(saved,source='/dev/video0'))['settings']['androidPhone'])

    def test_usb_settings_and_network_switch(self):
        source = '/dev/v4l/by-path/platform-xhci.0-usb-0:1.2:1.0-video-index0'
        data = dict(revision='', source=source, court='main', provider='local', limit='1M')
        saved = video.save_settings(self.root, data)['settings']
        self.assertEqual(saved['usbDevice'], source)
        self.assertFalse(saved['listen'])
        args = video.command(source, False)
        self.assertEqual(args[args.index('-i')-2:args.index('-i')+2], ['-f','v4l2','-i',source])
        self.assertIn('libx264', args)
        for bad in ('/dev/video0/../passwd', '/dev/video0?raw', '/dev/sda', '/tmp/video0'):
            with self.assertRaises(ValueError):
                video.save_settings(self.root, dict(saved, source=bad))
        with self.assertRaises(ValueError):
            video.save_settings(self.root, dict(saved, source=source, listen=True))
        switched = video.save_settings(self.root, dict(saved, source='rtsp://secret@host/video'))
        self.assertEqual(switched['settings']['usbDevice'], '')
        self.assertNotIn('secret', json.dumps(switched))

    def test_usb_discovery(self):
        sysfs, dev = self.root/'sys', self.root/'dev'
        dev.mkdir()
        for n in (0, 1):
            entry = sysfs/f'video{n}'
            (entry/'device/driver').mkdir(parents=True)
            (entry/'index').write_text(str(n))
            (entry/'name').write_text('Webcam')
            (dev/entry.name).touch()
        resolve = Path.resolve
        def driver(path, strict=False):
            return Path('uvcvideo') if path.name == 'driver' else resolve(path, strict=strict)
        self.assertEqual(video.usb_cameras(sysfs, dev), [])
        with patch.object(Path, 'resolve', driver):
            self.assertEqual(video.usb_cameras(sysfs, dev), [
                dict(source='/dev/video0', label='Webcam (video0)')])
            (dev/'video0').unlink()
            self.assertEqual(video.usb_cameras(sysfs, dev), [])

    @unittest.skipUnless(os.getenv('Y_SCORES_USB_TEST') == '1', 'optional FFmpeg USB encoder test')
    def test_usb_video_segments(self):
        args = video.command('/dev/video0', False, 1)
        args[args.index('v4l2')] = 'lavfi'
        args[args.index('/dev/video0')] = 'testsrc2=size=320x240:rate=25:duration=3'
        subprocess.run(args, cwd=self.root, check=True, timeout=20)
        clips = list(self.root.glob('*.ts'))
        self.assertEqual(len(clips), 3)
        for clip in clips:
            subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(clip),'-f','null','-'],
                           check=True, timeout=10)

    def test_stream_copy(self):
        args = video.command('rtsp://camera/path', False)
        self.assertIn('tcp', args)
        self.assertEqual(args[args.index('-c') + 1], 'copy')
        self.assertIn('-listen', video.command('rtmp://localhost/live/court', True))
        with self.assertRaises(ValueError):
            video.command('file:///etc/passwd', False)

    def test_bind_mount_on_system_disk_is_rejected(self):
        with patch.object(video, 'DISK') as disk:
            disk.is_mount.return_value = True
            disk.stat.return_value.st_dev = disk.parent.stat.return_value.st_dev = 1
            self.assertFalse(video.disk_available())
            disk.stat.return_value.st_dev = 2
            self.assertTrue(video.disk_available())

    def test_crash_recovery_and_failed_verification(self):
        folder = self.root / 'abc.capture'
        folder.mkdir()
        (folder / '00000001.ts').write_bytes(b'footage')
        video.write_json(folder / 'session.json', dict(session='abc'))
        video.recover(self.root)
        ready = self.root / 'abc-00000001.ready'
        self.assertTrue(video.read_json(ready / 'metadata.json')['interrupted'])
        with patch.object(video, 'run_transfer', side_effect=[None, subprocess.CalledProcessError(1, 'check')]):
            with self.assertRaises(subprocess.CalledProcessError):
                video.transfer(ready, 'cloud:bucket', '1M')
        self.assertEqual((ready / 'video.ts').read_bytes(), b'footage')
        ready.rename(ready.with_suffix('.part'))
        video.recover(self.root)
        self.assertTrue(ready.exists())

    @unittest.skipUnless(os.getenv('Y_SCORES_VIDEO_TEST') == '1', 'optional FFmpeg and rclone integration')
    def test_rtmp_and_verified_copy(self):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            url = f'rtmp://127.0.0.1:{sock.getsockname()[1]}/live/court'
        capture = video.Capture(self.root, video.command(url, True, 2), {'localGameId': 'fixture'})
        time.sleep(1)
        try:
            with subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-re', '-f', 'lavfi', '-i',
                                   'testsrc2=size=320x240:rate=25', '-t', '6', '-c:v', 'libx264',
                                   '-g', '25', '-preset', 'ultrafast', '-f', 'flv', url]) as publisher:
                deadline = time.monotonic() + 15
                queued_during_stream = False
                while publisher.poll() is None and time.monotonic() < deadline:
                    capture.poll({'localGameId': 'fixture'})
                    queued_during_stream |= any(self.root.glob('*.ready'))
                    time.sleep(.2)
                if publisher.poll() is None:
                    publisher.kill()
                self.assertEqual(publisher.wait(), 0)
                self.assertTrue(queued_during_stream)
            capture.process.wait(timeout=10)
        finally:
            capture.close()
        segments = sorted(self.root.glob('*.ready'))
        self.assertGreaterEqual(len(segments), 2)
        remote = self.root / 'remote'
        first = segments[0]
        self.assertIsNotNone(json.loads((first / 'metadata.json').read_text())['mediaSeconds'])
        video.transfer(first, str(remote), '10M')
        verified = first.with_suffix('.verified')
        self.assertEqual((verified / 'video.ts').read_bytes(), (remote / first.stem / 'video.ts').read_bytes())
        self.assertEqual(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                         '-show_entries', 'stream=codec_name', '-of', 'csv=p=0', str(verified / 'video.ts')])
                         .splitlines()[0], b'h264')
