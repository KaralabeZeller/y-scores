"""Receive immutable Y-Scores segments and serve previews and completed MP4s."""
import json
import os
from pathlib import Path
import re
import shutil
import pairing
from library import Library
from urllib.parse import quote
PAIRED = Path("/paired")
from rolling import Rolling, Settings
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

INBOX = Path('/jail/incoming')
LIBRARY = Path('/library')
SESSION = r'[0-9]{8}T[0-9]{6}Z-[0-9a-f]{32}'
SEGMENT = re.compile(f'({SESSION})-([0-9]{{8}})')
updated = 0


def inventory(root):
    groups = {}
    for folder in root.iterdir():
        match = SEGMENT.fullmatch(folder.name)
        if match and not folder.is_symlink() and folder.is_dir():
            groups.setdefault(match[1], {})[int(match[2])] = folder
    return groups


def inspect_parts(session, parts):
    files, signature = [], []
    for index, folder in sorted(parts.items()):
        if index != len(files):
            raise ValueError(f'Waiting for segment {len(files)}')
        video, sig, _ = inspect_one(session, index, folder)
        files.append(video)
        signature.append(sig)
    return files, signature


def inspect_one(session, index, folder):
    if folder.is_symlink():
        raise ValueError('Invalid segment directory')
    video = folder / 'video.ts'
    sidecar = folder / 'metadata.json'
    if video.is_symlink() or sidecar.is_symlink():
        raise ValueError('Invalid file type')
    if not video.is_file() or not sidecar.is_file():
        raise ValueError(f'Receiving segment {index}')
    if sidecar.stat().st_size > 4_000_000:
        raise ValueError('Oversized metadata')
    meta = json.loads(sidecar.read_bytes())
    if not isinstance(meta, dict) or meta.get('session') != session or meta.get('sequence') != index:
        raise ValueError('Segment identity mismatch')
    info = video.stat()
    if info.st_size != meta.get('bytes') or not info.st_size:
        raise ValueError(f'Waiting for complete segment {index}')
    return video, [info.st_size, info.st_mtime_ns, sidecar.stat().st_mtime_ns], meta


def audio_failure(stderr):
    log = stderr.lower()
    return any(b'non-monotonic dts' in line and b'aost#' in line
               or b'[aac @' in line and (b'prediction is not allowed' in line
                                         or b'invalid data' in line)
               or b'aist#' in line and b'error submitting packet to decoder' in line
               for line in log.splitlines())


def video_packets(path):
    result = subprocess.check_output([
        'ffprobe','-v','quiet','-count_packets','-select_streams','v:0',
        '-show_entries','stream=nb_read_packets','-of','csv=p=0',str(path)], timeout=7200)
    if not result.splitlines() or not result.splitlines()[0].isdigit():
        raise ValueError('Cannot verify video packet count')
    return int(result.splitlines()[0])


def empty_audio(path):
    # Inspect the entire part. An empty first part says nothing about later audio.
    result = subprocess.run([
        'ffprobe','-v','error','-select_streams','a','-count_packets',
        '-show_entries','stream=nb_read_packets','-of','json',str(path)],
        check=True, capture_output=True, timeout=7200)
    if result.stderr:
        raise ValueError('Cannot safely verify empty audio')
    return all(s.get('nb_read_packets', 'N/A') in ('N/A', '0')
               for s in json.loads(result.stdout)['streams'])


def verify_video(files, temp):
    count = video_packets(temp)
    if not count or count != sum(video_packets(f) for f in files):
        raise ValueError('Export changed the video packet count')


def verify_repair(files, temp):
    verify_video(files, temp)
    streams = json.loads(subprocess.check_output([
        'ffprobe','-v','error','-show_entries','stream=codec_type,start_time,duration',
        '-of','json',str(temp)], timeout=45))['streams']
    ends = {s['codec_type']: float(s['start_time']) + float(s['duration']) for s in streams}
    if 'audio' not in ends or 'video' not in ends or abs(ends['audio']-ends['video']) > 2:
        raise ValueError('Repaired audio missing or ends too far from video')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(temp),
                    '-map','0:a:0','-f','null','-'], check=True, timeout=7200)


