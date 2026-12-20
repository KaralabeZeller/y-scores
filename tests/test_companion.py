import base64
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import companion
import video_recorder as video


class CompanionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.peer = dict(local='192.168.1.5', external='home.example', port=22822,
                         pin=hashlib.sha256(b'cert').hexdigest(), device='a'*24, token='b'*43)

    def test_address_order_and_pin_before_secrets(self):
        with patch('companion.http.client.HTTPSConnection') as factory:
            conn = factory.return_value
            conn.sock.getpeercert.side_effect = [b'wrong',b'cert']
            self.assertEqual(companion.connect(self.peer)[1], 'home.example')
            self.assertEqual([call.args[0] for call in factory.call_args_list],
                             ['192.168.1.5','home.example'])
            conn.sock.getpeercert.side_effect = [b'wrong',b'wrong']
            with self.assertRaisesRegex(ValueError,'identity'):
                companion.request(self.peer,'check')
            conn.putheader.assert_not_called()

    def test_pairing_is_staged_and_credentials_are_not_in_admin_status(self):
        with patch.object(video,'RUNTIME',self.root), patch('companion.pair',return_value=self.peer):
            peer = video.pair_receiver(self.root,dict(name='test',code='example'))
            self.assertEqual(video.settings(self.root)['provider'],'local')
            self.assertNotIn('token',peer)
            data = dict(receiver=peer,provider='companion',revision='',source='rtsp://camera/live',limit='1M')
            saved = video.save_settings(self.root,data)
            self.assertNotIn(self.peer['token'],json.dumps(saved))
            self.assertEqual(video.settings(self.root)['receiver'],self.peer)
            with self.assertRaises(ValueError):
                video.receiver_settings(self.root,dict(receiver=dict(peer,device='other')),{})

    def test_bad_invitation_or_host_is_rejected(self):
        for host in ['bad/host','https://server','a:22822','a b']:
            raw = json.dumps([host,'',22822,'0'*64,'x'*32]).encode()
            with self.assertRaises(ValueError):
                companion.parse('YS1.'+base64.urlsafe_b64encode(raw).decode().rstrip('='))
