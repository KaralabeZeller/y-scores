"""Optional single-camera adapter. Only authenticated administrators can pair a local camera."""
import hashlib
import ipaddress
import re
import tempfile
import os
import socketserver
import http.client
import json
import math
from pathlib import Path
import ssl
import threading
import time
from urllib.parse import urlencode

CONFIG = Path(os.getenv('CREDENTIALS_DIRECTORY', '/nonexistent')) / 'camera.json'
PROFILE = Path('/var/lib/y-scores-reolink/login.json')
FIELDS = {
    'Isp': {},
    'IrLights': {},
    'Image': {'bright': (0, 255), 'contrast': (0, 255), 'saturation': (0, 255),
              'hue': (0, 255), 'sharpen': (0, 255)},
    'WhiteLed': {'state': (0, 1), 'bright': (1, 100)},
    'Stitch': {'distance': (2, 20), 'stitchXMove': (-100, 100), 'stitchYMove': (-100, 100)},
}


class Unsupported(Exception):
    pass


class Camera:
    def __init__(self, config):
        self.config = config
        self.token = ''
        self.until = 0

    def request(self, cmd, param=None):
        query = {'cmd': cmd}
        if self.token:
            query['token'] = self.token
        if cmd == 'Snap':
            query.update(channel=0, rs=time.time_ns())
        host = self.config['host']
        pin = self.config.get('fingerprint', '')
        if pin:
            # Self-signed camera certificates are verified by pin before login.
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            conn = http.client.HTTPSConnection(host, timeout=18 if cmd == 'Format' else 4, context=context)
        else:
            if self.config.get('allow_http') is not True:
                raise ValueError('HTTPS fingerprint required')
            conn = http.client.HTTPConnection(host, timeout=4)
        try:
            conn.connect()
            if pin and hashlib.sha256(conn.sock.getpeercert(True)).hexdigest() != pin:
                raise ValueError('Camera certificate changed')
            path = '/cgi-bin/api.cgi?' + urlencode(query)
            if cmd == 'Snap':
                conn.request('GET', path)
            else:
                data = [{'cmd': cmd, 'action': int(cmd.startswith('Get')), 'param': param or {}}]
                conn.request('POST', path, json.dumps(data), {'Content-Type': 'application/json'})
            response = conn.getresponse()
            raw = response.read(12 * 1024 * 1024)
            if response.status != 200:
                raise ValueError('Camera connection failed')
            if cmd == 'Snap' and raw.startswith(b'\xff\xd8') and raw.endswith(b'\xff\xd9'):
                return raw
            result = json.loads(raw)[0]
            if result.get('code') != 0:
                if result.get('error', {}).get('rspCode') in (-6, -7) or cmd == 'Login':
                    self.token = ''
                    raise ValueError('Check camera login')
                raise Unsupported(cmd)
            if cmd == 'Snap' or result.get('value', {}).get('rspCode', 200) != 200:
                raise Unsupported(cmd)
            return result
        finally:
            conn.close()

    def login(self):
        if not self.token or time.monotonic() >= self.until:
            self.token = ''
            auth = self.request('Login', {'User': {'userName': self.config['user'],
                                                   'password': self.config['password']}})
            token = auth['value']['Token']
            if not token['name']:
                raise ValueError('No camera token')
            self.token = token['name']
            self.until = time.monotonic() + max(1, token['leaseTime'] - 30)

    def call(self, cmd, param=None):
        self.login()
        return self.request(cmd, param)

    def update_section(self, name, changes):
        # Validate against the other setting without writing it.
        if name == 'IrLights' and changes == {'state': 'Auto'}:
            if self.section('Isp')['dayNight'][0] not in ('Auto', 'Black&White'):
                raise ValueError('Select Auto or Black & White first')
        if name == 'Isp' and changes.get('dayNight') == 'Color':
            if self.section('IrLights')['state'][0] != 'Off':
                raise ValueError('Turn infrared off before forcing a mode')
        return self.section(name, changes)

    def section(self, name, changes=None):
        key = 'stitch' if name == 'Stitch' else name
        response = self.call('Get' + name, {} if name == 'Stitch' else {'channel': 0})
        current = response['value'][key]
        limits = response.get('range', {}).get(key, {})
        fields = {}
        if name == 'Isp':
            modes = [m for m in ('Auto', 'Color', 'Black&White') if m in limits.get('dayNight', [])]
            if current.get('dayNight') not in modes:
                raise Unsupported('dayNight')
            if changes is None:
                return {'dayNight': [current['dayNight'], modes]}
            if not isinstance(changes, dict) or set(changes) != {'dayNight'} or changes['dayNight'] not in modes:
                raise ValueError('Invalid day/night mode')
            self.call('SetIsp', {'Isp': {'channel': 0, 'dayNight': changes['dayNight']}})
            return self.section(name)
        if name == 'IrLights' and current.get('state') in ('Auto', 'Off'):
            fields['state'] = [current['state'], 'Auto', 'Off']
        for field, (low, high) in FIELDS[name].items():
            if type(current.get(field)) not in (float, int):
                continue
            bounds = limits.get(field, {})
            if isinstance(bounds, dict) and 'min' in bounds and 'max' in bounds:
                a, b = sorted([bounds['min'], bounds['max']])
                low, high = max(low, a), min(high, b)
            fields[field] = [current[field], low, high]
        schedule = current.get('LightingSchedule')
        mode = self.config.get('schedule_mode', 3)
        if name == 'WhiteLed' and 'mode' in current:
            fields.pop('state', None)
            modes = ['Off', 'Smart']
            if 'state' in current:
                modes.append('On')
            if schedule and mode in (2, 3):
                modes.append('Timer')
            selected = {0: 'On' if current.get('state') else 'Off', 1: 'Smart', mode: 'Timer'}.get(current['mode'])
            fields['mode'] = [selected if selected in modes else 'Other', modes]
        if 'mode' in fields and 'Timer' in fields['mode'][1]:
            for part in ('Start', 'End'):
                fields[part] = [f"{schedule[part+'Hour']:02}:{schedule[part+'Min']:02}"]
        if changes is None:
            return fields
        if not isinstance(changes, dict) or not changes or changes.keys() - fields.keys():
            raise ValueError('Unsupported control')
        if name == 'WhiteLed' and 'mode' in fields:
            selected = changes.get('mode', fields['mode'][0])
            if 'mode' in changes:
                if selected not in fields['mode'][1]:
                    raise ValueError('Invalid spotlight mode')
                current['mode'] = {'Off': 0, 'On': 0, 'Smart': 1, 'Timer': mode}[selected]
                if selected in ('On', 'Off'):
                    current['state'] = int(selected == 'On')
            if selected != 'Timer' and {'Start', 'End'} & changes.keys():
                raise ValueError('Schedule requires timer mode')
            if selected == 'Timer' and changes.get('Start', fields['Start'][0]) == changes.get('End', fields['End'][0]):
                raise ValueError('Empty schedule')
        for field, value in changes.items():
            if field == 'mode':
                continue
            if name == 'IrLights':
                if value not in ('Auto', 'Off'):
                    raise ValueError('Invalid IR mode')
                current[field] = value
            elif field in ('Start', 'End'):
                if not re.fullmatch(r'[0-9]{2}:[0-9]{2}', value):
                    raise ValueError('Invalid schedule')
                hour, minute = map(int, value.split(':'))
                if not 0 <= hour < 24 or not 0 <= minute < 60:
                    raise ValueError('Invalid schedule')
                schedule[field+'Hour'] = hour
                schedule[field+'Min'] = minute
                current['mode'] = mode
            else:
                _, low, high = fields[field]
                if (type(value) not in (int, float) or not math.isfinite(value) or
                        not low <= value <= high or (field != 'distance' and type(value) != int)):
                    raise ValueError('Invalid camera setting')
                current[field] = value
        if name == 'WhiteLed' and 'mode' in fields:
            if current['mode'] != mode:
                current.pop('LightingSchedule', None)
            if current['mode'] != 0:
                current.pop('state', None)
        self.call('Set' + name, {key: current})
        return self.section(name)


    def recording(self, change=None):
        rec = self.call('GetRecV20', {'channel': 0})['value']['Rec']
        schedule = rec['schedule']
        table = schedule['table']
        timing = table['TIMING']
        if (schedule.get('channel') != 0 or rec.get('enable') not in (0, 1) or
                not isinstance(timing, str) or not re.fullmatch('[01]{168}', timing)):
            raise Unsupported('Recording schedule')
        if change is not None:
            if type(change) is not bool:
                raise ValueError('Invalid recording mode')
            rec['enable'] = int(change)
            if 'enable' in schedule:
                schedule['enable'] = int(change)
            if change:
                table['TIMING'] = '1' * 168
            self.call('SetRecV20', {'Rec': rec})
            return self.recording()
        enabled = bool(rec['enable'] and schedule.get('enable', 1))
        return {'mode': ('always' if '0' not in timing else 'custom') if enabled else 'off'}

    def storage(self, confirm=None):
        cards = self.call('GetHddInfo')['value']['HddInfo']
        # Only an explicitly configured standalone camera with a single known volume.
        if len(cards) != 1:
            raise Unsupported('storage')
        card = cards[0]
        index = card.get('id')
        # The Duo web client maps HddInfo.number to Format.id for this firmware.
        # Enable that behavior only for an explicitly paired SD slot.
        if self.config.get('sd_use_number') is True:
            number = card.get('number')
            if (card.get('storageType') != 2 or type(number) is not int or
                    ('id' in card and (type(index) is not int or index != number))):
                index = None
            else:
                index = number
        slot = self.config.get('sd_id')
        allowed = type(index) is int and index >= 0 and type(slot) is int and index == slot
        if confirm is not None:
            if not allowed or confirm != 'FORMAT' or card.get('mount') != 1:
                raise ValueError('SD format blocked')
            self.call('Format', {'HddInfo': {'id': [index]}})
            return {'requested': True}
        total, free = card['capacity'], card.get('size')
        mounted = card.get('mount') == 1
        if not mounted or type(free) is not int or not 0 <= free <= total:
            free = None
        return dict(capacity=total, free=free, used=total-free if free is not None else None,
                    mounted=mounted, id=index, formatAllowed=allowed and mounted)