def stitch(files, output, row):
    # Only inventory-generated paths are accepted. Never use a path from uploaded JSON.
    temp = output.with_suffix('.partial.mp4')
    listing = output.with_suffix('.concat')
    try:
        if shutil.disk_usage(output.parent).free < sum(f.stat().st_size for f in files) + 64*1024**2:
            raise ValueError('Insufficient disk space')
        listing.write_text(''.join(f"file '{f.as_posix()}'\n" for f in files), encoding='utf8')
        command = ['ffmpeg','-nostdin','-v','error','-y','-protocol_whitelist','file',
                   '-f','concat','-safe','0','-i',str(listing),'-map','0:v:0','-map']
        target = ['-movflags','+faststart',str(temp)]
        repaired = False
        try:
            subprocess.run(command + ['0:a:0?','-xerror','-c','copy'] + target,
                           check=True, stderr=subprocess.PIPE, timeout=7200)
        except subprocess.CalledProcessError as exc:
            print(output.stem, exc.stderr[-2048:].decode(errors='replace'))
            unknown_rate = b'sample rate not set' in exc.stderr.lower()
            if unknown_rate and all(empty_audio(f) for f in files):
                row.update(state='Exporting video without audio')
                subprocess.run(command[:-1] + ['-an','-xerror','-c:v','copy'] + target,
                               check=True, timeout=7200)
                verify_video(files, temp)
                row.update(videoOnly=True)
            elif unknown_rate or audio_failure(exc.stderr):
                row.update(state='Repairing audio')
                print(output.stem, 'Retrying with AAC audio repair')
                subprocess.run(command + ['0:a:0','-c:v','copy','-c:a','aac','-b:a','160k',
                                          '-af','aresample=async=1'] + target,
                               check=True, timeout=7200)
                verify_repair(files, temp)
                repaired = True
            else:
                raise
        duration = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
                         '-of','csv=p=0',str(temp)], timeout=45))
        if not duration > 0:
            raise ValueError('Invalid recording duration')
        temp.replace(output)
        return round(duration, 2), repaired
    finally:
        temp.unlink(missing_ok=True)
        listing.unlink(missing_ok=True)


class Assembler:
    """Compatibility entry point for callers that explicitly rebuild one session.

    The dashboard worker uses Rolling, which never reopens a closed recording.
    """
    def __init__(self, library, quiet=90):
        self.library = library
        self.quiet = quiet
        self.pending = {}

    def process(self, session, parts, row):
        files, signature = inspect_parts(session, parts)
        row['bytes'] = sum(item[0] for item in signature)
        output = self.library / (session + '.mp4')
        stamp = output.with_suffix('.json')
        if output.is_file() and stamp.is_file():
            saved = json.loads(stamp.read_bytes())
            if saved['signature'] == signature and output.stat().st_size == saved['bytes']:
                row.update(state='Ready', duration=saved['duration'],
                           audioRepaired=saved.get('audioRepaired', False))
                return
        now = time.monotonic()
        if self.pending.get(session, (None,))[0] != signature:
            self.pending[session] = (signature, now)
        elapsed = now - self.pending[session][1]
        if elapsed < self.quiet:
            row.update(state='Settling', remaining=round(self.quiet-elapsed))
            return
        row.update(state='Stitching')
        self.pending[session] = (signature, now)
        duration, repaired = stitch(files, output, row)
        tmp = stamp.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(signature=signature, bytes=output.stat().st_size,
                                       duration=duration, audioRepaired=repaired)))
        tmp.replace(stamp)
        self.pending.pop(session, None)
        row.update(state='Ready', duration=duration, audioRepaired=repaired)


def scan():
    global updated
    while True:
        try:
            catalog.scan()
            updated = time.time()
        except OSError as exc:
            print('Receiver storage unavailable', exc, flush=True)
            updated = 0
        time.sleep(4)


