"""Send recordings over TLS to a Companion pinned by its one-time invitation."""
import base64
import hashlib
import http.client
import json
import re
import secrets
import ssl
import time


def addresses(local, external, port):
    if (type(port) is not int or not 1 <= port <= 65535 or not (local or external)
            or any(not isinstance(host,str) or (host and not re.fullmatch(
                r'[a-zA-Z0-9][a-zA-Z0-9.-]{0,252}',host)) for host in (local, external))):
        raise ValueError('Check the receiver addresses and port.')
    return dict(local=local, external=external, port=port)


def parse(code):
    try:
        if not isinstance(code,str) or not re.fullmatch(r'YS1\.[a-zA-Z0-9_-]{1,1200}',code):
            raise ValueError
        local, external, port, pin, secret = json.loads(base64.urlsafe_b64decode(code[4:]+'==='))
        if not re.fullmatch('[a-f0-9]{64}',pin) or not re.fullmatch('[a-zA-Z0-9_-]{32}',secret):
            raise ValueError
        return dict(addresses(local,external,port),pin=pin,token=secret)
    except (ValueError,TypeError):
        raise ValueError('Paste the complete invitation from the Companion.') from None


def connect(peer):
    # The invitation supplies the exact DER certificate fingerprint. Check it
    # before passing any token, device details or video to the connection.
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    mismatch = False
    for host in dict.fromkeys((peer['local'],peer['external'])):
        if not host:
            continue
        conn = http.client.HTTPSConnection(host,peer['port'],timeout=4,context=ctx)
        try:
            conn.connect()
            pin = hashlib.sha256(conn.sock.getpeercert(binary_form=True)).hexdigest()
            if secrets.compare_digest(pin,peer['pin']):
                conn.sock.settimeout(45)
                return conn, host
            mismatch = True
        except OSError:
            pass
        conn.close()
    if mismatch:
        raise ValueError('Receiver identity changed. Verify the PC and pair again.')
    raise ValueError('Receiver unreachable. Check the addresses, port forwarding and PC firewall.')


def request(peer,path,payload=b'',folder=None,limit=None,report=None):
    conn, host = connect(peer)
    try:
        meta = (folder/'metadata.json').read_bytes() if folder else b''
        size = (folder/'video.ts').stat().st_size if folder else len(payload)
        conn.putrequest('POST','/'+path)
        conn.putheader('Authorization','Bearer '+peer['token'])
        conn.putheader('X-Device',peer.get('device',''))
        conn.putheader('X-Metadata',str(len(meta)))
        conn.putheader('Content-Length',str(len(meta)+size))
        conn.endheaders()
        checksum = hashlib.sha256()
        if folder:
            conn.send(meta)
            rate = int(limit[:-1]) * (1024 if limit[-1].lower()=='k' else 1024**2)
            start = time.monotonic()
            report.update(target=host, phase='copy',size=size,done=0,speed=0,eta=None)
            with (folder/'video.ts').open('rb') as src:
                while block := src.read(min(128*1024,rate)):
                    if not folder.is_dir():
                        raise OSError('Local segment removed')
                    conn.send(block)
                    checksum.update(block)
                    done = src.tell()
                    time.sleep(max(0, done/rate - (time.monotonic()-start)))
                    speed = done/max(.001,time.monotonic()-start)
                    report.update(done=done,speed=speed,eta=(size-done)/speed)
            report.update(phase='check')
        else:
            conn.send(payload)
            checksum.update(payload)
        response = conn.getresponse()
        if response.status == 403:
            raise ValueError('Invitation expired or already used.' if path=='pair' else 'Access revoked. Pair again.')
        if response.status == 507:
            raise ValueError('Check free space and write permissions on the receiver.')
        if response.status != 200:
            raise ValueError('Receiver rejected this request. Check the recording and receiver version.')
        data = json.loads(response.read(4096))
        if not isinstance(data,dict):
            raise ValueError('Invalid receiver response.')
        if path in ('probe','part') and data.get('sha256') != checksum.hexdigest():
            raise ValueError('The uploaded data did not verify.')
        return dict(data,host=host)
    except (OSError,http.client.HTTPException):
        raise ValueError('Transfer interrupted. Check receiver connectivity and access.') from None
    finally:
        conn.close()


def pair(code,name):
    peer = parse(code)
    if not isinstance(name,str) or not name.strip() or len(name)>64 or not name.isprintable():
        raise ValueError('Enter a scoreboard name.')
    data = request(peer,'pair',name.strip().encode())
    if not re.fullmatch('[a-f0-9]{24}',str(data.get('device'))) or not re.fullmatch('[a-zA-Z0-9_-]{43}',str(data.get('token'))):
        raise ValueError('Invalid pairing response.')
    peer.update(device=data['device'],token=data['token'])
    return peer


def public(peer):
    return {key:peer[key] for key in ('local','external','port','device')} if peer else {}
