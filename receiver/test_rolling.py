import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from receiver import inspect_one, inventory, stitch, video_packets
from rolling import Rolling, Settings
from library import Library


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

    def library(self):
        self.catalog = Library(self.worker,lambda: inventory(self.inbox))
        self.catalog.scan()

    def act(self,action,active=set,**values):
        name=self.session
        self.catalog.action(dict(session=name,action=action,
            version=self.catalog.rows[name]['version'],**values),active)

    def test_manage_partial_and_late_arrival(self):
        self.part(8,b'first')
        self.part(10,b'last')
        self.library()
        self.act('edit',title='Mexico final',collection='Court 1')
        self.act('dismiss')
        self.restart()
        self.library()
        row=self.catalog.rows[self.session]
        self.assertTrue(row['dismissed'])
        self.assertEqual(row['title'],'Mexico final')
        self.assertEqual(row['inputs'][0]['gaps'],'0–7, 9')
        self.act('restore')
        def fake(files,path,status):
            path.write_bytes(b''.join(p.read_bytes() for p in files))
            return 6,False
        self.worker.stitch=fake
        self.act('recover')
        self.worker.pool.shutdown()
        self.catalog.scan()
        path=Path(self.catalog.rows[self.session]['recovery']['location'])
        self.assertEqual(path.read_bytes(),b'firstlast')
        self.assertEqual(self.worker.next.get(self.session,0),0)
        self.part(0)
        self.catalog.scan()
        self.assertEqual(self.catalog.rows[self.session]['count'],1)
        self.assertTrue(path.exists())
        with self.assertRaises(ValueError):
            self.act('all',confirm='DELETE')

    def test_delete_stale_confirm_active_and_unknown_files(self):
        part=self.part(2)
        self.library()
        with self.assertRaises(ValueError):
            self.act('all')
        with self.assertRaises(ValueError):
            self.act('chunks',lambda:{self.session},confirm='DELETE')
        self.part(3)
        with self.assertRaises(ValueError):
            self.act('chunks',confirm='DELETE')
        (part/'notes').write_bytes(b'extra')
        with self.assertRaises(ValueError):
            self.act('all',confirm='DELETE')
        self.assertTrue((part/'video.ts').exists())
        (part/'notes').unlink()
        self.act('chunks',confirm='DELETE')
        self.assertEqual(self.catalog.rows,{})

    def test_output_deletion_persists_without_reassembly(self):
        part=self.part(0)
        output=self.root/'mp4'/(self.session+'.mp4')
        output.write_bytes(b'old')
        output.with_suffix('.json').write_text(json.dumps(dict(signature=[[4,1,1]],duration=4,bytes=3)))
        self.library()
        self.act('output',confirm='DELETE')
        self.assertFalse(output.exists())
        self.assertTrue(part.exists())
        self.restart()
        self.library()
        self.assertEqual(self.catalog.rows[self.session]['state'],'Output deleted')
        self.act('all',confirm='DELETE')
        self.assertFalse(part.exists())
        self.assertEqual(self.catalog.rows,{})

    def test_clear_sources_keeps_ready_file(self):
        self.part(0)
        output=self.root/'mp4'/(self.session+'.mp4')
        output.write_bytes(b'old')
        output.with_suffix('.json').write_text(json.dumps(dict(signature=[[4,1,1]],duration=4,bytes=3)))
        self.library()
        self.act('chunks',confirm='DELETE')
        self.assertEqual(self.catalog.rows[self.session]['state'],'Ready')
        self.assertEqual(output.read_bytes(),b'old')
        self.assertFalse(inventory(self.inbox))

    def test_partial_survives_chunk_removal_and_can_be_deleted(self):
        self.part(8)
        self.library()
        def fake(files,path,status):
            path.write_bytes(b'partial')
            return 3,False
        self.worker.stitch=fake
        self.act('recover')
        self.worker.pool.shutdown()
        self.catalog.scan()
        self.act('chunks',confirm='DELETE')
        self.restart()
        self.library()
        path=Path(self.catalog.rows[self.session]['recovery']['location'])
        self.assertEqual(path.read_bytes(),b'partial')
        self.act('partial',confirm='DELETE')
        self.assertFalse(path.exists())
        self.assertFalse(self.catalog.rows)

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
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[self.session]['inputs'], [dict(session=self.session,
            received=2, assembled=1, missing=1, highest=2, waiting='Waiting for segment 1')])
        self.part(1)
        row = self.scan()[self.session]
        self.assertEqual(row['count'], 3)
        self.assertIsNone(row['inputs'][0]['waiting'])

    def test_gap_before_first_segment(self):
        self.part(8)
        self.part(9)
        row = self.scan()[self.session]
        self.assertEqual(row['state'], 'Waiting for segment 0')
        self.assertEqual(row['inputs'][0]['received'], 2)
        self.assertEqual(row['inputs'][0]['missing'], 8)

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