_lock = threading.Lock()
_camera = None
_monitor = None


def save_login(payload, config):
    host = ipaddress.IPv4Address(payload['host'])
    if not any(host in ipaddress.ip_network(net) for net in
               ('192.168.0.0/16', '172.16.0.0/12', '10.0.0.0/8')):
        raise ValueError('Expected private LAN IP')
    pin = payload['fingerprint'].lower().replace(':', '').strip()
    if not re.fullmatch('[a-f0-9]{64}', pin):
        raise ValueError('Invalid certificate fingerprint')
    profile = dict(host=str(host), fingerprint=pin, user=payload['user'], password=payload['password'])
    if not all(isinstance(v, str) and v.strip() for v in profile.values()):
        raise ValueError('Missing camera credentials')
    # Never carry SD format permissions to a different camera.
    candidate = Camera(effective_config(config, profile))
    candidate.login()
    with tempfile.NamedTemporaryFile(mode='w', dir=PROFILE.parent, delete=False) as temp:
        try:
            json.dump(profile, temp)
            temp.flush()
            os.fsync(temp.fileno())
            temp.close()
            os.replace(temp.name, PROFILE)
        finally:
            Path(temp.name).unlink(missing_ok=True)
    return candidate


def effective_config(config, profile):
    if config.get('fingerprint') != profile.get('fingerprint'):
        return profile
    return config | profile


