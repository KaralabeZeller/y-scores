"""Optional single-camera recorder and on-demand admin preview."""
import companion
import android_camera
from contextlib import ExitStack
import csv
import hashlib
from urllib.parse import urlsplit
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import threading
import time
from uuid import uuid4

STATE = Path('/var/lib/y-scores')
RUNTIME = Path('/run/y-scores-video')
SYSTEM_DISK = Path('/var/lib/y-scores-video')
DISK = Path(os.getenv('Y_SCORES_RECORDING_DISK', '/mnt/y-scores-video'))
MODES = ('off', 'match', 'continuous')


def write_json(path, data):
    tmp = path.with_suffix('.tmp')
    with os.fdopen(os.open(tmp, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600), 'w') as stream:
        json.dump(data, stream)
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(path)


def read_json(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def settings(state):
    saved = read_json(state / 'video-settings.json')
    source = saved.get('source', os.getenv('VIDEO_SOURCE', ''))
    remote = os.getenv('VIDEO_REMOTE', '')
    return dict(source=source, listen=os.getenv('VIDEO_LISTEN') == '1',
                court=os.getenv('VIDEO_COURT_ID', ''), limit=os.getenv('VIDEO_BWLIMIT', '1M'),
                provider='existing' if remote else 'local', destination=remote, revision='') | saved


def usb_source(source):
    return bool(re.fullmatch(r'/dev/(?:video[0-9]+|v4l/by-path/[A-Za-z0-9_.:+-]+-usb-[A-Za-z0-9_.:+-]+-video-index0)', source))


def usb_cameras(sysfs=Path('/sys/class/video4linux'), dev=Path('/dev')):
    """Prefer a stable USB port over kernel enumeration. Skip UVC metadata nodes."""
    aliases = {}
    for link in (dev / 'v4l/by-path').glob('*-usb-*-video-index0'):
        try:
            source = '/dev/v4l/by-path/' + link.name
            if usb_source(source):
                aliases[link.resolve(strict=True)] = source
        except (OSError, RuntimeError):
            continue
    cameras = []
    for entry in sorted(sysfs.glob('video[0-9]*')):
        try:
            if (entry / 'device/driver').resolve(strict=True).name != 'uvcvideo':
                continue
            if (entry / 'index').read_text().strip() != '0':
                continue
            node = dev / entry.name
            if not os.access(node, os.R_OK | os.W_OK):
                continue
            name = (entry / 'name').read_text(errors='replace').strip()
            cameras.append(dict(source=aliases.get(node, '/dev/' + entry.name),
                                label=f'{name} ({entry.name})'))
        except (OSError, RuntimeError):
            continue  # Unplugged during discovery.
    return cameras


def saved_inputs(config):
    inputs = dict(config.get('savedInputs', {}))
    source = config.get('source', '')
    if usb_source(source):
        inputs['usb'] = source
    elif source.startswith(('rtsp://','rtmp://')):
        inputs['push' if config.get('listen') else 'pull'] = source
    return inputs


def public_endpoint(source):
    endpoint = ''
    try:
        url = urlsplit(source)
        if url.scheme in ('rtmp','rtsp') and url.hostname:
            host = f'[{url.hostname}]' if ':' in url.hostname else url.hostname
            endpoint = f'{url.scheme}://{host}' + (f':{url.port}' if url.port else '')
    except ValueError:
        pass
    return endpoint


def public_settings(config):
    sources = saved_inputs(config)
    return dict({k: config[k] for k in ('court', 'limit', 'listen', 'provider', 'destination', 'revision')},
                sourceEndpoint=public_endpoint(config['source']), hasPassword=bool(config.get('smbPass')),
                inputEndpoints={k:public_endpoint(v) for k,v in sources.items() if k in ('push','pull')},
                lastUsbDevice=sources.get('usb',''),
                keyAccount=(config.get('key') or {}).get('client_email',''),
                usbDevice=config['source'] if usb_source(config['source']) else '',
                androidPhone=config['source']==android_camera.SOURCE,
                receiver=companion.public(config.get("receiver")),
                smbHost=config.get('smbHost', ''), smbUser=config.get('smbUser', ''),
                hasSource=bool(config['source']), hasKey=bool(config.get('key')))


def pair_receiver(state, data):
    if not isinstance(data, dict):
        raise ValueError('Enter an invitation and device name.')
    peer = companion.pair(data.get('code'),data.get('name'))
    # Do not switch an active upload queue until the operator explicitly saves.
    write_json(state/'companion-pending.json', peer)
    return companion.public(peer)


def receiver_settings(state,data,saved):
    selected = data.get('receiver')
    if not isinstance(selected,dict):
        raise ValueError('Pair this scoreboard with a Companion first.')
    for peer in (saved.get('receiver'),read_json(state/'companion-pending.json')):
        if peer and peer['device']==selected.get('device'):
            return peer | companion.addresses(selected.get('local'),selected.get('external'),selected.get('port'))
    raise ValueError('Pair this scoreboard with a Companion first.')


def validate_settings(state, data):
    current = status(state)['settings']
    if data.get('revision') != current['revision']:
        raise ValueError('Settings changed. Reload before saving.')
    saved = read_json(state / 'video-settings.json')
    config = {}
    for field in ('court', 'limit', 'destination', 'provider', 'source'):
        value = data.get(field, '')
        if not isinstance(value, str) or not value.isprintable() or len(value) > 1024:
            raise ValueError('Invalid video setting')
        config[field] = value.strip()
    remembered = saved_inputs(saved)
    restore = data.get('restoreInput')
    if restore is not None:
        if (restore not in ('pull','push') or restore not in remembered or config['source']
                or (data.get('listen') is True) != (restore=='push')):
            raise ValueError('No matching saved input')
        config['source'] = remembered[restore]
    if not config['source']:
        if 'source' in saved:
            config['source'] = saved['source']
        else:
            del config['source']
    config['listen'] = data.get('listen') is True
    if 'source' in config:
        try:
            url = urlsplit(config['source'])
            if config['source'] != android_camera.SOURCE and not usb_source(config['source']) and (not url.hostname or url.port == 0):
                raise ValueError
            command(config['source'], config['listen'])
        except ValueError:
            raise ValueError('Use a USB camera, Android phone, RTSP or RTMP. Push requires RTMP.') from None
    elif not current['hasSource'] or config['listen'] != current['listen']:
        raise ValueError('Enter the camera URL')
    if len(config['court']) > 64 or not re.fullmatch(r'[1-9][0-9]{0,5}[kKmM]', config['limit']):
        raise ValueError('Use a court ID up to 64 characters and a bandwidth such as 512K or 1M')
    provider = config['provider']
    dest = config['destination']
    if saved.get('receiver'):
        config['receiver'] = saved['receiver']
    if provider == 'companion':
        config['receiver'] = receiver_settings(state,data,saved)
        # Older recorder versions must never interpret this as an rclone path.
        config['destination'] = ''
    elif provider == 'local':
        config['destination'] = ''
    elif provider == 'smb':
        host, user = data.get('smbHost'), data.get('smbUser')
        if not isinstance(host, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9.-]{0,252}', host):
            raise ValueError('Enter the PC name or IP address')
        if not isinstance(user, str) or not user.isprintable() or not 1 <= len(user) <= 128:
            raise ValueError('Enter the Windows share user')
        if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_. -]*(?:/[A-Za-z0-9_][A-Za-z0-9_. -]*)*', dest) or '..' in dest:
            raise ValueError('Enter Share/folder without the PC name')
        password = data.get('smbPassword', '')
        if not isinstance(password, str) or not password.isprintable() or len(password) > 512:
            raise ValueError('Invalid share password')
        if password:
            try:
                secret = subprocess.run(['rclone', 'obscure', '-'], input=password, text=True,
                                        capture_output=True, check=True, timeout=5).stdout.strip()
            except (OSError, subprocess.SubprocessError):
                raise ValueError('Install the video service before configuring Windows storage') from None
        elif host == saved.get('smbHost') and user == saved.get('smbUser') and saved.get('smbPass'):
            secret = saved['smbPass']
        else:
            raise ValueError('Enter the password for this PC and user')
        config.update(smbHost=host, smbUser=user, smbPass=secret)
    elif provider in ('gcs', 'existing'):
        pattern = (r'[a-z0-9][a-z0-9._-]{1,61}[a-z0-9](?:/.*)?' if provider == 'gcs'
                   else r'[a-zA-Z0-9_][a-zA-Z0-9_-]*:.*')
        if not re.fullmatch(pattern, dest) or not re.fullmatch(r'[a-zA-Z0-9_./: -]+', dest) or '..' in dest:
            raise ValueError('Enter bucket/folder or a configured remote:folder')
    else:
        raise ValueError('Invalid upload provider')
    if provider == 'gcs' or saved.get('key'):
        key = data.get('key', saved.get('key')) if provider == 'gcs' else saved['key']
        if not isinstance(key, dict) or key.get('type') != 'service_account' or not all(
                isinstance(key.get(k), str) and key[k] for k in ('client_email', 'private_key')):
            raise ValueError('Select a Google service account JSON key')
        config['key'] = {k: key[k] for k in ('type', 'client_email', 'private_key')}
        config['key']['token_uri'] = 'https://oauth2.googleapis.com/token'
    config['savedInputs'] = saved_inputs(dict(config, savedInputs=remembered))
    return config


