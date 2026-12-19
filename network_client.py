"""Unprivileged bridge to the optional, separately installed network helper."""
import json
import socket
from pathlib import Path


class NetworkUnavailable(ValueError):
    def __init__(self, reason):
        super().__init__('Wi-Fi management is unavailable')
        self.reason = reason


class Network:
    def __init__(self, path='/run/y-scores-network/control.sock'):
        self.path = path
    def request(self, action, **values):
        if not hasattr(socket, 'AF_UNIX'): raise ValueError('Network setup requires the Raspberry Pi helper')
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(5)
            try: client.connect(self.path)
            except FileNotFoundError:
                installed = Path('/etc/systemd/system/y-scores-network.service').is_file()
                raise NetworkUnavailable('offline' if installed else 'missing') from None
            except PermissionError:
                raise NetworkUnavailable('permissions') from None
            except OSError:
                raise NetworkUnavailable('offline') from None
            client.sendall(json.dumps(dict(action=action, **values)).encode() + b'\n')
            data = bytearray()
            while b'\n' not in data:
                part = client.recv(4096)
                if not part: raise ValueError('Network helper disconnected')
                data.extend(part)
                if len(data) > 32768: raise ValueError('Network helper response too large')
            response = json.loads(data)
            # A status snapshot can include the last connection attempt's error.
            # Failed requests instead return only an error, without a snapshot.
            snapshot = (action == 'status' and response.get('available') is True
                        and bool(response.get('state')))
            if response.get('error') and not snapshot:
                raise ValueError(response['error'])
            return response
    def status(self):
        try: return self.request('status')
        except NetworkUnavailable as error:
            return dict(available=False, state='UNAVAILABLE', reason=error.reason, error=str(error))
        except (ValueError, OSError) as error: return dict(available=False, state='UNAVAILABLE', error=str(error))
