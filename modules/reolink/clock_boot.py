"""Use camera time offline at boot, then follow successful network syncs."""
import json
import socket
import time
from datetime import datetime
from pathlib import Path

HISTORY = Path('/run/y-scores-reolink-clock/events.jsonl')
SYNC_THRESHOLD = 2


def record(source, stamp):
    try:
        with HISTORY.open('a') as out:
            out.write(json.dumps([source, stamp]) + '\n')
    except OSError as exc:
        print('Unable to save clock history:', exc, flush=True)


def request(action):
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(20)
        client.connect('/run/y-scores-reolink/control.sock')
        client.sendall(json.dumps({'action': action}).encode() + b'\n')
        with client.makefile('rb') as stream:
            size = int.from_bytes(stream.read(4), 'big')
            if not 0 < size <= 4096:
                raise ValueError('Camera unavailable')
            return json.loads(stream.read(size))


def synced():
    try:
        return Path('/run/systemd/timesync/synchronized').stat().st_mtime_ns
    except FileNotFoundError:
        return None


def compare(*, network_required=False):
    before = time.time()
    started = time.monotonic()
    data = request('clock')
    elapsed = time.monotonic() - started
    if elapsed > 4 or abs(time.time() - before - elapsed) > 1:
        return None  # Retry a slow read or a wall-clock jump during the request.
    if not isinstance(data, dict) or not data.get('camera'):
        return None
    camera = datetime.strptime(data['camera'], '%Y-%m-%d %H:%M:%S')
    delta = data.get('difference')
    if type(delta) is not int:
        return None
    if abs(delta) < SYNC_THRESHOLD:
        return 'Clocks within one second'
    if synced():
        result = request('syncClock')
        if isinstance(result, dict) and type(result.get('difference')) is int and abs(result['difference']) < SYNC_THRESHOLD:
            if result.get('applied'):
                record('Pi', result['applied'])
            return 'Camera synchronized from Pi'
        return 'Camera update unverified, recheck after next network sync'
    # Reject reset dates. Never change NTP configuration or the monotonic clock.
    if network_required or camera.year < 2025 or camera.year > 2099 or synced():
        return None
    time.clock_settime(time.CLOCK_REALTIME, camera.timestamp())
    record('Reolink', data['camera'])
    return 'Pi synchronized from camera'


def check_update(previous):
    marker = synced()
    # Never fall back to camera time again if timesyncd restarts.
    if marker == previous or (marker is None and previous is not INITIAL):
        return previous
    status = compare(network_required=marker is not None)
    if not status:
        return previous
    print(status, flush=True)
    return marker


INITIAL = object()


if __name__ == '__main__':
    previous = INITIAL
    while True:
        try:
            previous = check_update(previous)
        except (OSError, ValueError, OverflowError):
            pass
        time.sleep(10)