def gallery_preview(data):
    import io
    from PIL import Image
    with Image.open(io.BytesIO(data)) as image:
        image.draft('RGB', (768, 288))
        image.thumbnail((768, 432))
        buf = io.BytesIO()
        image.save(buf, 'JPEG', quality=80)
        return buf.getvalue()


def motion_gallery(event):
    import base64
    import sqlite3
    from contextlib import closing
    path = PROFILE.with_name('motion.sqlite3')
    op = event.get('op')
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, start INTEGER, first BLOB, end INTEGER, last BLOB)')
        if op == 'list':
            db.execute('CREATE INDEX IF NOT EXISTS event_summary ON events(start DESC,id,end)')
            return {'events': list(db.execute('SELECT id,start,end FROM events ORDER BY start DESC'))}
        if op == 'clear' and event.get('confirm') == 'CLEAR EVENTS':
            db.execute('DELETE FROM events')
            return {'ok': True}
        uid = event.get('id', '')
        if not re.fullmatch('[0-9a-f]{32}', uid):
            raise ValueError('Invalid event')
        if op == 'delete' and event.get('confirm') == 'DELETE EVENT':
            db.execute('DELETE FROM events WHERE id=?', (uid,))
            return {'ok': True}
        if op == 'original':
            column = { 'start':'first', 'end':'last' }.get(event.get('side'))
            if not column:
                raise ValueError('Invalid snapshot')
            row = db.execute(f'SELECT {column} FROM events WHERE id=?', (uid,)).fetchone()
            if not row or not row[0]:
                raise ValueError('Unknown snapshot')
            return {'jpeg':base64.b64encode(row[0]).decode()}
        if op in ('view', 'preview'):
            row = db.execute('SELECT start,first,end,last FROM events WHERE id=?', (uid,)).fetchone()
            if not row:
                raise ValueError('Unknown event')
            encode = gallery_preview if op == 'preview' else bytes
            return {'frames': [[ts, base64.b64encode(encode(image)).decode()] for ts,image in
                               (row[:2], row[2:]) if image]}
        if op not in ('start', 'end'):
            raise ValueError('Invalid operation')
        ts = event['time']
        image = base64.b64decode(event['jpeg'], validate=True)
        if (type(ts) != int or not 0 < ts < 10**14 or len(image) > 290000 or
                not image.startswith(b'\xff\xd8\xff') or not image.endswith(b'\xff\xd9')):
            raise ValueError('Invalid snapshot')
        if op == 'start':
            if db.execute('SELECT count(*) FROM events').fetchone()[0] >= 200:
                raise ValueError('Gallery full')
            db.execute('INSERT OR IGNORE INTO events(id,start,first) VALUES(?,?,?)', (uid,ts,image))
        else:
            if not db.execute('UPDATE events SET end=?,last=? WHERE id=? AND start<=? AND (end IS NULL OR end=?)',
                              (ts,image,uid,ts,ts)).rowcount:
                raise ValueError('Event unavailable')
        return {'ok': True}