def save_settings(state, data):
    config = validate_settings(state, data)
    config['revision'] = uuid4().hex
    write_json(state / 'video-settings.json', config)
    return status(state)


def listener_info(config, interfaces):
    """Expose the local bind address, never a camera credential or custom key."""
    import ipaddress
    preferred = os.getenv('Y_SCORES_WIFI_INTERFACE', 'wlan0')
    choices = sorted(interfaces, key=lambda pair: (pair[0] != preferred, pair[0]))
    info = dict(addresses=[dict(name=name, ip=ip) for name, ip in choices])
    if config.get('listen'):
        try:
            url = urlsplit(config['source'])
            if url.scheme == 'rtmp':
                ip = str(ipaddress.IPv4Address(url.hostname))
                port = url.port or 1935
                info.update(ip=ip, port=port, standard=config['source'] in (
                    f'rtmp://{ip}:{port}/live/court2', f'rtmp://{ip}/live/court2'))
        except (ValueError, KeyError, TypeError):
            pass
    return info


def status(state):
    from local_access import lan_interfaces
    result = read_json(RUNTIME / 'video-status.json')
    result['online'] = 0 <= time.time() - result.get('at', 0) < 15
    saved = settings(state)
    config = public_settings(saved)
    result['listener'] = listener_info(saved, lan_interfaces())
    active = result.get('active', {})
    if 'source' not in read_json(state / 'video-settings.json') and active.get('hasSource'):
        config['hasSource'] = True
    result['settings'] = config if config['revision'] else active or config
    result['pendingReceiver'] = companion.public(read_json(state/'companion-pending.json'))
    result['mode'] = read_json(state / 'video-mode.json').get('mode', 'off')
    return result


