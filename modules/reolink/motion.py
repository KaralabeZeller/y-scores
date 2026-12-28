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


def changes(previous, current, areas, threshold=16, pixels=42):
    mask = np.abs(current.astype(np.int16) - previous) >= threshold
    if mask.mean() > .30:
        return [], set()
    cells = mask.reshape(15, 8, 40, 8).sum(axis=(1, 3))
    blocks = np.stack([cells[y:y+14, x:x+39] for y in range(2) for x in range(2)])
    pending = set(zip(*np.nonzero(((blocks >= min(7,pixels//5)).sum(axis=0) >= 2) & (blocks.sum(axis=0) >= pixels))))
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


def display_box(box):
    """Add 12.5% per edge only when presenting a detection."""
    x, y, r, b = box
    dx, dy = (r-x)/8, (b-y)/8
    return max(0,x-dx), max(0,y-dy), min(320,r+dx), min(120,b+dy)


def draw_boxes(image, boxes):
    w, h = image.size
    pen = ImageDraw.Draw(image)
    for x,y,r,b in map(display_box, boxes):
        pen.rectangle((round(x*w/320),round(y*h/120),round(r*w/320)-1,round(b*h/120)-1),
                      outline='#ffde00',width=max(3,w//480))


class Detector:
    def __init__(self, boxes, save):
        self.areas = limits(boxes)
        self.save = save
        self.previous = self.last = self.uid = None
        self.candidate = None
        self.count = 0
        self.quiet = 0
        self.track = self.background = None
        self.history = deque(maxlen=6)

    def write(self, op):
        frame, boxes, ts = self.last
        image = frame.copy()
        draw_boxes(image, boxes)
        buf = io.BytesIO()
        image.save(buf, 'JPEG', quality=76)
        self.save(dict(op=op, id=self.uid, time=ts, boxes=boxes,
                       reference=np.asarray(frame.resize((320,120)).convert('L')),
                       jpeg=base64.b64encode(buf.getvalue()).decode()))

    def finish(self):
        if self.uid:
            self.write('end')
            self.uid = None

    def sample(self, frame, ts):
        current = np.asarray(frame.resize((320, 120)).convert('L'))
        previous, self.previous = self.previous, current
        if previous is None:
            return []
        self.history.append(previous)
        boxes, hits = changes(previous, current, self.areas)
        if self.uid:
            # Once confirmed, follow smaller, slower motion against the
            # pre-crossing scene, only near the last visible subject.
            a,b,c,d = self.track
            region = np.s_[max(0,b-14):d+14,max(0,a-18):c+18]
            local = current.copy()
            local[region] = self.background[region]
            tracked,_ = changes(local,current,[self.areas[0]/3,self.areas[1]],10,16)
            moving = abs(current.astype(np.int16)-previous)>=9
            supported = moving & (abs(current.astype(np.int16)-local)>=10)
            tracked = [(x,y,r,t) for x,y,r,t in tracked
                       if supported[y:t,x:r].sum() >= max(6,(r-x)*(t-y)*.04)]
            if tracked and moving.mean()<.3:
                box = min(tracked,key=lambda q:(q[0]+q[2]-a-c)**2+(q[1]+q[3]-b-d)**2)
                self.track = box
                self.last = frame,[box],ts
                self.quiet = 0
                return [box]
        if boxes:
            if self.uid or self.candidate:
                a,b,c,d = self.track
                nearby = [box for box in boxes if box[0]<=c+32 and box[2]>=a-32
                          and box[1]<=d+24 and box[3]>=b-24]
                if nearby or self.uid:
                    boxes = sorted(nearby, key=lambda q: (q[0]+q[2]-a-c)**2+(q[1]+q[3]-b-d)**2)
                else:
                    self.candidate = None
            if not self.uid and not self.candidate:
                self.background = self.history[0]
                boxes.sort(key=lambda q: -(q[2]-q[0])*(q[3]-q[1]))
            # A disappearance also changes pixels. Keep only changes with
            # foreground still visible relative to the pre-event scene.
            visible = []
            for x,y,r,b in boxes:
                patch = current[y:b,x:r].astype(np.int16)
                changed = abs(patch-previous[y:b,x:r]) >= 16
                foreground = abs(patch-self.background[y:b,x:r]) >= 16
                if (foreground & changed).sum() >= max(8, .15*changed.sum()):
                    yy,xx = np.nonzero(foreground)
                    visible.append(tuple(map(int,(x+xx.min(),y+yy.min(),x+xx.max()+1,y+yy.max()+1))))
                    break
            boxes = visible
            if boxes:
                self.track = boxes[0]
            else:
                hits = set()
        if not hits:
            self.candidate = None
            self.quiet += 1
            if self.quiet >= 5:
                self.finish()
        else:
            self.quiet = 0
            if not self.uid:
                if self.candidate is None:
                    self.candidate = frame, boxes, ts
                    self.count = 1
                else:
                    self.count += 1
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
    def match(event, frames):
        # Compare local appearance so static surroundings cannot dominate.
        scores = []
        for x,y,r,b in event['boxes']:
            region = np.s_[y:b,x:r]
            ref = event['reference'][region].astype(np.int16)
            scores.append(abs(frames[:,y:b,x:r]-ref).mean(axis=(1,2)))
        if not scores or not len(frames):
            return None
        error = np.max(scores,axis=0)
        best = int(error.argmin())
        return best if error[best] <= 12 else None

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
        start = float(pts)-.65
        keys = [int(p['pos']) for p in packets if 'K' in p['flags'] and 'pos' in p
                and 'pts_time' in p and start-3 <= float(p['pts_time']) <= start]
        if keys:
            key = keys[-1]
        cmd = ['ffmpeg','-loglevel','quiet','-copyts','-threads','2','-f','mpegts','-i','pipe:0','-vf']
        window = f"select='between(t,{start},{float(pts)+.65})'"
        raw = subprocess.run(cmd+[window+',scale=320:120:flags=area,format=gray',
            '-vsync','0','-frames:v','48','-f','rawvideo','pipe:1'],
            input=data[key:],stdout=subprocess.PIPE,timeout=15,check=True).stdout
        best = MainFrames.match(event,np.frombuffer(raw,np.uint8).reshape(-1,120,320))
        if best is None:
            return  # Leave the exact boxed detection frame in the gallery.
        result = subprocess.run(cmd+[window+f",select='eq(n,{best})'",'-frames:v','1','-f','image2pipe',
            '-vcodec','png','pipe:1'],input=data[key:],stdout=subprocess.PIPE,timeout=12,check=True)
        image = Image.open(io.BytesIO(result.stdout)).convert('RGB')
        w,h = image.size
        if w<=960:
            return
        draw_boxes(image, event['boxes'])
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
            row = db.execute('SELECT data FROM settings WHERE id=2').fetchone()
            self.sound = json.loads(row[0]) if row else dict(sound=False, soundRevision=0)
            if self.settings['enabled']:
                self.state = 'connecting'

    def control(self, event):
        with self.lock:
            if event['op'] in ('clear', 'delete'):
                result = self.gallery(event)
                if event['op'] == 'clear':
                    self.open_event = None
                    self.alerts.clear()
                else:
                    if self.open_event == event['id']:
                        self.open_event = None
                    self.alerts = deque((a for a in self.alerts if a[0] != event['id']), maxlen=12)
                if self.state == 'full':
                    self.wake.set()
                return result
            if 'sound' in event:
                if (type(event['sound']) is not bool or 'revision' in event or
                        event.get('soundRevision') != self.sound['soundRevision']):
                    raise ValueError('Invalid or stale sound setting')
                saved = dict(sound=event['sound'], soundRevision=self.sound['soundRevision']+1)
                with closing(sqlite3.connect(self.path)) as db, db:
                    db.execute('INSERT OR REPLACE INTO settings VALUES (2,?)', (json.dumps(saved),))
                self.sound = saved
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
            return dict(self.settings, **self.sound, state=self.state, busy=self.busy, samples=self.samples,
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
                                self.boxes = list(map(display_box, boxes))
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