def preview_guides(payload):
    import sqlite3
    from contextlib import closing
    axes = ('horizontal', 'vertical')
    with closing(sqlite3.connect(PROFILE.with_name('preview.sqlite3'))) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS guides (axis TEXT PRIMARY KEY, enabled INTEGER)')
        if 'axis' in payload or 'enabled' in payload:
            if payload.get('axis') not in axes or type(payload.get('enabled')) is not bool:
                raise ValueError('Invalid guide')
            db.execute('INSERT OR REPLACE INTO guides VALUES (?,?)', (payload['axis'], payload['enabled']))
        saved = dict(db.execute('SELECT axis, enabled FROM guides'))
        return {axis: bool(saved.get(axis)) for axis in axes}


def stitching_presets(payload, camera):
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect(PROFILE.with_name('preview.sqlite3'))) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS presets (name TEXT PRIMARY KEY, settings TEXT NOT NULL)')
        if payload.get('op') == 'save':
            name = payload['name'].strip()
            height, tilt = payload['height'], payload['tilt']
            if (not 1 <= len(name) <= 64 or not name.isprintable() or
                    any(type(n) not in (float, int) or not math.isfinite(n) for n in (height, tilt))
                    or height <= 0 or not 0 <= tilt <= 90):
                raise ValueError('Invalid setup')
            fields = camera.section('Stitch')
            values = {k: fields[k][0] for k in FIELDS['Stitch']}
            if values != payload['values']:
                raise ValueError('Camera settings changed')
            record = json.dumps(dict(height=height, tilt=tilt, values=values))
            if payload.get('overwrite') is True:
                db.execute('INSERT OR REPLACE INTO presets VALUES (?,?)', (name, record))
            elif not db.execute('INSERT OR IGNORE INTO presets VALUES (?,?)', (name, record)).rowcount:
                raise ValueError('Preset already exists')
        return {'presets': [dict(name=name, **json.loads(data)) for name, data in
                            db.execute('SELECT name,settings FROM presets ORDER BY name COLLATE NOCASE')]}