def set_mode(state, mode):
    if mode not in MODES:
        raise ValueError('Invalid video mode')
    if mode != 'off' and not status(state)['online']:
        raise ValueError('Video service unavailable')
    write_json(state / 'video-mode.json', {'mode': mode})
    return status(state)


def publish_context(server):
    device = server.device
    previous = None
    last = 0
    while not device.stop.wait(1):
        try:
            if not (RUNTIME / 'video-status.json').exists():
                continue
            with device.lock:
                settings = device.effective_settings()
            context = dict(deviceId=server.identity.public()['id'], mode=settings['mode'],
                           matchId=settings.get('match_id') if settings['mode'] == 'match' else None)
            if settings['mode'] == 'manual':
                with device.manual.lock:
                    game = device.manual.data
                    context.update(localGameId=device.manual.game_id, matchId=game.get('platformMatchId'),
                                   finished=bool(game.get('finished')), started=bool(
                                       game['running'] or game['elapsed'] or game['period'] > 1 or game.get('platformMatchId')))
            if context != previous or time.monotonic() - last >= 5:
                write_json(RUNTIME / 'video-context.json', dict(context, at=time.time()))
                previous, last = context, time.monotonic()
        except (OSError, ValueError, KeyError):
            continue


def wanted(mode, context):
    if mode == 'continuous':
        return True
    if mode != 'match' or context.get('finished'):
        return False
    return (context.get('mode') == 'match' and bool(context.get('matchId'))) or (
        context.get('mode') == 'manual' and bool(context.get('started')))


def camera_input(source, listen):
    if source == android_camera.SOURCE and not listen:
        options = ['-fflags', '+genpts', '-r', '30', '-f', 'h264', '-rw_timeout', '15000000']
    elif usb_source(source) and not listen:
        options = ['-f', 'v4l2']
    elif source.startswith('rtsp://') and not listen:
        options = ['-rtsp_transport', 'tcp']
    elif source.startswith('rtmp://'):
        options = ['-listen', '1'] if listen else []
    else:
        raise ValueError('Expected USB webcam, RTSP pull or RTMP pull/listen')
    return [*options, '-i', source]


