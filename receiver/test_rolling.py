import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from receiver import inspect_one, inventory, stitch, video_packets
from rolling import Rolling, Settings


class RollingTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.inbox = self.root/'in'
        self.inbox.mkdir()
        self.now = 1000
        self.session = '20261215T010203Z-'+'b'*32
        self.restart()

    def restart(self):
        self.settings = Settings(self.root/'mp4', self.root/'live')
        self.worker = Rolling(self.settings, self.inbox, inspect_one, stitch, lambda:self.now)
        self.addCleanup(self.worker.pool.shutdown)

    def part(self, i, data=b'AAAA', session=None, match='game', court='Court 2'):
        session = session or self.session
        path = self.inbox/f'{session}-{i:08d}'
        path.mkdir()
        (path/'metadata.json').write_text(json.dumps(dict(session=session,sequence=i,
            bytes=len(data),courtId=court,contexts=[dict(matchId=match)])))
        (path/'video.ts').write_bytes(data)
        return path

    def scan(self):
        return self.worker.scan(inventory(self.inbox))

    def test_prefix_partial_gap_restart_and_retry(self):
        self.part(0)
        self.part(2,b'CCCC')
        path = self.part(1,b'BBBB')/'video.ts'
        path.write_bytes(b'BB')
        row = self.scan()[self.session]
        ts = Path(row['location'])
        self.assertEqual(row['remaining'],300)
        self.assertEqual(ts.read_bytes(),b'AAAA')
        with ts.open('ab') as out:
            out.write(b'half')
        self.restart()
        self.scan()
        self.assertEqual(ts.read_bytes(),b'AAAA')
        self.now += 299
        path.write_bytes(b'BBBB')
        self.scan()
        self.assertEqual(ts.read_bytes(),b'AAAABBBBCCCC')
        ts.unlink()
        self.assertEqual(self.scan()[self.session]['remaining'],300)
        self.assertEqual(ts.read_bytes(),b'AAAABBBBCCCC')

    def test_paths_reconnect_and_context(self):
        self.settings.save(dict(self.settings.value,liveFolder='A/B',finalFolder='Final',idleMinutes=3))
        self.part(0)
        self.scan()
        self.restart()
        self.assertEqual(self.settings.value['idleMinutes'],3)
        self.settings.save(dict(self.settings.value,liveFolder='Next'))
        self.part(0,b'CCCC',self.session.replace('010203','010204'))
        other = self.session.replace('010203','010205')
        self.part(0,b'DDDD',other,match='another')
        rows = self.scan()
        self.assertEqual(len(rows),2)
        self.assertEqual(Path(rows[self.session]['location']).parent,self.root/'live/A/B')
        self.assertEqual(Path(rows[self.session]['location']).read_bytes(),b'AAAACCCC')
        self.assertEqual(Path(rows[other]['location']).parent,self.root/'live/Next')

    def test_reconnect_optional_and_gap_waits(self):
        self.settings.save(dict(self.settings.value, reconnect=False))
        self.part(0)
        self.part(2)
        other = self.session.replace('010203','010204')
        self.part(0, session=other)
        rows = self.scan()
        self.assertEqual(rows[self.session]['count'], 1)
        self.assertEqual(rows[other]['count'], 1)
        self.assertEqual(rows[self.session+'-pending']['state'], 'Waiting for segment 1')
        self.part(1)
        self.assertEqual(self.scan()[self.session]['count'], 3)

    def test_reject_unsafe_settings(self):
        for name in ['../bad','/tmp','D:/test','a\\b','test/..','CON','file.']:
            with self.assertRaises(ValueError):
                self.settings.save(dict(self.settings.value,liveFolder=name))
        for value in [False,0,1441,'1',1.5]:
            with self.assertRaises(ValueError):
                self.settings.save(dict(self.settings.value,idleMinutes=value))

    def test_legacy_and_late(self):
        self.part(0)
        output = self.root/'mp4'/(self.session+'.mp4')
        output.write_bytes(b'old')
        output.with_suffix('.json').write_text(json.dumps(dict(signature=[[4,1,1]],duration=4,bytes=3)))
        self.assertEqual(self.scan()[self.session]['state'],'Ready')
        self.part(1,b'late')
        rows = self.scan()
        self.assertEqual(len(rows),2)
        self.assertEqual(Path(rows[self.session+'-00000001']['location']).read_bytes(),b'late')
        self.assertEqual(output.read_bytes(),b'old')

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'needs FFmpeg')
    def test_real_media_timeout_and_late_part(self):
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=320x180:rate=25',
                        '-f','lavfi','-i','sine=frequency=440','-t','6','-c:v','libx264','-preset','ultrafast',
                        '-g','50','-c:a','aac','-f','segment','-segment_time','2','%d.ts'],
                       cwd=self.root, check=True)
        for i in range(2):
            self.part(i,(self.root/f'{i}.ts').read_bytes())
            self.now += 45
            row = self.scan()[self.session]
            self.assertEqual(video_packets(Path(row['location'])),50*(i+1))
        self.settings.save(dict(self.settings.value,early=False,finalFolder='New'))
        self.now += 300
        self.part(2,(self.root/'2.ts').read_bytes())
        rows = self.scan()
        second = self.session+'-00000002'
        self.assertEqual(rows[second]['state'],'Waiting')
        self.assertNotIn('file',rows[second])
        self.worker.jobs[self.session][0].result(timeout=30)
        rows = self.scan()
        self.assertEqual(rows[self.session]['state'],'Ready')
        self.assertFalse(Path(row['location']).exists())
        self.assertEqual(video_packets(Path(rows[self.session]['location'])),100)
        self.now += 300
        self.scan()
        self.worker.jobs[second][0].result(timeout=30)
        rows = self.scan()
        self.assertEqual(Path(rows[second]['location']).parent,self.root/'mp4/New')
        self.assertEqual(video_packets(Path(rows[second]['location'])),50)
        self.restart()
        self.assertEqual([r['state'] for r in self.scan().values()],['Ready','Ready'])