def clock_snapshot(camera):
    """Compare local wall clocks, including any camera time-zone mismatch."""
    from datetime import datetime
    stamp = '%Y-%m-%d %H:%M:%S'
    try:
        camera.login()
        before = time.time()
        fields = camera.call('GetTime', {})['value']['Time']
        now = (before + time.time()) / 2
        other = datetime(*(int(fields[k]) for k in ('year','mon','day','hour','min','sec')))
    except (OSError, http.client.HTTPException, Unsupported, KeyError, TypeError, ValueError, OverflowError):
        return dict(pi=datetime.now().strftime(stamp), camera=None, difference=None)
    local = datetime.fromtimestamp(now).replace(microsecond=0)
    return dict(pi=local.strftime(stamp), camera=other.strftime(stamp),
                difference=int((other-local).total_seconds()))


def clock_history():
    events = []
    try:
        with Path('/run/y-scores-reolink-clock/events.jsonl').open() as history:
            for line in history:
                try:
                    source, stamp = json.loads(line)
                    if source in ('Pi', 'Reolink') and isinstance(stamp, str):
                        events.append([source,stamp])
                except (TypeError, ValueError):
                    continue
    except FileNotFoundError:
        pass
    except OSError:
        return None
    return events


def sync_clock(camera):
    from datetime import datetime
    settings = camera.call('GetTime', {})['value']
    fields = dict(settings['Time'])
    fields.pop('isDst', None)
    now = datetime.now()
    fields.update(year=now.year, mon=now.month, day=now.day,
                  hour=now.hour, min=now.minute, sec=now.second)
    camera.call('SetTime', {'Time': fields, 'Dst': settings['Dst']})
    result = clock_snapshot(camera)
    result['applied'] = now.strftime('%Y-%m-%d %H:%M:%S')
    return result


def execute(payload):
    global _camera
    if isinstance(payload, dict) and payload.get('action') == 'events':
        event = payload.get('event')
        if isinstance(event, dict) and event.get('op') in ('monitor', 'clear', 'delete') and _monitor:
            return _monitor.control(event)
    with _lock:
        try:
            policy = json.loads(CONFIG.read_text()) if CONFIG.is_file() else {}
            config = effective_config(policy, json.loads(PROFILE.read_text())) if PROFILE.is_file() else policy
            action = payload['action']
            ready = all(config.get(k) for k in ('host', 'user', 'password', 'fingerprint'))
            if action == 'profile':
                return dict(ready=ready, **{k: config.get(k, '') for k in ('host', 'user', 'fingerprint')})
            if action == 'login':
                _camera = save_login(payload, policy)
                if _monitor:
                    _monitor.wake.set()
                return {'ok': True}
            if not ready:
                raise ValueError('Sign in to camera first')
            if action == 'guides':
                return preview_guides(payload)
            if action == 'events' and isinstance(payload.get('event'), dict):
                if payload['event'].get('op') not in ('list', 'view', 'preview', 'original'):
                    raise ValueError('Only the Pi detector can write events')
                return motion_gallery(payload['event'])
            if not _camera or _camera.config != config:
                _camera = Camera(config)
            if action == 'presets':
                return stitching_presets(payload, _camera)
            if action == 'recording':
                return _camera.recording(payload.get('enabled'))
            if action == 'snap':
                return _camera.call('Snap')
            if action == 'clock':
                result = clock_snapshot(_camera)
                if payload.get('history'):
                    result['history'] = clock_history()
                return result
            if action == 'syncClock':
                return sync_clock(_camera)
            if action == 'read':
                result = {}
                for name in [*FIELDS, 'Storage']:
                    try:
                        result[name] = _camera.storage() if name == 'Storage' else _camera.section(name)
                    except (Unsupported, KeyError):
                        continue
                return result
            if action == 'format' and payload.get('confirm') == 'FORMAT':
                return _camera.storage('FORMAT')
            if action in FIELDS and isinstance(payload.get('changes'), dict):
                return _camera.update_section(action, payload['changes'])
        except (OSError, http.client.HTTPException, TypeError, KeyError, IndexError,
                ValueError, AttributeError, Unsupported, OverflowError):
            raise ValueError('Camera unavailable or command rejected') from None
        raise ValueError('Invalid camera action')


