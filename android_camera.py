"""Video-only Android capture via the locally installed scrcpy server."""
from contextlib import contextmanager, suppress
import os
from pathlib import Path
import secrets
import subprocess
import time

SOURCE = 'android:usb'
VERSION = '5.0.1'
SERVER = Path('/opt/y-scores/android/scrcpy-server')
ADB = ['adb', '-H', '127.0.0.1', '-P', '5041', '-d']


def adb(*args):
    try:
        return subprocess.run([*ADB, *args], env=dict(os.environ, HOME='/var/lib/y-scores-android'),
                              capture_output=True, text=True, check=True, timeout=6).stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError('Android USB connection unavailable') from exc


@contextmanager
def connect(args):
    if SOURCE not in args:
        yield args
        return
    if not SERVER.is_file():
        raise ValueError('Install Android capture first')
    import fcntl
    with open('/run/y-scores-video/android.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if adb('get-state') != 'device':
            raise ValueError('Authorize USB debugging')
        sid = f'{secrets.randbits(31):08x}'
        name = 'scrcpy_' + sid
        jar = f'/data/local/tmp/ys-camera-{sid}.jar'
        server = port = None
        try:
            adb('push', str(SERVER), jar)
            port = adb('forward', 'tcp:0', 'localabstract:' + name)
            if not port.isdecimal() or not 0 < int(port) <= 65535:
                raise ValueError('Invalid camera port')
            server = subprocess.Popen([*ADB, 'shell', 'CLASSPATH='+jar, 'app_process', '/',
                'com.genymobile.scrcpy.Server', VERSION, 'scid='+sid, 'video_source=camera',
                'camera_id=0', 'camera_size=1920x1080', 'camera_fps=30', 'video_codec=h264',
                'video_bit_rate=8000000', 'video_codec_options=frame-rate=30,i-frame-interval=2',
                'audio=false', 'control=false', 'tunnel_forward=true', 'raw_stream=true'],
                env=dict(os.environ, HOME='/var/lib/y-scores-android'),
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
            deadline = time.monotonic()+8
            while name not in adb('shell', 'cat', '/proc/net/unix'):
                if server.poll() is not None or time.monotonic() >= deadline:
                    raise ValueError('Android camera startup failed')
                time.sleep(.15)
            yield [f'tcp://127.0.0.1:{port}' if arg == SOURCE else arg for arg in args]
        finally:
            if server:
                server.kill()
                server.wait()
            if port:
                with suppress(ValueError):
                    adb('forward', '--remove', 'tcp:'+port)
            with suppress(ValueError):
                adb('shell', 'rm', '-f', jar)
