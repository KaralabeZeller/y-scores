"""Local Reolink substream analysis. No browser or video recorder dependency."""
import base64
import io
import json
import os
import select
import sqlite3
import subprocess
import threading
import time
import uuid
from collections import deque
from contextlib import closing

import numpy as np
from PIL import Image, ImageDraw


def limits(boxes):
    if not isinstance(boxes, list) or len(boxes) != 2:
        raise ValueError('Expected two sizes')
    areas = []
    for box in boxes:
        if box is None:
            areas.append(None)
            continue
        if not isinstance(box, list) or len(box) != 4 or not all(
                type(n) in (int, float) and 0 <= n <= 1 for n in box):
            raise ValueError('Invalid box')
        x, y, w, h = box
        if x+w > 1.000001 or y+h > 1.000001 or w*h < 1/38400:
            raise ValueError('Invalid size')
        areas.append(w*h)
    if None not in areas and areas[0] > areas[1]:
        raise ValueError('Reversed sizes')
    return areas


def changes(previous, current, areas):
    mask = np.abs(current.astype(np.int16) - previous) >= 16
    if mask.mean() > .30:
        return [], set()
    cells = mask.reshape(15, 8, 40, 8).sum(axis=(1, 3))
    blocks = np.stack([cells[y:y+14, x:x+39] for y in range(2) for x in range(2)])
    pending = set(zip(*np.nonzero(((blocks >= 7).sum(axis=0) >= 2) & (blocks.sum(axis=0) >= 42))))
    boxes, hits = [], set()
    while pending:
        group = [pending.pop()]
        left, top, right, bottom = 320, 120, 0, 0
        for y, x in group:
            for j in range(y-1, y+2):
                for i in range(x-1, x+2):
                    if (j, i) in pending:
                        pending.remove((j, i))
                        group.append((j, i))
            ys, xs = np.nonzero(mask[y*8:y*8+16, x*8:x*8+16])
            left, top = min(left, x*8+xs.min()), min(top, y*8+ys.min())
            right, bottom = max(right, x*8+xs.max()+1), max(bottom, y*8+ys.max()+1)
        if areas[0] <= (right-left)*(bottom-top)/38400 <= areas[1]:
            boxes.append(tuple(map(int, (left, top, right, bottom))))
            hits.update(group)
    return boxes, hits


class Detector:
    def __init__(self, boxes, save):
        self.areas = limits(boxes)
        self.save = save
        self.previous = self.last = self.uid = None
        self.hits = set()
        self.candidate = None
        self.count = 0
        self.quiet = 0

    def write(self, op):
        frame, boxes, ts = self.last
        image = frame.copy()
        pen = ImageDraw.Draw(image)
        for x, y, r, b in boxes:
            pen.rectangle((x*3, y*3, r*3-1, b*3-1), outline='#ffde00', width=3)
        buf = io.BytesIO()
        image.save(buf, 'JPEG', quality=76)
        self.save(dict(op=op, id=self.uid, time=ts, boxes=boxes, jpeg=base64.b64encode(buf.getvalue()).decode()))

    def finish(self):
        if self.uid:
            self.write('end')
            self.uid = None

    def sample(self, frame, ts):
        current = np.asarray(frame.resize((320, 120)).convert('L'))
        previous, self.previous = self.previous, current
        if previous is None:
            return []
        boxes, hits = changes(previous, current, self.areas)
        if not hits:
            self.candidate = None
            self.quiet += 1
            if self.quiet >= 5:
                self.finish()
        else:
            self.quiet = 0
            if not self.uid:
                if self.candidate is None or not any(abs(y-a)<=3 and abs(x-b)<=4
                                                     for y,x in hits for a,b in self.hits):
                    self.candidate = frame, boxes, ts
                    self.count = 1
                else:
                    self.count += 1
                self.hits = hits
                if self.count < 6 or ts - self.candidate[2] < 1000:
                    return []
                self.last, self.candidate = self.candidate, None
                self.uid = uuid.uuid4().hex
                try:
                    self.write('start')
                except Exception:
                    self.uid = None
                    raise
            self.last = frame, boxes, ts
        self.hits = hits
        return boxes if self.uid else []