_live = threading.Lock()


def substream():
    from urllib.parse import quote
    with _lock:
        policy = json.loads(CONFIG.read_text()) if CONFIG.is_file() else {}
        config = effective_config(policy, json.loads(PROFILE.read_text())) if PROFILE.is_file() else policy
        user, password = (quote(config[k], safe='') for k in ('user', 'password'))
        host = ipaddress.IPv4Address(config['host'])
        url = f"rtsp://{user}:{password}@{host}:554/Preview_01_sub"
    args = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-protocol_whitelist', 'pipe,rtsp,tcp,udp,rtp',
            '-f', 'concat', '-safe', '0', '-i', 'pipe:0',
            '-map', '0:v:0', '-an']
    return args, f'file {url}\noption rtsp_transport tcp\noption timeout 6000000\n'.encode()


def stream_video(output):
    import subprocess
    args, source = substream()
    # Limit only the Wi-Fi preview. Keep the detector's shared source intact.
    args += ['-vf', 'fps=10,scale=960:360:flags=fast_bilinear,setsar=1',
            '-c:v', 'libx264', '-threads', '2', '-preset', 'veryfast', '-tune', 'zerolatency',
            '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level:v', '5.1',
            '-g', '10', '-b:v', '400k', '-maxrate', '480k', '-bufsize', '240k',
            '-movflags', 'empty_moov+default_base_moof',
            '-frag_duration', '150000', '-flush_packets', '1', '-f', 'mp4', 'pipe:1']
    with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as proc:
        try:
            proc.stdin.write(source)
            proc.stdin.close()
            while chunk := proc.stdout.read1(65536):
                output.write(chunk)
        finally:
            proc.kill()


class Control(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(5)
        try:
            line = self.rfile.readline(410001)
            if not line.endswith(b'\n') or len(line) > 410000:
                return
            if line == b'LIVE\n':
                if not _live.acquire(False):
                    return
                try:
                    stream_video(self.wfile)
                except (KeyError, OSError, ValueError):
                    pass
                finally:
                    _live.release()
                return
            result = execute(json.loads(line))
            data = result if isinstance(result, bytes) else json.dumps(result).encode()
        except (ValueError, OSError):
            data = b''
        try:
            self.wfile.write(len(data).to_bytes(4, 'big') + data)
        except OSError:
            pass  # Browser left during a camera request.


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from motion import Monitor
    _monitor = Monitor(PROFILE.with_name('motion.sqlite3'), motion_gallery, substream)
    threading.Thread(target=_monitor.run, daemon=True).start()
    endpoint = Path('/run/y-scores-reolink/control.sock')
    endpoint.unlink(missing_ok=True)
    with socketserver.ThreadingUnixStreamServer(str(endpoint), Control) as server:
        endpoint.chmod(0o660)
        server.serve_forever()
