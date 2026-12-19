import json
import unittest
from unittest.mock import patch
from network_client import Network


class NetworkClientTests(unittest.TestCase):
    def response(self, payload):
        with patch('network_client.socket.AF_UNIX', 1, create=True), patch('network_client.socket.socket') as factory:
            factory.return_value.__enter__.return_value.recv.return_value = json.dumps(payload).encode() + b'\n'
            return Network().status()

    def test_unavailable_reports_actionable_reason_without_connection_advice(self):
        for error,installed,reason in [(FileNotFoundError,False,'missing'),(FileNotFoundError,True,'offline'),
                                       (PermissionError,True,'permissions'),(ConnectionRefusedError,True,'offline')]:
            with self.subTest(reason=reason), patch('network_client.socket.AF_UNIX', 1, create=True), \
                    patch('network_client.socket.socket') as factory, patch('network_client.Path.is_file',return_value=installed):
                factory.return_value.__enter__.return_value.connect.side_effect=error
                status=Network().status()
                self.assertFalse(status['available'])
                self.assertEqual(status['reason'],reason)
                self.assertNotIn('Ethernet',status['error'])

    def test_connected_helper_with_empty_error_remains_available(self):
        payload = dict(available=True, state='CONNECTED', error='', confirmationRequired=False)
        self.assertEqual(self.response(payload), payload)

    def test_rollback_warning_preserves_adapter_controls(self):
        payload = dict(available=True, state='CONNECTED', confirmationRequired=False,
                       links=dict(usb='wlan1', usbConnected=True),
                       error='New network was not confirmed; previous connection restored')
        self.assertEqual(self.response(payload), payload)

    def test_error_without_snapshot_reports_unavailable(self):
        self.assertEqual(self.response(dict(error='Network helper unavailable')),
                         dict(available=False, state='UNAVAILABLE', error='Network helper unavailable'))


if __name__ == '__main__':
    unittest.main()
