import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from receiver import Assembler, inventory, inspect_parts, audio_failure


class ReceiverTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.session = '20261215T010203Z-' + 'b'*32
        self.output = self.root / (self.session+'.mp4')

    def part(self, index, media=b'1234'):
        folder = self.root / f'{self.session}-{index:08d}'
        folder.mkdir()
        (folder/'metadata.json').write_text(json.dumps(dict(session=self.session,
            sequence=index, bytes=len(media))))
        (folder/'video.ts').write_bytes(media)
        return folder

    def parts(self):
        return inventory(self.root)[self.session]

    def test_out_of_order_gap_and_truncation(self):
        self.part(1)
        with self.assertRaisesRegex(ValueError,'segment 0'):
            inspect_parts(self.session, self.parts())
        first = self.part(0)
        files, _ = inspect_parts(self.session, self.parts())
        self.assertEqual(files[0], first/'video.ts')
        files[0].write_bytes(b'1')
        with self.assertRaisesRegex(ValueError,'complete'):
            inspect_parts(self.session, self.parts())

    def test_invalid_identity_and_unknown_directories(self):
        (self.root/'other').mkdir()
        self.assertFalse(inventory(self.root))
        (self.part(0)/'metadata.json').write_text('{"sequence":0,"session":"../x"}')
        with self.assertRaisesRegex(ValueError,'identity'):
            inspect_parts(self.session, self.parts())

    def test_audio_diagnostics(self):
        self.assertTrue(audio_failure(b'[aost#0:1/copy @ 123] Non-monotonic DTS; previous: 2733029'))
        self.assertTrue(audio_failure(b'[aac @ 123] Prediction is not allowed in AAC-LC.'))
        self.assertFalse(audio_failure(b'[vost#0:0/copy @ 123] Non-monotonic DTS'))

    def test_empty_audio_requires_every_segment(self):
        self.part(0)
        self.part(1)
        error = subprocess.CalledProcessError(1,'ffmpeg',stderr=b'sample rate not set')
        for empty in (True, False):
            row = {}
            def export(cmd, **kwargs):
                if '-c' in cmd:
                    raise error
                self.assertEqual('-an' in cmd, empty)
                Path(cmd[-1]).write_bytes(b'mp4')
            with patch('subprocess.run',side_effect=export), patch('receiver.empty_audio',
                    side_effect=[True, empty]), patch('receiver.verify_video'), patch(
                    'receiver.verify_repair'), patch('subprocess.check_output',return_value=b'2'):
                Assembler(self.root,quiet=0).process(self.session,self.parts(),row)
            self.assertEqual(row.get('videoOnly',False),empty)
            self.assertEqual(row['audioRepaired'],not empty)
            self.output.unlink()

    def test_unrelated_failure_preserves_previous_video(self):
        self.part(0)
        self.output.write_bytes(b'old')
        error = subprocess.CalledProcessError(1,'ffmpeg',stderr=b'No space left on device')
        with patch('subprocess.run',side_effect=error) as run:
            with self.assertRaises(subprocess.CalledProcessError):
                Assembler(self.root,0).process(self.session,self.parts(),{})
            self.assertEqual(run.call_count,1)
        self.assertEqual(self.output.read_bytes(),b'old')

    def test_settling(self):
        self.part(0)
        row = {}
        Assembler(self.root).process(self.session,self.parts(),row)
        self.assertEqual(row['state'],'Settling')
        self.assertFalse(self.output.exists())

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'needs FFmpeg')
    def test_real_segments_late_arrival_and_restart(self):
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=320x180:rate=25',
                        '-f','lavfi','-i','sine=frequency=440','-t','4','-c:v','libx264','-preset','ultrafast',
                        '-g','50','-c:a','aac','-f','segment','-segment_time','2','%d.ts'],
                       cwd=self.root, check=True)
        self.part(0,(self.root/'0.ts').read_bytes())
        worker = Assembler(self.root,quiet=0)
        row = {}
        worker.process(self.session,self.parts(),row)
        self.assertAlmostEqual(row['duration'],2,delta=.2)
        self.assertFalse(row['audioRepaired'])
        self.part(1,(self.root/'1.ts').read_bytes())
        real_run = subprocess.run
        def fail_copy(cmd, **kwargs):
            if '-c' in cmd and 'copy' in cmd:
                raise subprocess.CalledProcessError(1,cmd,stderr=b'[aost#0:1/copy] Non-monotonic DTS')
            return real_run(cmd, **kwargs)
        with patch('subprocess.run',side_effect=fail_copy):
            with patch('receiver.video_packets',side_effect=[50,50,50]):
                with self.assertRaisesRegex(ValueError,'packet count'):
                    worker.process(self.session,self.parts(),row)
                self.assertFalse(self.output.with_suffix('.partial.mp4').exists())
                self.assertFalse(json.loads(self.output.with_suffix('.json').read_text())['audioRepaired'])
            worker.process(self.session,self.parts(),row)
        self.assertTrue(row['audioRepaired'])
        self.assertAlmostEqual(row['duration'],4,delta=.2)
        self.assertEqual(row['state'],'Ready')
        before = self.output.stat().st_mtime_ns
        row = {}
        Assembler(self.root).process(self.session,self.parts(),row)
        self.assertTrue(row['audioRepaired'])
        self.assertEqual(self.output.stat().st_mtime_ns,before)
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(self.output),'-map','0:v','-map','0:a',
                        '-f','null','-'],check=True)
