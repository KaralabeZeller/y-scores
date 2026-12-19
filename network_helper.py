"""Optional root helper. Fixed NetworkManager operations; never runs browser commands.

Requires Linux, NetworkManager checkpoint support, busctl and nmcli. Install only
after validating AP/client transitions on the supported Pi OS and radio.
"""
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import socket
import socketserver
import struct
import subprocess
import threading
import time
from uuid import uuid4
from device_identity import protected_write

# Exclude easily confused glyphs; use a cryptographic source, never a shared default.
RECOVERY_PASSWORD_ALPHABET = 'ACDEFGHJKMNPQRTUVWX34679'

def recovery_password():
    value = ''.join(secrets.choice(RECOVERY_PASSWORD_ALPHABET) for _ in range(10))
    return value[:5] + '-' + value[5:]


class NetworkManager:
    def __init__(self, interface='wlan0', directory='/etc/NetworkManager/system-connections', country=None, admin_port=8080):
        if not re.fullmatch(r'[a-zA-Z0-9_-]{1,16}', interface): raise ValueError('Invalid fixed Wi-Fi interface')
        self.interface = interface
        self.table = 'y_scores_shared' if interface == 'ysap0' else 'y_scores_recovery'
        self.camera = False
        self.share_internet = False
        self.applied_policy = None
        self.directory = Path(directory)
        if not country or not re.fullmatch(r'[A-Z]{2}', country) or country == '00':
            raise ValueError('Configure a valid Wi-Fi regulatory country before enabling recovery')
        if type(admin_port) is not int or not 1 <= admin_port <= 65535: raise ValueError('Invalid fixed admin port')
        self.country, self.admin_port = country, admin_port
    def command(self, *args):
        result = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True,
                                text=True, timeout=40, env={'PATH': '/usr/sbin:/usr/bin:/sbin:/bin', 'LC_ALL': 'C'})
        if result.returncode: raise ValueError('NetworkManager operation failed; previous network remains recoverable')
        return result.stdout.strip()
    def nm(self, *args): return self.command('/usr/bin/nmcli', '--wait', '30', *args)
    def usb_radio(self):
        for path in sorted(Path('/sys/class/net').glob('*')):
            if (path.name != self.interface and (path / 'wireless').exists()
                    and any(re.fullmatch('usb[0-9]+', part) for part in path.resolve().parts)):
                return NetworkManager(path.name, self.directory, self.country, self.admin_port)
        return None

    def uplinks(self):
        usb = self.usb_radio()
        devices = self.nm('-t', '-f', 'DEVICE,TYPE,STATE', 'device').splitlines()
        return dict(usb=usb.interface if usb else '',
                    usbConnected=bool(usb and usb.interface + ':wifi:connected' in devices),
                    ethernet=any(row.endswith(':ethernet:connected') for row in devices))

    def station_channel(self):
        info = self.command('/usr/sbin/iw', 'dev', self.interface, 'info')
        match = re.search(r'^\s*channel (\d+) \((\d+) MHz\)', info, re.M)
        if not match or 'type managed' not in info:
            return None
        addresses = self.nm('-g', 'IP4.ADDRESS', 'device', 'show', self.interface)
        if not addresses:
            return None
        if any(ipaddress.ip_interface(a).network.overlaps(ipaddress.ip_network('192.168.4.0/24'))
               for a in addresses.splitlines()):
            raise ValueError('Hotspot subnet overlaps home Wi-Fi')
        channel, freq = map(int, match.groups())
        if not (2412 <= freq <= 2484 or 5000 <= freq < 5900):
            raise ValueError('Unsupported band')
        return ('bg' if freq < 3000 else 'a', channel)

    def shared_radio(self):
        radio = NetworkManager('ysap0', self.directory, self.country, self.admin_port)
        radio.camera = True
        return radio

    def create_shared(self):
        if Path('/sys/class/net/ysap0').exists():
            raise ValueError('Virtual interface already exists')
        self.command('/usr/sbin/iw', 'dev', self.interface, 'interface', 'add', 'ysap0', 'type', '__ap')

    def remove_shared(self):
        if Path('/sys/class/net/ysap0').exists():
            self.command('/usr/sbin/iw', 'dev', 'ysap0', 'del')

    def checkpoint(self, single=False):
        devices = ['0']
        if single:
            path = self.nm('-g', 'GENERAL.DBUS-PATH', 'device', 'show', self.interface)
            if not re.fullmatch(r'/org/freedesktop/NetworkManager/Devices/[0-9]+', path):
                raise ValueError('USB Wi-Fi unavailable')
            devices = ['1', path]
        value = self.command('/usr/bin/busctl', 'call', 'org.freedesktop.NetworkManager',
                             '/org/freedesktop/NetworkManager', 'org.freedesktop.NetworkManager',
                             'CheckpointCreate', 'aouu', *devices, '120', '0')
        found = re.fullmatch(r'o "(/org/freedesktop/NetworkManager/Checkpoint/[0-9]+)"', value)
        if not found: raise ValueError('NetworkManager checkpoint support required')
        return found[1]
    def checkpoint_action(self, path, method):
        if not re.fullmatch(r'/org/freedesktop/NetworkManager/Checkpoint/[0-9]+', path): raise ValueError('Invalid checkpoint')
        return self.command('/usr/bin/busctl', 'call', 'org.freedesktop.NetworkManager',
                            '/org/freedesktop/NetworkManager', 'org.freedesktop.NetworkManager', method, 'o', path)
    def rollback(self, checkpoint): self.checkpoint_action(checkpoint, 'CheckpointRollback')
    def commit(self, checkpoint): self.checkpoint_action(checkpoint, 'CheckpointDestroy')
    def connected(self):
        rows = self.nm('-t', '-f', 'TYPE,STATE', 'device', 'status').splitlines()
        # Connectivity is local link state. A cloud outage never triggers the AP.
        return 'ethernet:connected' in rows or ('wifi:connected' in rows and not self.hotspot_active())
    def candidate_ready(self, profile):
        return (self.nm('-g', 'GENERAL.CON-UUID', 'device', 'show', self.interface) == profile and
                bool(self.nm('-g', 'IP4.ADDRESS', 'device', 'show', self.interface)))
    def internet_uplinks(self):
        routes = json.loads(self.command('/usr/sbin/ip', '-j', '-4', 'route', 'show', 'default'))
        return tuple(sorted({r['dev'] for r in routes if r.get('gateway')
                             and re.fullmatch(r'(?:wl|en|eth)[\w.-]{1,13}', r.get('dev', ''))
                             and r['dev'] != self.interface}))

    def internet_rules(self, uplinks):
        if not uplinks:
            return '', ''
        # NetworkManager's ipv4.method=shared supplies DHCP, DNS and masquerading.
        # Permit client-initiated IPv4 traffic only via physical default uplinks.
        names = '{ ' + ', '.join(f'"{name}"' for name in uplinks) + ' }'
        ap = f'iifname "{self.interface}"'
        dns = ''.join(f'  {ap} ip saddr 192.168.4.0/24 ip daddr 192.168.4.1 {proto} dport 53 accept\n'
                      for proto in ('udp', 'tcp'))
        forward = (
            f'  {ap} ip daddr {{ 0.0.0.0/8, 10.0.0.0/8, 100.64.0.0/10, 127.0.0.0/8, '
            '169.254.0.0/16, 172.16.0.0/12, 192.0.0.0/24, 192.168.0.0/16, 198.18.0.0/15, '
            '224.0.0.0/4, 240.0.0.0/4 } drop\n'
            f'  {ap} oifname {names} ip saddr 192.168.4.0/24 ct state new,established,related accept\n'
            f'  iifname {names} oifname "{self.interface}" ip daddr 192.168.4.0/24 ct state established,related accept\n')
        return dns, forward

    def isolation(self, enabled):
        # A dedicated table touches only the recovery Wi-Fi interface. Do not
        # flush host rules or rely on NM's shared-network NAT to isolate clients.
        exists = self.isolation_active()
        if not enabled:
            if exists: self.command('/usr/sbin/nft', 'delete', 'table', 'inet', self.table)
            self.applied_policy = None
            return
        uplinks = ()
        if self.camera and self.share_internet:
            try: uplinks = self.internet_uplinks()
            except (OSError, ValueError, subprocess.SubprocessError): pass
        policy = (self.camera, uplinks)
        if exists and self.applied_policy == policy: return
        dns, forward = self.internet_rules(uplinks)
        camera_rule = (f'  iifname "{self.interface}" ip daddr 192.168.4.1 icmp type echo-reply ct state established accept\n'
                       f'  iifname "{self.interface}" ip daddr 192.168.4.1 tcp dport 1935 accept\n'
                       if self.camera else '')
        rules = (f'delete table inet {self.table}\n' if exists else '') + (f'table inet {self.table} {{\n'
                 ' chain input { type filter hook input priority -10; policy accept;\n'
                 f'  iifname "{self.interface}" udp dport 67 accept\n'
                 f'  iifname "{self.interface}" udp sport 67 udp dport 68 accept\n'
                 f'  iifname "{self.interface}" meta nfproto ipv4 fib daddr type local tcp dport {self.admin_port} accept\n'
                 f'{camera_rule}{dns}  iifname "{self.interface}" drop\n }}\n'
                 ' chain forward { type filter hook forward priority -10; policy accept;\n'
                 f'{forward}'
                 f'  iifname "{self.interface}" drop\n  oifname "{self.interface}" drop\n }}\n}}\n')
        result = subprocess.run(['/usr/sbin/nft', '-f', '-'], input=rules, text=True, capture_output=True, timeout=5)
        if result.returncode: raise ValueError('Recovery firewall could not be installed; hotspot was not opened')
        self.applied_policy = policy
    def isolation_active(self):
        return subprocess.run(['/usr/sbin/nft', 'list', 'table', 'inet', self.table],
                              capture_output=True, timeout=5).returncode == 0
    def hotspot_active(self):
        return self.nm('-g', 'GENERAL.CONNECTION', 'device', 'show', self.interface) == 'Y-Scores recovery'
    def scan(self):
        rows = self.nm('--escape', 'no', '-t', '-f', 'SSID', 'device', 'wifi', 'list', 'ifname', self.interface).splitlines()
        return sorted(set(row for row in rows if row and len(row.encode()) <= 32))[:100]
    @staticmethod
    def text(value, label, limit):
        if not isinstance(value, str) or not value or len(value.encode('utf-8')) > limit or any(ord(c) < 32 or c == '\\' for c in value):
            raise ValueError('Invalid ' + label)
        return value
    def profile(self, ssid, password, hidden=False, hotspot=False, channel=None):
        ssid = self.text(ssid, 'SSID', 32)
        password = self.text(password, 'Wi-Fi password', 63)
        if len(password) < 8: raise ValueError('WPA password must have 8 to 63 characters')
        if type(hidden) is not bool: raise ValueError('Invalid hidden network setting')
        if hotspot:
            self.command('/usr/sbin/iw', 'reg', 'set', self.country)
            if 'country ' + self.country + ':' not in self.command('/usr/sbin/iw', 'reg', 'get'):
                raise ValueError('Wi-Fi regulatory country was not accepted; hotspot was not opened')
        identifier = str(uuid4())
        # Create a separate profile. Existing profiles are never overwritten/deleted.
        path = self.directory / ('y-scores-' + identifier + '.nmconnection')
        content = ('[connection]\nid=' + ('Y-Scores recovery' if hotspot else 'Y-Scores Wi-Fi ' + identifier[:8]) +
                   '\nuuid=' + identifier + '\ntype=wifi\ninterface-name=' + self.interface +
                   '\nautoconnect=' + ('false' if hotspot else 'true') +
                   '\n[wifi]\nssid=' + ''.join(str(byte)+';' for byte in ssid.encode('utf-8')) + '\nmode=' + ('ap' if hotspot else 'infrastructure') +
                   (f'\nband={channel[0]}\nchannel={channel[1]}' if channel else '') +
                   '\nhidden=' + str(hidden).lower() + '\n[wifi-security]\nkey-mgmt=wpa-psk\npsk=' + password.replace(' ', '\\s') +
                   '\n[ipv4]\nmethod=' + ('shared\naddress1=192.168.4.1/24' if hotspot else 'auto') +
                   '\n[ipv6]\nmethod=disabled\n')
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as output:
            output.write(content); output.flush(); os.fsync(output.fileno())
        self.nm('connection', 'load', str(path))
        return identifier
    def activate(self, identifier):
        self.nm('connection', 'up', 'uuid', identifier, 'ifname', self.interface)
    def deactivate(self, identifier): self.nm('connection', 'down', 'uuid', identifier)
    def delete_trial(self, identifier): self.nm('connection', 'delete', 'uuid', identifier)
    def retry_saved(self):
        # "device connect" can reactivate the AP even with autoconnect=false.
        # Resume normal profile selection after deactivating the hotspot.
        self.nm('device', 'set', self.interface, 'autoconnect', 'yes')


