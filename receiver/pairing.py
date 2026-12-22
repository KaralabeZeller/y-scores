"""Local pairing registry and upload-only TLS endpoint. No remote dashboard routes."""
import base64
from contextlib import contextmanager, nullcontext
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import ssl
import subprocess
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from rolling import write_json


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


class Registry:
    def __init__(self, directory, inbox):
        self.path = directory / 'devices.json'
        self.inbox = inbox
        self.lock = threading.Lock()
        self.transfers = {}
        self.pending = None
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {'devices': {}, 'external': ''}
        self.local = os.getenv('LAN_ADDRESS', '')
        self.port = int(os.getenv('UPLOAD_PORT', '22822'))
        cert = ssl.PEM_cert_to_DER_cert((directory / 'cert.pem').read_text())
        self.pin = hashlib.sha256(cert).hexdigest()

    def update(self, **changes):
        new = dict(self.data, **changes)
        write_json(self.path, new)
        self.data = new

    def summary(self):
        with self.lock:
            return dict(local=self.local, port=self.port, external=self.data['external'],
                        transfers=[dict(t, idleSeconds=int(time.monotonic()-t['updated']))
                                   for t in self.transfers.values()],
                        expires=self.pending[1] if self.pending else 0,
                        devices=[dict(id=k, name=v['name'], since=v['since'])
                                 for k, v in self.data['devices'].items()])

    def invite(self, external):
        if not isinstance(external, str) or (external and not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9.-]{0,252}', external)):
            raise ValueError('Enter an IPv4 address or hostname without a port.')
        if self.local in ('', '0.0.0.0', '127.0.0.1') and not external:
            raise ValueError('Set RECEIVER_BIND to the PC LAN address and restart Compose.')
        secret = secrets.token_urlsafe(24)
        expires = int(time.time()) + 600
        code = 'YS1.' + base64.urlsafe_b64encode(json.dumps(
            [self.local, external, self.port, self.pin, secret], separators=(',', ':')).encode()).decode().rstrip('=')
        png = subprocess.run(['qrencode', '-o', '-', '-s', '5'], input=code.encode(),
                             stdout=subprocess.PIPE, check=True, timeout=5).stdout
        with self.lock:
            self.update(external=external)
            self.pending = (digest(secret), expires)
        return dict(code=code, qr=base64.b64encode(png).decode(), expires=expires)

    def enroll(self, secret, name):
        if not isinstance(name, str) or not name.strip() or not name.isprintable() or len(name)>64:
            raise ValueError
        with self.lock:
            if not self.pending or time.time() >= self.pending[1] or not secrets.compare_digest(
                    self.pending[0], digest(secret)):
                raise PermissionError
            key = secrets.token_urlsafe(32)
            device = secrets.token_hex(12)
            entry = dict(name=name.strip(), since=int(time.time()), hash=digest(key))
            self.update(devices={**self.data['devices'], device: entry})
            self.pending = None
            return dict(device=device, token=key)

    def authorize(self, device, key):
        entry = self.data['devices'].get(device)
        if not entry or not secrets.compare_digest(entry['hash'], digest(key)):
            raise PermissionError

    def revoke(self, device):
        with self.lock:
            if device == 'invite':
                self.pending = None
            else:
                devices = self.data['devices'].copy()
                if not isinstance(device,str) or device not in devices:
                    raise ValueError
                del devices[device]
                self.update(devices=devices)

    @contextmanager
    def progress(self, device, session, index, total):
        key = object()
        with self.lock:
            if device not in self.data['devices']:
                raise PermissionError
            self.transfers[key] = dict(name=self.data['devices'][device]['name'],
                session=session, index=index, total=total, received=0, updated=time.monotonic())
        try:
            yield key
        finally:
            with self.lock:
                del self.transfers[key]

    def receive(self, device, token, stream, length, meta_size, probe=False):
        if not 0 <= meta_size <= 4_000_000 or not meta_size < length <= 2**32:
            raise ValueError
        meta_bytes = stream.read(meta_size)
        if probe:
            if length > 1024 or meta_size:
                raise ValueError
        else:
            meta = json.loads(meta_bytes)
            if not isinstance(meta, dict):
                raise ValueError
            session, index = meta.get('session'), meta.get('sequence')
            if (not isinstance(session,str) or not re.fullmatch(r'[0-9]{8}T[0-9]{6}Z-[0-9a-f]{32}',session)
                    or type(index) is not int or not 0 <= index < 10**8 or meta.get('bytes') != length-meta_size):
                raise ValueError
            # Keep reconnects and filenames independent across paired scoreboards.
            session_id = session[:17] + digest(device+session)[:32]
            target = self.inbox / f'{session_id}-{index:08d}'
            meta.update(originalSession=session, session=session_id, companionDevice=device)
        progress = nullcontext() if probe else self.progress(device, session_id, index, length-meta_size)
        with tempfile.TemporaryDirectory(dir=self.inbox) as tmp, progress as key:
            video = Path(tmp)/'video.ts'
            remaining = length-meta_size
            with video.open('wb') as out:
                while remaining:
                    block = stream.read(min(remaining, 256*1024))
                    if not block:
                        raise ValueError
                    out.write(block)
                    remaining -= len(block)
                    if key is not None:
                        with self.lock:
                            self.transfers[key].update(received=out.tell(), updated=time.monotonic())
                out.flush()
                os.fsync(out.fileno())
            with video.open('rb') as src:
                checksum = hashlib.file_digest(src,'sha256').hexdigest()
            if not probe:
                meta['companionDigest'] = checksum
                meta['companionMetadata'] = hashlib.sha256(meta_bytes).hexdigest()
                write_json(Path(tmp)/'metadata.json',meta)
                with self.lock:
                    self.authorize(device,token)
                    if target.exists():
                        old = json.loads((target/'metadata.json').read_bytes())
                        if old != meta:
                            raise ValueError
                        with (target/'video.ts').open('rb') as src:
                            if hashlib.file_digest(src,'sha256').hexdigest()!=checksum:
                                raise ValueError
                    else:
                        Path(tmp).rename(target)
            return dict(sha256=checksum)


