import base64
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from pairing import Registry


class PairingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.inbox = self.root/'inbox'
        self.inbox.mkdir()
        (self.root/'cert.pem').write_text('-----BEGIN CERTIFICATE-----\nYQ==\n-----END CERTIFICATE-----')
        self.reg = Registry(self.root,self.inbox)
        self.reg.local = '192.168.0.95'

    def invite(self):
        with patch('pairing.subprocess.run') as qr:
            qr.return_value.stdout = b'png'
            code = self.reg.invite('pc.example')['code']
        return json.loads(base64.urlsafe_b64decode(code[4:]+'==='))[-1]

    def test_expiry_replay_restart_and_individual_revocation(self):
        secret = self.invite()
        with patch('pairing.time.time',return_value=self.reg.pending[1]):
            with self.assertRaises(PermissionError):
                self.reg.enroll(secret,'A')
        a = self.reg.enroll(self.invite(),'A')
        with self.assertRaises(PermissionError):
            self.reg.enroll(secret,'A')
        new = self.invite()
        b = self.reg.enroll(new,'B')
        with self.assertRaises(PermissionError):
            self.reg.enroll(new,'B')
        self.reg.revoke(a['device'])
        restored = Registry(self.root,self.inbox)
        with self.assertRaises(PermissionError):
            restored.authorize(a['device'],a['token'])
        restored.authorize(b['device'],b['token'])
        self.assertNotIn(b['token'],self.reg.path.read_text())

    def test_progress_during_transfer_and_on_disconnect(self):
        peer = self.reg.enroll(self.invite(),'Court 1')
        meta = json.dumps(dict(session='20261215T010203Z-'+'b'*32,sequence=26,bytes=10)).encode()
        observed = []
        class Stream(io.BytesIO):
            def read(stream, size):
                observed.extend(self.reg.summary()['transfers'])
                return super().read(size)
        with self.assertRaises(ValueError):
            self.reg.receive(peer['device'],peer['token'],Stream(meta+b'123'),len(meta)+10,len(meta))
        self.assertEqual([x['received'] for x in observed],[0,3])
        self.assertEqual(observed[-1]['index'],26)
        self.assertEqual(observed[-1]['total'],10)
        self.assertEqual(self.reg.summary()['transfers'],[])

    def test_partial_upload_duplicate_and_separate_devices(self):
        meta = json.dumps(dict(session='20261215T010203Z-'+'b'*32,sequence=0,bytes=3)).encode()
        def send(peer,content):
            return self.reg.receive(peer['device'],peer['token'],io.BytesIO(meta+content),len(meta)+3,len(meta))
        a = self.reg.enroll(self.invite(),'A')
        with self.assertRaises(ValueError):
            send(a,b'12')
        self.assertFalse(list(self.inbox.iterdir()))
        self.assertEqual(send(a,b'123'),send(a,b'123'))
        with self.assertRaises(ValueError):
            send(a,b'456')
        send(self.reg.enroll(self.invite(),'B'),b'456')
        self.assertEqual(len(list(self.inbox.iterdir())),2)