class Recovery:
    def __init__(self, backend, path, clock=time.monotonic):
        self.backend, self.path, self.clock = backend, Path(path), clock
        self.lock = threading.RLock()
        self.operation_lock = threading.Lock()
        self.wake = threading.Event()
        self.shared_deadline = None
        if self.path.exists():
            self.data = json.loads(self.path.read_text())
            if self.data.get('schemaVersion') != 1: raise ValueError('Unsupported network state version')
        else:
            self.data = dict(schemaVersion=1, ssid='Y-Scores-Setup-' + secrets.token_hex(2).upper(),
                             password=recovery_password(), hotspotProfile=None)
            protected_write(self.path, self.data)
        legacy = ('dedicated' if self.data['camera'] else 'auto') if 'camera' in self.data else 'hardware'
        self.preference = self.data.get('mode', legacy)
        self.backend.share_internet = self.data.get('shareInternet') is True
        self.shared = None
        self.shared_channel = None
        self.notice = ''
        if self.data.get('sharedCreated'):
            self.stop_shared()
        self.links = {}
        self.usb_busy = False
        self.usb_error = ''
        self.state, self.pending, self.error = 'CHECKING', None, ''
        self.no_network_since = self.clock()
        self.hotspot_since = None
        # A helper restart must clean up interrupted trials (including reboot,
        # when NetworkManager's in-memory checkpoint no longer exists).
        trial = self.data.pop('trialProfile', None)
        checkpoint = self.data.pop('checkpoint', None)
        previous_isolation = self.data.pop('previousIsolation', False)
        # Keep restrictive rules during cleanup. A checkpoint can independently
        # restore the AP if this process dies anywhere before confirmation.
        if checkpoint or self.backend.hotspot_active(): self.backend.isolation(True)
        if checkpoint:
            try: self.backend.rollback(checkpoint)
            except ValueError: pass
        if trial:
            try: self.backend.delete_trial(trial)
            except ValueError: pass
        self.target = self.resolve_mode(self.preference)
        self.mode = 'dedicated' if self.target == 'dedicated' else 'auto'
        self.release_ap = False
        self.backend.camera = self.mode == 'dedicated'
        self.backend.isolation(bool(previous_isolation) or self.backend.hotspot_active())
        if self.backend.hotspot_active():
            self.state='RECOVERY_HOTSPOT'; self.hotspot_since=self.clock()
            self.release_ap = self.target != 'dedicated' and self.data.get('lastDedicated', False)
        protected_write(self.path, self.data)
    def resolve_mode(self, preference):
        if preference == 'hardware':
            return 'dedicated' if self.backend.usb_radio() else 'shared'
        return preference

    def status(self):
        with self.lock:
            radio = self.shared or self.backend
            policy = radio.applied_policy
            value = dict(available=True, state=self.state, error=self.error, confirmationRequired=bool(self.pending),
                         shareInternet=self.backend.share_internet,
                         sharingUplinks=list(policy[1]) if self.mode != 'auto' and isinstance(policy, tuple) else [],
                         camera=self.mode != 'auto', mode=self.preference, effectiveMode=self.mode, targetMode=self.target, notice=self.notice,
                         channel=self.shared_channel[1] if self.shared_channel else None, links=self.links, usbBusy=self.usb_busy, usbError=self.usb_error,
                         recoverySsid=self.data['ssid'], recoveryPassword=self.data['password'],
                         recoveryUrl='http://192.168.4.1:'+str(self.backend.admin_port)+'/')
            return value
    def stop_shared(self):
        if self.data.get('sharedCreated'):
            self.backend.remove_shared()
            (self.shared or self.backend.shared_radio()).isolation(False)
            self.data.pop('sharedCreated')
            protected_write(self.path, self.data)
        self.shared = self.shared_channel = None
        self.shared_deadline = None

    def start_shared(self, channel):
        radio = self.backend.shared_radio()
        radio.share_internet = self.backend.share_internet
        profile = self.data.get('sharedProfile')
        if not profile:
            profile = radio.profile(self.data['ssid'], self.data['password'], hotspot=True, channel=channel)
            self.data['sharedProfile'] = profile
            protected_write(self.path, self.data)
        else:
            radio.nm('connection', 'modify', 'uuid', profile, '802-11-wireless.band', channel[0],
                     '802-11-wireless.channel', str(channel[1]))
        # The station must be free of any recovery checkpoint rules.
        self.backend.isolation(False)
        self.backend.create_shared()
        self.data['sharedCreated'] = True
        protected_write(self.path, self.data)
        self.shared = radio
        radio.isolation(True)
        radio.nm('device', 'set', radio.interface, 'managed', 'yes', 'autoconnect', 'no')
        radio.activate(profile)
        if not radio.candidate_ready(profile):
            raise ValueError('Concurrent Wi-Fi unavailable')
        self.shared_channel = channel
        # brcmfmac may briefly drop the station and renew DHCP when adding an AP.
        self.shared_deadline = self.clock() + 25

    def tick_shared(self):
        channel = self.backend.station_channel()
        if self.shared_deadline is not None and channel != self.shared_channel:
            if self.clock() >= self.shared_deadline:
                raise ValueError('Wi-Fi did not reconnect on the hotspot channel')
            self.state = 'CHECKING'
            return True
        if not channel:
            self.stop_shared()
            if self.mode == 'shared':
                self.notice = 'wifiLost'
                self.state = 'CHECKING'
            self.mode = 'auto'
            return False
        self.no_network_since = self.clock()
        if channel != self.shared_channel or not self.shared.candidate_ready(self.data['sharedProfile']):
            self.stop_shared()
            self.start_shared(channel)
            if self.backend.station_channel() != channel:
                self.state = 'CHECKING'
                return True
        else:
            self.shared.isolation(True)
        self.shared_deadline = None
        self.mode = 'shared'
        self.notice = self.error = ''
        self.state = 'SHARED_HOTSPOT'
        return True

    def set_sharing(self, enabled):
        if type(enabled) is not bool: raise ValueError('Invalid internet sharing setting')
        with self.operation_lock, self.lock:
            if self.pending or self.usb_busy or self.state == 'CONNECTING':
                raise ValueError('Network change pending')
            radio = self.shared or self.backend
            active = bool(self.shared) or (self.backend.camera and self.backend.hotspot_active())
            previous = self.backend.share_internet
            radio.share_internet = enabled
            updated = dict(self.data, shareInternet=enabled)
            try:
                if active: radio.isolation(True)
                protected_write(self.path, updated)
            except Exception:
                radio.share_internet = previous
                if active: radio.isolation(True)
                raise
            self.data = updated
            self.backend.share_internet = enabled
        return {'ok': True}

    def camera_mode(self, enabled):
        if type(enabled) is not bool: raise ValueError('Invalid camera mode')
        return self.set_mode('dedicated' if enabled else 'auto')

    def set_mode(self, mode):
        if mode not in ('hardware', 'auto', 'shared', 'dedicated'):
            raise ValueError('Invalid hotspot mode')
        with self.operation_lock, self.lock:
            if self.pending or self.usb_busy or self.state == 'CONNECTING':
                raise ValueError('Network change pending')
            target = self.resolve_mode(mode)
            if self.shared and target != 'shared':
                self.stop_shared()
            self.data.update(mode=mode, camera=target == 'dedicated')
            protected_write(self.path, self.data)
            self.preference, self.target = mode, target
            self.mode = 'shared' if self.shared else 'dedicated' if target == 'dedicated' else 'auto'
            self.backend.camera = self.mode == 'dedicated'
            self.error = self.notice = ''
            self.no_network_since = self.clock()
            self.release_ap = target != 'dedicated' and self.backend.hotspot_active()
            if self.release_ap:
                self.backend.isolation(True)
            self.wake.set()
        return {'ok': True}

    def connect_usb(self, ssid, password, hidden=False):
        radio = self.backend.usb_radio()
        if not radio: raise ValueError('No USB Wi-Fi radio')
        radio.text(ssid, 'SSID', 32)
        radio.text(password, 'Wi-Fi password', 63)
        with self.lock:
            if self.usb_busy or self.pending or self.state == 'CONNECTING':
                raise ValueError('Network change pending')
            self.usb_busy = True
            self.usb_error = ''
        threading.Thread(target=self._usb_trial, args=(radio, ssid, password, hidden), daemon=True).start()
        return {'ok': True}

    def _usb_trial(self, radio, ssid, password, hidden):
        try:
            with self.operation_lock:
                checkpoint = radio.checkpoint(single=True)
                profile = None
                try:
                    profile = radio.profile(ssid, password, hidden)
                    radio.activate(profile)
                    if not radio.candidate_ready(profile): raise ValueError('USB Wi-Fi did not get IPv4')
                    radio.commit(checkpoint)
                except Exception:
                    try: radio.rollback(checkpoint)
                    finally:
                        if profile: radio.delete_trial(profile)
                    raise
        except Exception:
            self.usb_error = 'USB Wi-Fi failed. Check adapter, network and password.'
        finally:
            self.usb_busy = False

    def connect(self, ssid, password, hidden=False):
        if self.mode != 'auto' or self.usb_busy:
            raise ValueError('Turn off camera hotspot or finish USB setup first')
        # Validate before acquiring a checkpoint/changing any interface.
        self.backend.text(ssid, 'SSID', 32)
        self.backend.text(password, 'Wi-Fi password', 63)
        if len(password) < 8 or type(hidden) is not bool: raise ValueError('Invalid Wi-Fi settings')
        with self.lock:
            if self.mode != 'auto' or self.usb_busy or self.pending or self.state == 'CONNECTING': raise ValueError('A network change is already running')
            self.state = 'CONNECTING'; self.error = ''
        threading.Thread(target=self._connect, args=(ssid, password, hidden), daemon=True).start()
        return self.status()
    def _connect(self, ssid, password, hidden):
        try: self._connect_locked(ssid,password,hidden)
        except Exception:
            with self.lock:
                self.state='RECOVERING'; self.error='Install or network operation in progress; try again later'
    def _connect_locked(self, ssid, password, hidden):
        checkpoint = profile = None
        with self.operation_lock:
            previous_isolation=self.backend.isolation_active() or self.backend.hotspot_active()
            try:
                self.data['previousIsolation']=previous_isolation; protected_write(self.path,self.data)
                self.backend.isolation(True)
                checkpoint = self.backend.checkpoint()
                deadline=self.clock()+110
                self.data['checkpoint'] = checkpoint; protected_write(self.path, self.data)
                profile = self.backend.profile(ssid, password, hidden)
                self.data['trialProfile'] = profile; protected_write(self.path, self.data)
                if self.backend.hotspot_active():
                    self.backend.deactivate(self.data['hotspotProfile'])
                self.backend.activate(profile)
                if not self.backend.candidate_ready(profile): raise ValueError('Wi-Fi address not ready')
                with self.lock:
                    self.pending = dict(checkpoint=checkpoint, profile=profile, previousIsolation=previous_isolation,
                                        deadline=min(self.clock()+75,deadline))
                    self.state = 'AWAITING_CONFIRMATION'
            except Exception:
                if checkpoint:
                    try:
                        self.backend.isolation(True)
                        self.backend.rollback(checkpoint)
                    except Exception: pass
                if profile:
                    try: self.backend.delete_trial(profile)
                    except Exception: pass
                self._restore_isolation(previous_isolation)
                with self.lock:
                    self.state = 'RECOVERING'; self.error = 'Connection failed; restoring the previous network'
                self._clear_trial()
    def _clear_trial(self):
        self.data.pop('checkpoint', None); self.data.pop('trialProfile', None); self.data.pop('previousIsolation',None)
        protected_write(self.path, self.data)
    def _restore_isolation(self, previous):
        self.backend.isolation(bool(previous) or self.backend.hotspot_active())
    def authenticated_activity(self):
        # Only a PIN+CSRF-validated local mutation calls this. Polling/status,
        # scans and unauthenticated network clients never renew the AP lease.
        with self.lock:
            if self.hotspot_since is not None: self.hotspot_since=self.clock()
    def confirm(self):
        with self.operation_lock, self.lock:
            if not self.pending or self.clock() >= self.pending['deadline']: raise ValueError('Network confirmation expired')
            if not self.backend.candidate_ready(self.pending['profile']): raise ValueError('Wi-Fi connection is not ready')
            self.backend.commit(self.pending['checkpoint'])
            self.pending = None; self.state = 'CONNECTED'; self.error = ''; self.hotspot_since = None
            self.notice = ''
            self.wake.set()
            self._clear_trial()
            # If firewall cleanup fails, keep the confirmed profile and retry
            # removal on the next station tick; never delete a committed trial.
            self.backend.isolation(False)
            return self.status()
    def hotspot(self):
        if not self.backend.camera and self.data.pop('lastDedicated', False):
            protected_write(self.path, self.data)
        if not self.data['hotspotProfile']:
            self.data['hotspotProfile'] = self.backend.profile(self.data['ssid'], self.data['password'], hotspot=True)
            protected_write(self.path, self.data)
        self.backend.isolation(True)
        self.backend.activate(self.data['hotspotProfile'])
        self.state = 'CAMERA_HOTSPOT' if self.backend.camera else 'RECOVERY_HOTSPOT'
        self.hotspot_since = self.clock()
    def tick(self):
        if not self.operation_lock.acquire(blocking=False): return
        try:
            with self.lock:
                self.links = self.backend.uplinks()
                if (self.target == 'shared' and not self.pending and self.state != 'CONNECTING'
                        and not self.backend.hotspot_active() and self.notice != 'sharedFailed'):
                    try:
                        if self.tick_shared():
                            return
                    except (ValueError, OSError, subprocess.SubprocessError):
                        self.stop_shared()
                        self.notice = 'sharedFailed'
                        self.mode = 'auto'
                        self.state = 'CHECKING'
                if self.backend.camera:
                    if not self.backend.hotspot_active():
                        try:
                            self.hotspot()
                        except Exception:
                            if not self.backend.hotspot_active(): self.backend.isolation(False)
                            raise
                    self.backend.isolation(True)
                    if not self.data.get('lastDedicated'):
                        self.data['lastDedicated'] = True
                        protected_write(self.path, self.data)
                    self.state = 'CAMERA_HOTSPOT'
                    self.error = ''
                    return
                if self.pending:
                    if self.clock() < self.pending['deadline']: return
                    pending = self.pending; self.pending = None
                    try:
                        self.backend.isolation(True)
                        self.backend.rollback(pending['checkpoint'])
                    except ValueError: pass  # NM may already have auto-rolled back.
                    self._restore_isolation(pending['previousIsolation'])
                    self.backend.delete_trial(pending['profile']); self._clear_trial()
                    self.state = 'RECOVERING'; self.error = 'New network was not confirmed; previous connection restored'
                if self.backend.hotspot_active():
                    self.backend.isolation(True)
                    self.state = 'RECOVERY_HOTSPOT'
                    if self.hotspot_since is None: self.hotspot_since = self.clock()
                    if self.release_ap or self.clock() - self.hotspot_since >= 900:
                        self.backend.deactivate(self.data['hotspotProfile'])
                        self.release_ap = False
                        self.backend.isolation(False)
                        try: self.backend.retry_saved()
                        except ValueError: pass
                        self.no_network_since = self.clock(); self.hotspot_since = None; self.state = 'CHECKING'
                elif self.backend.connected():
                    self.backend.isolation(False)
                    self.state = 'CONNECTED'; self.no_network_since = self.clock(); self.hotspot_since = None
                elif self.clock() - self.no_network_since >= 90: self.hotspot()
        finally: self.operation_lock.release()