def command(source, listen, seconds=60):
    output = ['-map', '0:a:0?', '-c', 'copy']
    if source == android_camera.SOURCE:
        output = ['-an', '-c:v', 'copy', '-bsf:v', 'setts=ts=N/(30*TB):duration=1/(30*TB)']
    if usb_source(source) and not listen:
        output = ['-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p',
                  '-crf', '23', '-force_key_frames', f'expr:gte(t,n_forced*{seconds})']
    return ['ffmpeg', '-nostdin', '-loglevel', 'error', *camera_input(source, listen),
            '-map', '0:v:0', *output, '-f', 'segment',
            '-segment_format', 'mpegts', '-segment_time', str(seconds),
            '-segment_list', 'closed.csv', '-segment_list_type', 'csv', '%08d.ts']


PREVIEW_LOCK = threading.Lock()


def follow_capture(folder, pipe, done):
    """Follow the open segment across rotations without taking the recorder lock."""
    current = None
    try:
        while not done.is_set() and folder.is_dir():
            if current:
                block = current.read(64 * 1024)
                if block:
                    pipe.write(block)
                    continue
            newest = max(folder.glob('[0-9]' * 8 + '.ts'), default=None)
            if newest and (not current or newest.name > Path(current.name).name):
                try:
                    stream = newest.open('rb')
                except FileNotFoundError:
                    continue
                if current:
                    current.close()
                else:
                    # Start near live, letting the decoder sync at a keyframe.
                    stream.seek(max(0, os.fstat(stream.fileno()).st_size - 512 * 1024) // 188 * 188)
                current = stream
            else:
                done.wait(.08)
    except (OSError, ValueError):
        pass
    finally:
        if current:
            current.close()
        pipe.close()


def preview_frames(state):
    """Yield native-size JPEGs for one viewer. Caller holds PREVIEW_LOCK."""
    status = read_json(RUNTIME / 'video-status.json')
    config = settings(state)
    if not 0 <= time.time() - status.get('at', 0) < 15:
        raise ValueError('offline')
    if config['revision'] != status.get('active', {}).get('revision', ''):
        raise ValueError('applying')
    session = status.get('session')
    folder = None
    if session:
        if not re.fullmatch(r'\d{8}T\d{6}Z-[a-f0-9]{32}', session):
            raise ValueError('unavailable')
        disk = SYSTEM_DISK if status.get('systemDisk') else DISK
        folder = disk / 'recordings' / (session + '.capture')
        inputs = ['-f', 'mpegts', '-i', 'pipe:0']
    else:
        source = config['source']
        if not source:
            raise ValueError('source')
        if status.get('state') == 'waiting':
            raise ValueError('waiting')
        if usb_source(source) and source not in [cam['source'] for cam in usb_cameras()]:
            raise ValueError('camera')
        inputs = camera_input(source, config['listen'])
    args = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-threads', '2',
            '-analyzeduration', '500000', '-probesize', '2000000', *inputs,
            '-map', '0:v:0', '-an', '-vf', 'fps=4', '-threads', '2',
            '-c:v', 'mjpeg', '-q:v', '5', '-f', 'mpjpeg', 'pipe:1']
    done = threading.Event()
    with android_camera.connect(args) as resolved, subprocess.Popen(resolved, stdin=subprocess.PIPE if folder else subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        timer = threading.Timer(12, proc.kill)
        timer.start()
        try:
            if folder:
                threading.Thread(target=follow_capture, args=(folder, proc.stdin, done), daemon=True).start()
            started = None
            while line := proc.stdout.readline(256):
                if not line.lower().startswith(b'content-type: image/jpeg'):
                    continue
                length = proc.stdout.readline(256)
                if not length.lower().startswith(b'content-length:'):
                    break
                size = int(length.split(b':')[1])
                if not 0 < size <= 12 * 1024 * 1024 or proc.stdout.readline(4).strip():
                    break
                frame = proc.stdout.read(size)
                if len(frame) != size:
                    break
                if started is None:
                    started = time.monotonic()
                    timer.cancel()
                    timer = threading.Timer(10, proc.kill)
                    timer.start()
                if time.monotonic() - started >= 10:
                    break
                yield frame
        finally:
            done.set()
            timer.cancel()
            proc.kill()
            proc.wait()


def finalize(folder, video, timing, metadata):
    # Publish a directory only after both files are closed. Recover interrupted moves on boot.
    target = folder.parent / (folder.stem + '-' + video.stem + '.part')
    target.mkdir(exist_ok=True)
    write_json(target / 'metadata.json', dict(metadata, sequence=int(video.stem),
               mediaSeconds=timing, lastWriteAt=video.stat().st_mtime,
               bytes=video.stat().st_size, interrupted=timing is None))
    video.rename(target / 'video.ts')
    target.rename(target.with_suffix('.ready'))


def recover(root):
    for part in root.glob('*.part'):
        if (part / 'video.ts').exists() and (part / 'metadata.json').exists():
            part.rename(part.with_suffix('.ready'))
    for folder in root.glob('*.capture'):
        metadata = read_json(folder / 'session.json')
        for video in folder.glob('*.ts'):
            if video.stat().st_size:
                finalize(folder, video, None, metadata)
            else:
                video.unlink()
        for name in ('closed.csv', 'session.json', 'session.tmp'):
            (folder / name).unlink(missing_ok=True)
        folder.rmdir()


def waiting_for_publisher(pid):
    """Distinguish an idle FFmpeg listener from a stalled RTMP handshake on Linux."""
    try:
        sockets = set()
        for fd in Path(f'/proc/{pid}/fd').iterdir():
            try:
                sockets.add(os.readlink(fd))
            except FileNotFoundError:
                continue  # The process closed this descriptor during enumeration.
        for table in ('tcp', 'tcp6'):
            path = Path('/proc/net') / table
            if not path.exists():
                continue
            for line in path.read_text().splitlines()[1:]:
                fields = line.split()
                if len(fields) >= 10 and fields[3] == '0A' and f'socket:[{fields[9]}]' in sockets:
                    return True
    except OSError:
        pass
    return False


class Capture:
    def __init__(self, root, args, context, court=None):
        self.folder = root / (time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()) + '-' + uuid4().hex + '.capture')
        self.metadata = dict(session=self.folder.stem, courtId=court, openedAt=time.time(), contexts=[context])
        self.offset = 0
        self.completed_bytes = self.segments = 0
        self.last_bytes = 0
        self.listen = '-listen' in args
        self.last_change = time.monotonic()
        with ExitStack() as resources:
            resolved = resources.enter_context(android_camera.connect(args))
            self.folder.mkdir()
            self.save()
            self.process = subprocess.Popen(resolved, cwd=self.folder, stderr=subprocess.DEVNULL)
            self.resources = resources.pop_all()

    def save(self):
        write_json(self.folder / 'session.json', self.metadata)

    def poll(self, context):
        if context != self.metadata['contexts'][-1]:
            self.metadata['contexts'].append(context)
            self.save()
        if 'firstDataAt' not in self.metadata and any(p.stat().st_size for p in self.folder.glob('*.ts')):
            self.metadata['firstDataAt'] = time.time()
            self.save()
        listing = self.folder / 'closed.csv'
        if listing.exists():
            with listing.open('rb') as stream:
                stream.seek(self.offset)
                while (line := stream.readline()).endswith(b'\n'):
                    name, start, end = next(csv.reader([line.decode()]))
                    if not re.fullmatch(r'\d{8}\.ts', name):
                        raise ValueError('Invalid segment name')
                    self.completed_bytes += (self.folder / name).stat().st_size
                    self.segments += 1
                    finalize(self.folder, self.folder / name, [float(start), float(end)], self.metadata)
                    self.offset = stream.tell()
                    self.metadata['contexts'] = [context]
                    self.save()
        total = self.completed_bytes + sum(p.stat().st_size for p in self.folder.glob('*.ts'))
        if total != self.last_bytes:
            self.last_bytes = total
            self.last_change = time.monotonic()
        if self.process.poll() is not None:
            return False
        if self.listen and not total and waiting_for_publisher(self.process.pid):
            self.last_change = time.monotonic()
        return time.monotonic() - self.last_change < 30

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=6)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.resources.close()
        self.poll(self.metadata['contexts'][-1])
        recover(self.folder.parent)