class Dashboard(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path not in ('/api/settings','/api/invite','/api/revoke','/api/recording'):
            return self.send_error(404)
        if self.headers.get('Host','').split(':')[0] not in ('localhost','127.0.0.1'):
            return self.send_error(403)
        if (self.headers.get('X-Receiver') != 'dashboard' or
                self.headers.get_content_type() != 'application/json' or
                self.headers.get('Sec-Fetch-Site', 'same-origin') != 'same-origin'):
            return self.send_error(403)
        try:
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size <= 4096:
                return self.send_error(400)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict):
                return self.send_error(400)
            if self.path == '/api/invite':
                try:
                    body = json.dumps(registry.invite(data.get('external',''))).encode()
                except ValueError as exc:
                    return self.send_error(400,str(exc))
                self.send_response(200)
                self.send_header('Cache-Control','no-store')
                self.send_header('Content-Type','application/json')
                self.send_header('Content-Length',str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path == '/api/recording':
                try:
                    catalog.action(data, lambda: {t['session'] for t in registry.summary()['transfers']})
                except (ValueError,OSError) as exc:
                    message = str(exc) if isinstance(exc,ValueError) else 'File operation failed. Check permissions and disk space.'
                    body = json.dumps(dict(error=message)).encode()
                    self.send_response(409)
                    self.send_header('Content-Type','application/json')
                    self.send_header('Content-Length',str(len(body)))
                    self.end_headers()
                    return self.wfile.write(body)
            elif self.path == '/api/revoke':
                registry.revoke(data.get('device'))
            else:
                settings.save(data)
        except (ValueError, OSError):
            return self.send_error(400, 'Check the timeout and writable relative folders')
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        if self.headers.get('Host','').split(':')[0] not in ('localhost','127.0.0.1'):
            return self.send_error(403)
        if self.path == '/':
            body = Path('dashboard.html').read_bytes()
            mime = 'text/html; charset=utf-8'
        elif self.path == '/api/status':
            if not worker.is_alive() or sshd.poll() is not None:
                return self.send_error(503)
            body = json.dumps(dict(sessions=sorted(catalog.rows.values(),key=lambda x:x['session'],reverse=True),
                                   connection=registry.summary(), free=shutil.disk_usage(LIBRARY).free, updated=updated, settings=settings.value,
                                   roots=dict(live=os.getenv('LIVE_ROOT','/growing'),
                                              final=os.getenv('FINAL_ROOT','/library')))).encode()
            mime = 'application/json'
        elif re.fullmatch('/files/'+SESSION+r'(?:-\d{8})?\.(?:recovered\.mp4|mp4|ts)', self.path):
            filename = self.path.split('/')[-1]
            parent = catalog.rows.get(filename.split('.')[0], {})
            partial = filename.endswith('.recovered.mp4')
            row = parent.get('recovery',{}) if partial else parent
            if row.get('file') != filename:
                return self.send_error(404)
            path = Path(row['location'])
            try:
                src = path.open('rb')
            except OSError:
                return self.send_error(404)
            with src:
                # A growing download is a snapshot of committed whole parts.
                left = row['bytes'] if path.suffix == '.ts' else os.fstat(src.fileno()).st_size
                self.send_response(200)
                self.send_header('Content-Type','video/mp2t' if path.suffix == '.ts' else 'video/mp4')
                self.send_header('Content-Length',str(left))
                header = 'attachment; filename="'+path.name+'"'
                if parent.get('title'):
                    title = re.sub(r'[<>:"/\\|?*]', '_', parent['title'])
                    header += "; filename*=UTF-8''"+quote(title+(' - partial' if partial else '')+path.suffix)
                self.send_header('Content-Disposition',header)
                self.send_header('Cache-Control','no-store')
                self.end_headers()
                while left:
                    chunk = src.read(min(left, 1024*1024))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
            return
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    sshd = subprocess.Popen(['/usr/sbin/sshd','-D','-e','-f','/app/sshd_config'])
    os.setgroups([])
    os.setgid(10002)
    os.setuid(10002)
    registry = pairing.serve(Path('/keys/companion'), PAIRED)
    proxy = subprocess.Popen(['haproxy','-db','-f','/app/haproxy.cfg'])
    settings = Settings(LIBRARY, Path("/growing"))
    assembler = Rolling(settings, INBOX, inspect_one, stitch)
    assembler.paired = PAIRED
    catalog = Library(assembler,lambda: inventory(INBOX) | inventory(PAIRED))
    worker = threading.Thread(target=scan, daemon=True)
    worker.start()
    server = ThreadingHTTPServer(('0.0.0.0',8080), Dashboard)
    server.timeout = 2
    while sshd.poll() is None and proxy.poll() is None and worker.is_alive():
        server.handle_request()
    raise SystemExit('Receiver service stopped')
