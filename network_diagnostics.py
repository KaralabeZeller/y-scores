"""On-demand measurements. Targets and interface names come from the OS."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import time

_IP = '/usr/sbin/ip'
_IW = '/usr/sbin/iw'
_speed = threading.Lock()
_monitor = threading.Lock()
_last = 0
_cache = {}


def run(*args, payload=None, timeout=4):
    result = subprocess.run(args, input=payload, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            timeout=timeout, env=dict(os.environ, LC_ALL='C'))
    if result.returncode and not (args[0] == 'ping' and result.returncode == 1):
        raise ValueError('Measurement unavailable')
    return result.stdout.decode('utf8', 'replace')


def routes():
    rows = json.loads(run(_IP, '-j', '-4', 'route', 'show', 'default'))
    return {r['dev']: r['gateway'] for r in sorted(rows, key=lambda x: x.get('metric', 0))
            if r.get('gateway') and re.fullmatch(r'(?:wl|en|eth)[\w.-]+', r['dev'])}


def ping_stats(output):
    counts = re.search(r'(\d+) packets transmitted, (\d+) received', output)
    if not counts or not int(counts[1]):
        return {}
    result = dict(loss=round(100*(1-int(counts[2])/int(counts[1]))), samples=int(counts[1]))
    latency = re.search(r'= [\d.]+/([\d.]+)/[\d.]+/([\d.]+) ms', output)
    if latency:
        result.update(ms=round(float(latency[1]), 2), jitter=round(float(latency[2]), 2))
    return result


def radio(name, gateway):
    row = dict(name=name, usb=any(re.fullmatch(r'usb\d+', part)
                                  for part in Path('/sys/class/net', name).resolve().parts))
    try:
        info = run(_IW, 'dev', name, 'info')
        row['ap'] = 'type AP' in info
        ssid = re.search(r'^\s*ssid (.+)$',info,re.M)
        row['ssid'] = ssid[1] if ssid else ''
        addr = json.loads(run(_IP,'-j','-4','addr','show',name))
        row['ip'] = next((a['local'] for a in addr[0]['addr_info']), '')
        stations = run(_IW, 'dev', name, 'station', 'dump')
        clients = re.findall(r'^Station (\S+)', stations, re.M)
        row['clients'] = len(clients)
        target = gateway
        if row['ap']:
            peers = json.loads(run(_IP,'-j','-4','neigh','show','dev',name))
            addresses = {p.get('lladdr'):p['dst'] for p in peers}
            # Prefer the active publisher over an admin phone on the same AP.
            sockets = run('ss','-Hnt4','state','established','sport = :1935')
            chosen = next((c for c in clients if addresses.get(c) and addresses[c]+':' in sockets),
                          next((c for c in clients if c in addresses), None))
            target = addresses.get(chosen)
            if chosen:
                stations = stations.split('Station '+chosen,1)[1].split('Station ',1)[0]
        for key, pattern in [('signal',r'signal:\s*(-?\d+)'),('rx',r'rx bitrate:\s*([\d.]+)'),
                             ('tx',r'tx bitrate:\s*([\d.]+)')]:
            match = re.search(pattern,stations)
            if match: row[key]=float(match[1])
        if target:
            row['target']=target
            row.update(ping_stats(run('ping','-4','-n','-I',name,'-c','5','-i','0.25','-W','1',target)))
    except (ValueError, OSError, subprocess.SubprocessError, IndexError, KeyError):
        row['unavailable']=True
    return row


def monitor():
    global _last, _cache
    with _monitor:
        if _cache and time.monotonic()-_last < 4: return _cache
        links = routes()
        names = sorted(p.parent.name for p in Path('/sys/class/net').glob('*/wireless'))[:4]
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(lambda name: radio(name,links.get(name)),names))
        _cache = dict(radios=rows, uplinks=list(links), at=time.time())
        _last = time.monotonic()
        return _cache


def speed(name):
    if not _speed.acquire(blocking=False):
        raise ValueError('A test is already running')
    try:
        if not isinstance(name,str) or name not in routes(): raise ValueError('Select a connected uplink')
        result = {}
        for direction,size in [('down',4000000),('up',2000000)]:
            download = direction == 'down'
            path = '__down?bytes='+str(size) if download else '__up'
            options = [] if download else ['--data-binary','@-']
            stats = '%{size_download} %{speed_download}' if download else '%{size_upload} %{speed_upload}'
            try:
                raw = run('curl','-q','-4','-fsS','--noproxy','*','--interface','if!'+name,
                          '--max-time','18','--connect-timeout','5','-o','/dev/null','-w',stats,
                          *options,'https://speed.cloudflare.com/'+path,
                          payload=None if download else bytes(size),timeout=20)
                count,rate=map(float,raw.split())
                if count == size: result[direction]=round(rate*8/1e6,2)
            except (OSError,ValueError,subprocess.SubprocessError):
                continue
        if not result: raise ValueError('Speed test failed. Check internet access and try again.')
        return result
    finally:
        _speed.release()