def update_stats(stream, report):
    for line in stream:
        try:
            stats = json.loads(line).get('stats') or {}
            if stats:
                report.update(done=stats.get('bytes', 0), size=stats.get('totalBytes', 0),
                              speed=stats.get('speed', 0), eta=stats.get('eta'))
        except (ValueError, AttributeError):
            continue


def run_transfer(args, report, env):
    with subprocess.Popen(args + ['--use-json-log', '--stats', '1s', '--stats-log-level', 'NOTICE'],
                          env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) as proc:
        reader = threading.Thread(target=update_stats, args=(proc.stderr, report), daemon=True)
        reader.start()
        try:
            deadline = time.monotonic() + 1800
            while True:
                try:
                    code = proc.wait(timeout=1)
                    break
                except subprocess.TimeoutExpired:
                    if time.monotonic() >= deadline or not Path(args[2]).is_dir():
                        raise
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            reader.join()
        if code:
            raise subprocess.CalledProcessError(code, 'rclone')


def transfer(folder, remote, limit, report=None, env=None):
    if report is None:
        report = {}
    dest = remote.rstrip('/') + '/' + folder.stem
    common = ['--bwlimit', limit, '--retries', '1', '--transfers', '1', '--checkers', '1']
    for operation in (['copy', '--immutable'], ['check', '--one-way', '--download']):
        args = ['rclone', *operation, str(folder), dest, *common]
        report.update(phase=operation[0], done=0, size=0, speed=0, eta=None)
        run_transfer(args, report, env)
    with QUEUE_LOCK:
        folder.rename(folder.with_suffix('.verified'))