class Upload(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def do_POST(self):
        registry = self.server.registry
        try:
            auth = self.headers.get('Authorization','')
            size = int(self.headers.get('Content-Length','-1'))
            if not auth.startswith('Bearer ') or 'Transfer-Encoding' in self.headers:
                raise PermissionError
            secret = auth[7:]
            if self.path == '/pair' and 0 < size <= 512:
                data = registry.enroll(secret, self.rfile.read(size).decode())
            else:
                device = self.headers.get('X-Device','')
                registry.authorize(device,secret)
                if self.path == '/check':
                    data = dict(ok=True)
                elif self.path in ('/probe','/part'):
                    data = registry.receive(device,secret,self.rfile,size,int(self.headers.get('X-Metadata','0')),
                                            self.path=='/probe')
                else:
                    raise ValueError
        except PermissionError:
            return self.send_error(403)
        except (ValueError, RecursionError):
            return self.send_error(400)
        except OSError:
            return self.send_error(507)
        body=json.dumps(data).encode()
        self.send_response(200)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Content-Type','application/json')
        self.end_headers()
        self.wfile.write(body)


class InboxServer(ThreadingHTTPServer):
    def process_request_thread(self, request, address):
        try:
            request.settimeout(10)
            with self.context.wrap_socket(request,server_side=True) as conn:
                conn.settimeout(60)
                self.finish_request(conn,address)
        except OSError:
            pass
        finally:
            request.close()


def serve(directory, inbox):
    server = InboxServer(('127.0.0.1',2443),Upload)
    server.context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.context.load_cert_chain(directory/'cert.pem', directory/'key.pem')
    server.registry = Registry(directory,inbox)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server.registry