class MainFrames:
    """Bounded local MPEG-TS ring. Only decode frames for confirmed events."""
    def __init__(self, source, path):
        import queue
        self.source, self.path = source, path
        self.lock = threading.Lock()
        self.ring = deque()
        self.jobs = queue.Queue(3)
        self.active = threading.Event()
        self.updated = 0
        for fn in (self.read, self.process):
            threading.Thread(target=fn,daemon=True).start()

    def read(self):
        while self.active.wait():
            try:
                args, source = self.source()
                source = source.replace(b'/Preview_01_sub\n',b'/Preview_01_main\n')
                args += ['-c:v','copy','-muxdelay','0','-flush_packets','1','-f','mpegts','pipe:1']
                with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                      stderr=subprocess.DEVNULL) as proc:
                    try:
                        proc.stdin.write(source)
                        proc.stdin.close()
                        total = 0
                        deadline = time.monotonic()+15
                        while self.active.is_set() and time.monotonic()<deadline:
                            if not select.select([proc.stdout],[],[],.25)[0]:
                                continue
                            chunk = os.read(proc.stdout.fileno(),65536)
                            if not chunk:
                                break
                            deadline = time.monotonic()+6
                            now = int(time.time()*1000)
                            with self.lock:
                                total += len(chunk)
                                self.ring.append((now,chunk))
                                while total>16*1024**2 or (self.ring and now-self.ring[0][0]>10000):
                                    total -= len(self.ring.popleft()[1])
                    finally:
                        proc.kill()
            except Exception as exc:
                print('Main stream retry:',type(exc).__name__,flush=True)
            finally:
                with self.lock:
                    self.ring.clear()
            if self.active.is_set():
                time.sleep(3)

    def submit(self, event):
        import queue
        with self.lock:
            chunks = tuple(self.ring)
        if chunks:
            try:
                self.jobs.put_nowait((event,chunks))
            except queue.Full:
                pass  # The boxed substream image is already in the gallery.

    @staticmethod
    def extract(event, chunks):
        # Match arrival times. The fps filter holds a substream sample for
        # roughly one sample period. Seek by stream PTS, not by byte rate.
        target = event['time']-200
        data = b''.join(buf for _,buf in chunks)
        probe = subprocess.run(['ffprobe','-v','quiet','-f','mpegts','-select_streams','v:0',
            '-show_entries','packet=pos,pts_time,flags','-of','json','pipe:0'],
            input=data,stdout=subprocess.PIPE,timeout=6,check=True)
        packets = json.loads(probe.stdout)['packets']
        offset = index = 0
        key = None
        nearest = None
        for p in packets:
            if 'pos' not in p or 'pts_time' not in p:
                continue
            pos = int(p['pos'])
            while index<len(chunks) and offset+len(chunks[index][1])<=pos:
                offset += len(chunks[index][1])
                index += 1
            if index>=len(chunks):
                break
            if 'K' in p['flags']:
                key = pos
            delta = abs(chunks[index][0]-target)
            if key is not None and (nearest is None or delta<nearest[0]):
                nearest = delta,key,p['pts_time']
        if nearest is None or nearest[0]>350:
            return
        _,key,pts = nearest
        result = subprocess.run(['ffmpeg','-loglevel','quiet','-copyts','-threads','2','-f','mpegts',
            '-i','pipe:0','-vf',f'select=gte(t\\,{pts}-0.001)','-frames:v','1','-f','image2pipe',
            '-vcodec','png','pipe:1'],input=data[key:],stdout=subprocess.PIPE,timeout=12,check=True)
        image = Image.open(io.BytesIO(result.stdout)).convert('RGB')
        w,h = image.size
        if w<=960:
            return
        pen = ImageDraw.Draw(image)
        for x,y,r,b in event['boxes']:
            pen.rectangle((x*w//320,y*h//120,r*w//320-1,b*h//120-1),outline='#ffde00',width=max(3,w//480))
        for quality in (90,80,68):
            buf = io.BytesIO()
            image.save(buf,'JPEG',quality=quality)
            if buf.tell()<=4*1024**2:
                return buf.getvalue()

    def process(self):
        while True:
            event, chunks = self.jobs.get()
            try:
                jpeg = self.extract(event,chunks)
                if jpeg:
                    col,stamp = ('first','start') if event['op']=='start' else ('last','end')
                    with closing(sqlite3.connect(self.path)) as db, db:
                        db.execute(f'UPDATE events SET {col}=? WHERE id=? AND {stamp}=?',
                                   (jpeg,event['id'],event['time']))
                    self.updated += 1
            except Exception as exc:
                print('Using motion fallback:',type(exc).__name__,flush=True)
            finally:
                del event,chunks
                self.jobs.task_done()


class Monitor:
    def __init__(self, path, gallery, source):
        self.path, self.gallery, self.source = path, gallery, source
        self.lock = threading.Lock()
        self.wake = threading.Event()
        self.state = 'off'
        self.busy = False
        self.boxes = []
        self.alerts = deque(maxlen=12)
        self.open_event = None
        self.samples = 0
        self.main = MainFrames(source,path) if source else None
        with closing(sqlite3.connect(path)) as db:
            db.execute('CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY, data TEXT)')
            row = db.execute('SELECT data FROM settings WHERE id=1').fetchone()
            self.settings = json.loads(row[0]) if row else dict(boxes=[None,None], enabled=False, revision=0)
            if self.settings['enabled']:
                self.state = 'connecting'

    def control(self, event):
        with self.lock:
            if event['op'] == 'clear':
                result = self.gallery(event)
                self.open_event = None
                self.alerts.clear()
                if self.state == 'full':
                    self.wake.set()
                return result
            if 'revision' in event:
                if event['revision'] != self.settings['revision']:
                    raise ValueError('Stale configuration')
                enabled, boxes = event['enabled'], event['boxes']
                areas = limits(boxes)
                if type(enabled) is not bool or (enabled and None in areas):
                    raise ValueError('Invalid configuration')
                saved = dict(enabled=enabled, boxes=boxes, revision=self.settings['revision']+1)
                with closing(sqlite3.connect(self.path)) as db, db:
                    db.execute('INSERT OR REPLACE INTO settings VALUES (1,?)', (json.dumps(saved),))
                self.settings = saved
                self.state = 'connecting' if enabled else 'off'
                self.boxes = []
                self.wake.set()
            return dict(self.settings, state=self.state, busy=self.busy, samples=self.samples,
                        updated=self.main.updated if self.main else 0, live=self.boxes, alerts=list(self.alerts))

    def save(self, event):
        with self.lock:
            # Clear and event writes share a lock. Discard a deleted event's tail.
            if event['op']=='end' and event['id'] != self.open_event:
                return
            self.gallery(event)
            self.open_event = event['id'] if event['op']=='start' else None
            if self.main:
                self.main.submit(event)
            self.alerts.append([event['id'], event['op'], event['time']])

    def watch(self, settings):
        detector = Detector(settings['boxes'], self.save)
        args, source = self.source()
        args += ['-vf','fps=5,scale=960:360:flags=fast_bilinear','-threads','1',
                 '-pix_fmt','rgb24','-f','rawvideo','pipe:1']
        with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL) as proc:
            try:
                proc.stdin.write(source)
                proc.stdin.close()
                frame = bytearray()
                deadline = time.monotonic()+15
                while not self.wake.is_set():
                    if time.monotonic() > deadline:
                        raise TimeoutError
                    if not select.select([proc.stdout], [], [], .2)[0]:
                        continue
                    chunk = os.read(proc.stdout.fileno(), 960*360*3-len(frame))
                    if not chunk:
                        raise EOFError
                    frame.extend(chunk)
                    if len(frame) == 960*360*3:
                        boxes = detector.sample(Image.frombytes('RGB',(960,360),bytes(frame)), int(time.time()*1000))
                        frame.clear()
                        deadline = time.monotonic()+5
                        with self.lock:
                            if settings is self.settings:
                                self.boxes = boxes
                                self.samples += 1
                                self.state = 'watching'
            finally:
                proc.kill()
                detector.finish()

    def run(self):
        while True:
            with self.lock:
                self.wake.clear()
                settings = self.settings
                self.busy = settings['enabled']
            if not settings['enabled']:
                self.wake.wait()
                continue
            state = 'retrying'
            try:
                if len(self.gallery({'op':'list'})['events']) >= 200:
                    state = 'full'
                else:
                    self.main.active.set()
                    self.watch(settings)
            except Exception as exc:
                print('Motion retry:', type(exc).__name__, flush=True)
            finally:
                with self.lock:
                    self.main.active.clear()
                    self.busy = False
                    self.boxes = []
                    if self.settings is settings:
                        self.state = state
            self.wake.wait(5)