def upload_target(config):
    if config['provider'] == 'companion':
        return 'Y-Scores Companion', None
    if config['provider'] == 'smb':
        env = dict(os.environ, RCLONE_CONFIG_YSWINDOWS_TYPE='smb',
                   RCLONE_CONFIG_YSWINDOWS_HOST=config['smbHost'],
                   RCLONE_CONFIG_YSWINDOWS_USER=config['smbUser'],
                   RCLONE_CONFIG_YSWINDOWS_PASS=config['smbPass'])
        return 'yswindows:' + config['destination'], env
    if config['provider'] == 'gcs':
        env = dict(os.environ, RCLONE_CONFIG_YSVIDEO_TYPE='google cloud storage',
                   RCLONE_CONFIG_YSVIDEO_SERVICE_ACCOUNT_CREDENTIALS=json.dumps(config['key']))
        return 'ysvideo:' + config['destination'], env
    return config['destination'], None


def test_delivery(state, data, action):
    if data.get('provider')=='companion' and action in ('connect','upload'):
        peer = receiver_settings(state,data,settings(state))
        if action=='upload':
            return companion.request(peer,'probe',os.urandom(256))
        return companion.request(peer,'check')
    config = validate_settings(state, data)
    remote, env = upload_target(config)
    if not remote or action not in ('connect', 'upload'):
        raise ValueError('Select an upload destination')
    env = dict(env or os.environ, RCLONE_CONFIG='/var/lib/y-scores-video/rclone.conf')

    def run(*args, payload=None):
        try:
            return subprocess.run(['rclone', *args, '--retries', '1', '--low-level-retries', '1'],
                                  input=payload, stdout=subprocess.PIPE if args[0] == 'cat' else subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL, env=env, timeout=12, check=True).stdout
        except (OSError, subprocess.SubprocessError):
            raise ValueError('Check the destination, network and account permissions') from None

    if action == 'connect':
        run('lsf', remote, '--max-depth', '1')
    else:
        probe = remote.rstrip('/') + '/ys-test-' + uuid4().hex + '.txt'
        payload = uuid4().hex.encode()
        run('rcat', probe, payload=payload)
        if run('cat', probe, '--count', '33') != payload:
            raise ValueError('Uploaded test file did not verify')
    return {'ok': True}


QUEUE_LOCK = threading.Lock()
WORKER_ID = uuid4().hex
SCOPES = ('verified', 'all')


def request_cleanup(data):
    """The admin can write to runtime, but only the worker owns recording storage."""
    scope = data.get('scope')
    status = read_json(RUNTIME / 'video-status.json')
    path = RUNTIME / 'cleanup.json'
    if (scope not in SCOPES or data.get('confirm') is not True or
            (scope == 'all' and data.get('confirmAll') is not True)):
        raise ValueError('Confirm a valid cleanup selection.')
    preview = status.get('cleanup', {}).get(scope)
    if not preview or not (preview['count'] or preview.get('active')) or not 0 <= time.time() - status['at'] < 15:
        raise ValueError('Refresh Video and check the recording service.')
    if data.get('token') != preview['token'] or path.exists():
        raise ValueError('Recording list changed or cleanup in progress. Refresh and retry.')
    job = dict(id=uuid4().hex, scope=scope, token=preview['token'], at=time.time(),
               confirmAll=data.get('confirmAll') is True)
    write_json(path, job)
    return {'id': job['id']}


