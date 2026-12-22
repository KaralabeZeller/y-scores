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
