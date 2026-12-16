import unittest
from unittest.mock import patch
import network_diagnostics as diag


class DiagnosticsTests(unittest.TestCase):
    def test_loss_latency_and_no_reply(self):
        sample = "5 packets transmitted, 4 received, 20% packet loss\nrtt min/avg/max/mdev = 1/2.5/3/0.55 ms"
        self.assertEqual(diag.ping_stats(sample), dict(loss=20, samples=5, ms=2.5, jitter=0.55))
        self.assertEqual(diag.ping_stats("5 packets transmitted, 0 received"), dict(loss=100, samples=5))
        self.assertEqual(diag.ping_stats("permission denied"), {})

    @patch.object(diag, "routes", return_value={"wlan1": "192.168.0.1"})
    def test_interface_bound_and_no_custom_target(self, routes):
        with patch.object(diag, "run", side_effect=["4000000 2500000","2000000 1000000"]) as run:
            with self.assertRaises(ValueError): diag.speed("wlan0")
            self.assertEqual(diag.speed("wlan1"), dict(down=20, up=8))
            for call in run.call_args_list:
                self.assertIn("if!wlan1",call.args)
                self.assertTrue(call.args[-1].startswith("https://speed.cloudflare.com/"))