def inventory(root, session, report):
    groups = {scope: [] for scope in SCOPES}
    for folder in root.iterdir():
        kind = {'.verified': 'verified', '.ready': 'pending'}.get(folder.suffix)
        # Finalized segments are independent of the open .capture file.
        if not kind:
            continue
        if not re.fullmatch(r'[0-9]{8}T[0-9]{6}Z-[0-9a-f]{32}-[0-9]{8}', folder.stem):
            continue
        try:
            if folder.is_symlink() or not folder.is_dir():
                continue
            files = list(folder.iterdir())
            if {p.name for p in files} != {'metadata.json', 'video.ts'}:
                continue
            if any(p.is_symlink() or not p.is_file() for p in files):
                continue
            item = (folder, sum(p.stat().st_size for p in files))
        except OSError:
            continue
        if kind == 'verified' and not (report.get('uploading') and folder.stem == report.get('segment')):
            groups['verified'].append(item)
        groups['all'].append(item)
    preview = {}
    for key, items in groups.items():
        digest = hashlib.sha256((WORKER_ID + key).encode())
        if key == 'all':
            digest.update((session or '').encode())
        for folder, size in sorted(items):
            digest.update(f'{folder.stem}:{size};'.encode())
        active = key == 'all' and bool(session)
        preview[key] = dict(count=len(items), active=active, bytes=sum(size for _, size in items),
                            token=digest.hexdigest())
    return preview, groups


def process_cleanup(root, session, report, capture=None):
    path = RUNTIME / 'cleanup.json'
    job = read_json(path)
    scope = job.get('scope')
    result = dict(id=job.get('id'), removed=0, failed=0, stale=True)
    try:
        if scope not in SCOPES or not 0 <= time.time() - job.get('at', 0) < 30:
            return
        if scope == 'all' and job.get('confirmAll') is not True:
            return
        with QUEUE_LOCK:
            preview, groups = inventory(root, session, report)
            if preview[scope]['token'] != job.get('token'):
                return
            if scope == 'all' and capture is not None:
                capture.close()
                result['closed'] = True
                _, groups = inventory(root, None, report)
            result['stale'] = False
            for folder, _ in groups[scope]:
                try:
                    if folder.is_symlink():
                        raise OSError('Unexpected link')
                    retired = folder.with_suffix('.deleting')
                    folder.rename(retired)
                    (retired / 'video.ts').unlink()
                    (retired / 'metadata.json').unlink()
                    retired.rmdir()
                    result['removed'] += 1
                except OSError:
                    result['failed'] += 1
    finally:
        report['cleanupResult'] = result
        path.unlink(missing_ok=True)


def uploads(root, stop, report):
    failures = {}
    revision = None
    while not stop.is_set():
        pending = sorted(root.glob('*.ready'))
        config = settings(STATE)
        remote, env = upload_target(config)
        report.update(uploading=False, remote=bool(remote), phase=None, segment=None)
        if not pending or not remote:
            report.update(uploadError=False, retryAt=None)
            stop.wait(3)
            continue
        if revision != config['revision']:
            failures.clear()
            revision = config['revision']
        # A successful upload removes a folder from pending. Never carry a
        # numeric cursor across scans. Retry the oldest gap before newer parts.
        for folder in pending:
            if stop.is_set() or settings(STATE)['revision'] != config['revision']:
                break
            if failures.get(folder, (0, 0))[1] > time.monotonic():
                continue
            with QUEUE_LOCK:
                if not folder.is_dir() or folder.is_symlink():
                    continue
                report.update(uploading=True, segment=folder.stem, uploadError=False, retryAt=None,
                              target=config['destination'])
            try:
                if config['provider']=='companion':
                    companion.request(config['receiver'],'part',folder=folder,limit=config['limit'],report=report)
                    with QUEUE_LOCK:
                        folder.rename(folder.with_suffix('.verified'))
                else:
                    transfer(folder, remote, config['limit'], report, env)
                failures.pop(folder, None)
                report.update(lastVerified=time.time(), deliveryError='')
                if failures:
                    break  # Recheck older gaps after each completed transfer.
            except (OSError, subprocess.SubprocessError, ValueError) as exc:
                if not folder.exists():
                    failures.pop(folder, None)
                    report.update(uploading=False, segment=None, uploadError=False, retryAt=None)
                    break
                report.update(deliveryError=str(exc) if isinstance(exc,ValueError) else '',uploadError=True, uploading=False, retryAt=time.time() + 30)
                attempts = failures.get(folder, (0, 0))[0] + 1
                # A permanently bad part must not block all other recordings.
                failures[folder] = (attempts, time.monotonic() + (120 if attempts >= 2 else 0))
                for _ in range(30):
                    if stop.wait(1) or settings(STATE)['revision'] != config['revision']:
                        break
                break
        else:
            if failures:
                stop.wait(1)