class OperationLock:
    """Same advisory lock as the trusted installer/rollback, plus thread exclusion."""
    def __init__(self, path='/run/lock/y-scores-install.lock'):
        import fcntl
        self.fcntl, self.path, self.thread_lock, self.fd = fcntl, path, threading.Lock(), None
    def acquire(self, blocking=True):
        if not self.thread_lock.acquire(blocking=blocking): return False
        try:
            self.fd=os.open(self.path,os.O_WRONLY|os.O_CREAT,0o600)
            self.fcntl.flock(self.fd,self.fcntl.LOCK_EX|self.fcntl.LOCK_NB)
            return True
        except OSError:
            if self.fd is not None: os.close(self.fd); self.fd=None
            self.thread_lock.release()
            return False
    def release(self):
        self.fcntl.flock(self.fd,self.fcntl.LOCK_UN); os.close(self.fd); self.fd=None
        self.thread_lock.release()
    def __enter__(self):
        if not self.acquire(): raise ValueError('An install or network operation is running')
        return self
    def __exit__(self,*_): self.release()


class RequestHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(5)
        # File mode plus peer UID: only the scoreboard service user can call it.
        _, uid, _ = struct.unpack('3i', self.request.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
        if uid not in (0, self.server.allowed_uid): return
        try:
            raw = self.rfile.readline(4097)
            if len(raw) > 4096 or not raw.endswith(b'\n'): raise ValueError('Invalid network request')
            request = json.loads(raw)
            action = request.pop('action')
            if action == 'status' and not request: result = self.server.recovery.status()
            elif action == 'authenticated-activity' and not request:
                self.server.recovery.authenticated_activity(); result={'ok':True}
            elif action == 'sharing' and set(request) == {'enabled'}:
                result = self.server.recovery.set_sharing(**request)
            elif action == 'camera' and set(request) == {'mode'}:
                result = self.server.recovery.set_mode(**request)
            elif action == 'camera' and set(request) == {'enabled'}:
                result = self.server.recovery.camera_mode(**request)
            elif action == 'usb' and not set(request) - {'ssid', 'password', 'hidden'}:
                result = self.server.recovery.connect_usb(**request)
            elif action == 'scan-usb' and not request:
                radio = self.server.recovery.backend.usb_radio()
                if not radio: raise ValueError('USB unavailable')
                result = dict(ssids=radio.scan())
            elif action == 'scan' and not request: result = dict(ssids=self.server.recovery.backend.scan())
            elif action == 'connect' and not set(request) - {'ssid', 'password', 'hidden'}:
                result = self.server.recovery.connect(**request)
            elif action == 'confirm' and not request: result = self.server.recovery.confirm()
            elif action == 'reopen' and not request:
                with self.server.recovery.operation_lock, self.server.recovery.lock:
                    if self.server.recovery.pending or self.server.recovery.mode != 'auto': raise ValueError('Network confirmation pending')
                    self.server.recovery.hotspot()
                result = self.server.recovery.status()
            else: raise ValueError('Unsupported network action')
        except (ValueError, TypeError, KeyError): result = dict(error='Network request failed; check local network status')
        except Exception: result = dict(error='Network helper unavailable')
        self.wfile.write(json.dumps(result).encode() + b'\n')


def main():
    if os.name != 'posix' or os.geteuid() != 0: raise SystemExit('Network helper requires Linux root service')
    import pwd
    account = pwd.getpwnam('yscores')
    if os.getegid()!=account.pw_gid: raise SystemExit('Run the root helper through its Group=yscores systemd unit')
    operation_lock=OperationLock()
    with operation_lock:
        recovery = Recovery(NetworkManager(os.environ.get('Y_SCORES_WIFI_INTERFACE', 'wlan0'),
                                           country=os.environ.get('Y_SCORES_WIFI_COUNTRY'),
                                           admin_port=int(os.environ.get('Y_SCORES_PORT', '8080'))),
                            '/var/lib/y-scores-network/network-state.json')
    recovery.operation_lock=operation_lock
    directory = Path('/run/y-scores-network'); directory.mkdir(mode=0o750, exist_ok=True)
    path = directory / 'control.sock'; path.unlink(missing_ok=True)
    class Server(socketserver.ThreadingUnixStreamServer): daemon_threads = True
    server = Server(str(path), RequestHandler); server.allowed_uid = account.pw_uid; server.recovery = recovery
    # PID1 creates root:yscores RuntimeDirectory, and this process's primary
    # group owns the new socket. No CAP_CHOWN is required or granted.
    os.chmod(path, 0o660)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    while True:
        try: recovery.tick()
        except Exception:
            with recovery.lock: recovery.error = 'Wi-Fi recovery failed. Check the Wi-Fi adapter and NetworkManager service.'
        recovery.wake.wait(5)
        recovery.wake.clear()


if __name__ == '__main__': main()