def queue_counts(root):
    # The upload thread can spend minutes inside rclone as new recordings arrive.
    pending = verified = 0
    with os.scandir(root) as entries:
        for entry in entries:
            if entry.name.endswith('.ready') and entry.is_dir():
                pending += 1
            elif entry.name.endswith('.verified') and entry.is_dir():
                verified += 1
    return dict(pending=pending, verified=verified)


def disk_available():
    # A systemd ReadWritePaths bind mount alone must never qualify as a recording disk.
    if DISK == SYSTEM_DISK:
        return DISK.is_dir() and not DISK.is_symlink()
    return DISK.is_mount() and DISK.stat().st_dev != DISK.parent.stat().st_dev


def main():
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    report = {}
    next_scan = next_inventory = 0
    camera = None
    root = DISK / 'recordings'
    capture = uploader = None
    retry = tail = 0
    context = {}
    try:
        while not stop.is_set():
            config = settings(STATE)
            active = public_settings(config)
            if not disk_available():
                write_json(RUNTIME / 'video-status.json', dict(at=time.time(), state='disk', active=active))
                if uploader:
                    return
                stop.wait(3)
                continue
            if not uploader:
                root.mkdir(exist_ok=True)
                recover(root)
                uploader = threading.Thread(target=uploads, daemon=True, args=(
                    root, stop, report))
                uploader.start()
            session = capture.folder.stem if capture else None
            if (RUNTIME / 'cleanup.json').exists():
                process_cleanup(root, session, report, capture)
                if report.get('cleanupResult', {}).get('closed'):
                    capture = session = None
                next_scan = next_inventory = 0
            if time.monotonic() >= next_scan:
                report.update(queue_counts(root))
                next_scan = time.monotonic() + 3
            if time.monotonic() >= next_inventory:
                report['cleanup'], _ = inventory(root, session, report)
                next_inventory = time.monotonic() + 10
            usage = shutil.disk_usage(root)
            free = usage.free
            current = (config['source'], config['listen'], config['court'])
            if camera != current:
                if capture:
                    capture.close()
                    capture = None
                camera = current
                retry = 0
            mode = read_json(STATE / 'video-mode.json').get('mode', 'off')
            sample = read_json(RUNTIME / 'video-context.json')
            observed = sample.pop('at', 0)
            if 0 <= time.time() - observed < 15:
                if sample != {k:v for k,v in context.items() if k != 'observedAt'}:
                    context = dict(sample, observedAt=observed)
            elif context:
                context = {}
            reserve = 10 if DISK == SYSTEM_DISK else 2
            low = free < reserve * 1024**3
            if mode == 'match' and wanted(mode, context):
                tail = time.monotonic() + 30
            elif mode != 'match':
                tail = 0
            run = bool(config['source']) and not low and (wanted(mode, context) or time.monotonic() < tail)
            if capture and (not run or not capture.poll(context)):
                capture.close()
                capture = None
                retry = time.monotonic() + (5 if run else 0)
            cameras = usb_cameras()
            available = not usb_source(config['source']) or any(
                camera['source'] == config['source'] for camera in cameras)
            if run and available and not capture and time.monotonic() >= retry:
                try:
                    capture = Capture(root, command(config['source'], config['listen']), context, config['court'])
                except (ValueError, OSError):
                    if config['source'] != android_camera.SOURCE:
                        raise
                    retry = time.monotonic()+5
            state = 'low' if low else 'idle'
            if not config['source']:
                state = 'unconfigured'
            if run:
                state = 'recording' if capture and capture.last_bytes else 'waiting'
            write_json(RUNTIME / 'video-status.json', dict(report, at=time.time(), state=state, free=free, companionReady=True,
                       usbCameras=cameras, systemDisk=DISK == SYSTEM_DISK, reserve=reserve, active=active, total=usage.total, match=context.get('matchId') or context.get('localGameId'),
                       startedAt=capture.metadata.get('firstDataAt') if capture else None,
                       captured=capture.last_bytes if capture else 0, segments=capture.segments if capture else 0,
                       session=capture.folder.stem if capture else None))
            stop.wait(1)
    finally:
        stop.set()
        if capture:
            capture.close()


if __name__ == '__main__':
    main()
