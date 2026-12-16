from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import Mock
from unittest.mock import patch
from network_helper import NetworkManager, Recovery, RECOVERY_PASSWORD_ALPHABET


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.now=0
        self.backend=Mock(admin_port=8080)
        self.backend.usb_radio.return_value=None
        self.backend.station_channel.return_value=None
        self.backend.text=NetworkManager.text
        self.backend.connected.return_value=False; self.backend.hotspot_active.return_value=False
        self.backend.isolation_active.return_value=False
        self.backend.candidate_ready.return_value=True
        self.backend.profile.return_value='trial'; self.backend.checkpoint.return_value='/checkpoint/1'
        self.path=Path(self.tmp.name)/'network.json'
        self.recovery=Recovery(self.backend,self.path,lambda:self.now)
    def tearDown(self): self.tmp.cleanup()
    def test_no_local_network_starts_unique_protected_hotspot_after_grace(self):
        first=self.recovery.data['password']
        self.recovery.tick(); self.backend.activate.assert_not_called()
        self.now=89; self.recovery.tick(); self.backend.activate.assert_not_called()
        self.now=91; self.recovery.tick()
        self.assertEqual(self.recovery.state,'RECOVERY_HOTSPOT')
        self.backend.isolation.assert_called_with(True)
        call=self.backend.profile.call_args
        self.assertEqual(call.args[1],first); self.assertTrue(call.kwargs['hotspot'])
        self.assertRegex(first,r'^[A-Z3-9]{5}-[A-Z3-9]{5}$')
        self.assertTrue(set(first.replace('-',''))<=set(RECOVERY_PASSWORD_ALPHABET))
        restarted=Recovery(self.backend,self.path,lambda:self.now)
        self.assertEqual(restarted.data['password'],first)
        self.assertEqual(restarted.status()['recoveryUrl'],'http://192.168.4.1:8080/')
    def test_existing_long_password_and_profile_survive_the_readability_upgrade(self):
        saved=dict(schemaVersion=1,ssid='Y-Scores-Setup-ABCD',password='aBcD_1234-LongPasswordXYZ',hotspotProfile='existing-profile')
        self.path.write_text(json.dumps(saved))
        restarted=Recovery(self.backend,self.path,lambda:self.now)
        self.backend.reset_mock();restarted.hotspot()
        self.assertEqual(restarted.status()['recoveryPassword'],saved['password'])
        self.backend.profile.assert_not_called()
        self.backend.activate.assert_called_once_with('existing-profile')
    def test_default_usb_presence_and_explicit_override(self):
        self.assertEqual(self.recovery.status()['mode'], 'hardware')
        self.assertEqual(self.recovery.target, 'shared')
        self.backend.usb_radio.return_value = Mock()
        restarted = Recovery(self.backend, self.path)
        self.assertEqual(restarted.target, 'dedicated')
        restarted.tick()
        self.assertEqual(restarted.state, 'CAMERA_HOTSPOT')
        restarted.set_mode('shared')
        self.assertEqual(Recovery(self.backend, self.path).target, 'shared')
        restarted.set_mode('auto')
        self.assertEqual(Recovery(self.backend, self.path).target, 'auto')
        restarted.set_mode('hardware')
        self.assertEqual(restarted.target, 'dedicated')
        self.backend.usb_radio.return_value = None
        self.assertEqual(Recovery(self.backend, self.path).target, 'shared')

    def test_shared_channel_change_and_loss(self):
        radio = self.backend.shared_radio.return_value
        radio.profile.return_value = 'ap'
        self.backend.station_channel.return_value = ('a', 36)
        self.recovery.tick()
        self.assertEqual(self.recovery.state, 'SHARED_HOTSPOT')
        self.backend.deactivate.assert_not_called()
        radio.isolation.assert_called_with(True)
        radio.activate.assert_called_once_with('ap')
        self.recovery.tick()
        radio.activate.assert_called_once()
        self.backend.station_channel.return_value = ('bg', 6)
        self.recovery.tick()
        self.assertEqual(self.recovery.status()['channel'], 6)
        self.assertEqual(radio.activate.call_count, 2)
        radio.profile.assert_called_once()
        self.backend.station_channel.return_value = None
        self.now = 5
        self.recovery.tick()
        self.assertEqual(self.recovery.mode, 'auto')
        radio.isolation.assert_called_with(False)
        self.now = 96
        self.recovery.tick()
        self.assertEqual(self.recovery.state, 'RECOVERY_HOTSPOT')

    def test_shared_survives_station_dhcp_renewal(self):
        self.recovery.set_mode('shared')
        self.assertTrue(self.recovery.wake.is_set())
        self.backend.shared_radio.return_value.profile.return_value = 'ap'
        self.backend.station_channel.side_effect = [('a',48),None,None,('a',48)]
        self.recovery.tick()
        self.now = 5
        self.recovery.tick()
        self.assertEqual(self.recovery.state, 'CHECKING')
        self.now = 10
        self.recovery.tick()
        self.assertEqual(self.recovery.state, 'SHARED_HOTSPOT')
        self.backend.create_shared.assert_called_once()
        self.backend.remove_shared.assert_not_called()

    def test_shared_releases_ap_when_station_cannot_reconnect(self):
        self.backend.shared_radio.return_value.profile.return_value = 'ap'
        self.backend.station_channel.side_effect = [('a',48),None,None]
        self.recovery.tick()
        self.now = 26
        self.recovery.tick()
        self.backend.remove_shared.assert_called_once()
        self.assertEqual(self.recovery.notice, 'sharedFailed')

    def test_shared_failure_preserves_station_and_preference(self):
        self.backend.connected.return_value = True
        self.backend.station_channel.return_value = ('bg', 6)
        radio = self.backend.shared_radio.return_value
        radio.profile.return_value = 'ap'
        radio.activate.side_effect = ValueError('unsupported')
        self.recovery.tick()
        self.recovery.tick()
        self.backend.remove_shared.assert_called_once()
        self.backend.deactivate.assert_not_called()
        self.assertEqual(self.recovery.status()['notice'], 'sharedFailed')
        self.assertEqual(self.recovery.state, 'CONNECTED')
        self.assertEqual(self.recovery.preference, 'hardware')

    def test_station_channel_and_overlap(self):
        backend = NetworkManager(country='HU')
        backend.command = Mock(return_value='type managed\n  channel 36 (5180 MHz), width: 80 MHz')
        backend.nm = Mock(return_value='192.168.0.15/24')
        self.assertEqual(backend.station_channel(), ('a', 36))
        backend.nm.return_value = '192.168.4.10/24'
        with self.assertRaises(ValueError): backend.station_channel()

    def test_camera_survives_idle_and_restart(self):
        self.recovery.camera_mode(True)
        self.recovery.tick()
        self.backend.hotspot_active.return_value=True
        self.now=2000
        self.recovery.tick()
        self.backend.deactivate.assert_not_called()
        restarted=Recovery(self.backend,self.path,lambda:self.now)
        restarted.tick()
        self.assertEqual(restarted.state,'CAMERA_HOTSPOT')
        with self.assertRaises(ValueError): restarted.connect('Test','password')
        restarted.camera_mode(False)
        restarted.tick()
        self.backend.deactivate.assert_called_once()
        self.backend.retry_saved.assert_called_once_with()
        self.backend.hotspot_active.return_value=False
        self.backend.connected.return_value=True
        self.backend.reset_mock()
        self.now+=120
        restarted.tick()
        self.backend.activate.assert_not_called()
        self.assertEqual(restarted.state,'CONNECTED')

    def test_retry_saved_respects_hotspot_autoconnect_exclusion(self):
        backend=NetworkManager(interface='wlan0',country='HU')
        with patch.object(backend,'nm') as nm:
            backend.retry_saved()
        nm.assert_called_once_with('device','set','wlan0','autoconnect','yes')

    def test_usb_rollback_scoped_to_secondary_device(self):
        radio=Mock()
        radio.candidate_ready.return_value=False
        self.recovery._usb_trial(radio,'Test','password',False)
        radio.checkpoint.assert_called_once_with(single=True)
        radio.rollback.assert_called_once()
        radio.delete_trial.assert_called_once()
        self.backend.deactivate.assert_not_called()

    def test_cloud_outage_alone_does_not_start_hotspot(self):
        self.backend.connected.return_value=True; self.now=999
        self.recovery.tick(); self.backend.activate.assert_not_called()
        self.assertEqual(self.recovery.state,'CONNECTED')
    def test_trial_requires_candidate_confirmation_and_clears_journal(self):
        self.recovery._connect('Venue','strongpassword',False)
        self.assertEqual(self.recovery.state,'AWAITING_CONFIRMATION')
        self.assertNotIn('strongpassword',self.path.read_text())
        self.backend.candidate_ready.return_value=False
        with self.assertRaises(ValueError): self.recovery.confirm()
        self.backend.commit.assert_not_called()
        self.backend.candidate_ready.return_value=True; self.recovery.confirm()
        self.backend.commit.assert_called_once()
        self.assertNotIn('trialProfile',self.path.read_text())
    def test_no_confirmation_rolls_back_deletes_only_trial(self):
        self.recovery._connect('Venue','strongpassword',False); self.now=76
        self.recovery.tick()
        self.backend.rollback.assert_called_once_with('/checkpoint/1')
        self.backend.delete_trial.assert_called_once_with('trial')
        self.backend.commit.assert_not_called()
    def test_restart_removes_interrupted_trial(self):
        self.recovery._connect('Venue','strongpassword',False)
        restarted=Recovery(self.backend,self.path,lambda:self.now)
        self.backend.rollback.assert_called_once_with('/checkpoint/1')
        self.backend.delete_trial.assert_called_once_with('trial')
        self.assertIsNone(restarted.pending)
    def test_invalid_keyfile_input_never_changes_network(self):
        for ssid,password in [('Venue\n[ipv4]','strongpassword'),('Venue','password\n123'),('Venue','short')]:
            with self.assertRaises(ValueError): self.recovery.connect(ssid,password)
        self.backend.checkpoint.assert_not_called()
    def test_country_and_fixed_interface_validation(self):
        for country in (None,'00','H;','INVALID'):
            with self.assertRaises(ValueError): NetworkManager(country=country)
        with self.assertRaises(ValueError): NetworkManager(interface='wlan0;command',country='HU')
    def test_candidate_failure_cannot_be_masked_by_working_ethernet(self):
        self.backend.connected.return_value=True
        self.backend.candidate_ready.return_value=False
        self.recovery._connect('Venue','strongpassword',False)
        self.assertEqual(self.recovery.state,'RECOVERING')
        self.backend.rollback.assert_called_once()
        self.backend.commit.assert_not_called()
    def test_slow_wifi_activation_never_extends_nm_checkpoint_window(self):
        def activate(_): self.now=80
        self.backend.activate.side_effect=activate
        self.recovery._connect('Venue','strongpassword',False)
        self.assertEqual(self.recovery.pending['deadline'],110)
    def test_ap_idle_is_fifteen_minutes_and_status_poll_does_not_extend_it(self):
        self.backend.hotspot_active.return_value=True
        self.recovery.hotspot_since=0
        self.now=899; self.recovery.status(); self.recovery.tick()
        self.backend.deactivate.assert_not_called()
        self.now=900; self.recovery.status(); self.recovery.tick()
        self.backend.deactivate.assert_called_once_with(self.recovery.data['hotspotProfile'])
    def test_only_authenticated_activity_renews_ap_idle_window(self):
        self.backend.hotspot_active.return_value=True
        self.recovery.hotspot_since=0
        self.now=899; self.recovery.authenticated_activity()
        self.now=900; self.recovery.tick(); self.backend.deactivate.assert_not_called()
        self.now=1799; self.recovery.tick(); self.backend.deactivate.assert_called_once()
    def test_ap_checkpoint_keeps_isolation_until_commit(self):
        self.backend.hotspot_active.return_value=True
        self.backend.isolation_active.return_value=True
        self.backend.reset_mock()
        self.recovery._connect('Venue','strongpassword',False)
        calls=self.backend.method_calls
        self.assertNotIn(('isolation',(False,),{}),calls)
        self.assertLess(calls.index(('isolation',(True,),{})),calls.index(('checkpoint',(),{})))
        self.backend.hotspot_active.return_value=False
        self.recovery.confirm()
        calls=self.backend.method_calls
        self.assertLess(calls.index(('commit',('/checkpoint/1',),{})),calls.index(('isolation',(False,),{})))
    def test_helper_dies_pending_checkpoint_ap_restore_remains_isolated(self):
        self.backend.hotspot_active.return_value=True; self.backend.isolation_active.return_value=True
        self.recovery._connect('Venue','strongpassword',False)
        self.backend.reset_mock()
        # Simulate independent NM rollback while the helper was stopped.
        self.backend.rollback.side_effect=ValueError('checkpoint already expired')
        restarted=Recovery(self.backend,self.path,lambda:self.now)
        self.assertEqual(restarted.state,'RECOVERY_HOTSPOT')
        self.assertNotIn(('isolation',(False,),{}),self.backend.method_calls)
        self.assertEqual(self.backend.method_calls[0],('isolation',(True,),{}))
    def test_rollback_restores_previous_station_isolation_state(self):
        self.recovery._connect('Venue','strongpassword',False)
        self.backend.reset_mock(); self.now=76; self.recovery.tick()
        self.assertIn(('isolation',(False,),{}),self.backend.method_calls)
        self.assertLess(self.backend.method_calls.index(('rollback',('/checkpoint/1',),{})),
                        self.backend.method_calls.index(('isolation',(False,),{})))
    def test_existing_hotspot_is_isolated_during_startup(self):
        self.backend.hotspot_active.return_value=True; self.backend.reset_mock()
        restarted=Recovery(self.backend,self.path,lambda:self.now)
        self.assertEqual(restarted.state,'RECOVERY_HOTSPOT')
        self.backend.isolation.assert_called_with(True)
    def test_failed_candidate_restores_ap_without_removing_isolation(self):
        self.backend.hotspot_active.return_value=True; self.backend.isolation_active.return_value=True
        self.backend.activate.side_effect=ValueError('Wrong Wi-Fi password')
        self.backend.reset_mock(); self.recovery._connect('Venue','strongpassword',False)
        self.backend.rollback.assert_called_once()
        self.assertEqual(self.recovery.state,'RECOVERING')
        self.assertNotIn(('isolation',(False,),{}),self.backend.method_calls)
    def test_firewall_cleanup_failure_does_not_delete_confirmed_network(self):
        self.recovery._connect('Venue','strongpassword',False)
        def isolation(enabled):
            if not enabled: raise ValueError('Firewall cleanup failed')
        self.backend.isolation.side_effect=isolation
        with self.assertRaises(ValueError): self.recovery.confirm()
        self.assertIsNone(self.recovery.pending)
        self.assertNotIn('trialProfile',self.path.read_text())
        self.backend.delete_trial.assert_not_called()
    def test_sharing_is_opt_in_persistent_and_only_changes_active_radio(self):
        self.assertFalse(self.recovery.status()['shareInternet'])
        for invalid in (1, 'true', None):
            with self.assertRaises(ValueError): self.recovery.set_sharing(invalid)
        self.recovery.set_sharing(True)
        restarted = Recovery(self.backend, self.path)
        self.assertTrue(restarted.status()['shareInternet'])
        self.backend.station_channel.return_value = ('bg', 6)
        radio = self.backend.shared_radio.return_value
        radio.profile.return_value = 'virtual'
        restarted.tick()
        self.assertTrue(radio.share_internet)
        self.backend.reset_mock()
        restarted.set_sharing(False)
        self.assertFalse(radio.share_internet)
        radio.isolation.assert_called_once_with(True)
        self.backend.isolation.assert_not_called()
        self.backend.remove_shared.assert_not_called()
        self.assertFalse(json.loads(self.path.read_text())['shareInternet'])

    def test_dedicated_sharing_failure_preserves_previous_setting(self):
        self.recovery.set_mode('dedicated')
        self.backend.hotspot_active.return_value = True
        self.backend.isolation.side_effect = [ValueError('nft failed'), None]
        with self.assertRaises(ValueError): self.recovery.set_sharing(True)
        self.assertFalse(self.backend.share_internet)
        self.assertFalse(json.loads(self.path.read_text()).get('shareInternet', False))

    def test_sharing_rules_follow_routes_and_close_for_recovery(self):
        for name, uplink in [('ysap0', 'wlan0'), ('wlan0', 'wlan1')]:
            backend = NetworkManager(interface=name, country='HU')
            backend.camera = backend.share_internet = True
            backend.isolation_active = Mock(return_value=True)
            backend.command = Mock(return_value=json.dumps([
                dict(dev=d, gateway='192.168.1.1') for d in (name, uplink, 'tun0', 'eth0";bad')]))
            with patch('network_helper.subprocess.run', return_value=Mock(returncode=0)) as run:
                backend.isolation(True)
                rules = run.call_args.kwargs['input']
                self.assertIn(f'iifname "{name}" oifname {{ "{uplink}" }} ip saddr 192.168.4.0/24',rules)
                self.assertIn('192.168.0.0/16',rules)
                self.assertIn('ct state established,related accept',rules)
                self.assertIn('udp dport 53 accept',rules)
                self.assertIn('tcp dport 53 accept',rules)
                self.assertNotIn('dport 22',rules)
                backend.command.return_value = '[]'
                backend.isolation(True)
                self.assertNotIn('dport 53',run.call_args.kwargs['input'])
                backend.camera = False
                backend.isolation(True)
                rules = run.call_args.kwargs['input']
                self.assertNotIn('1935',rules)
                self.assertNotIn('ct state',rules)
                self.assertIn(f'oifname "{name}" drop',rules)

    def test_checkpoint_firewall_only_accepts_dhcp_and_local_ipv4_admin(self):
        backend=NetworkManager(country='HU')
        with patch('network_helper.subprocess.run',side_effect=[Mock(returncode=1),Mock(returncode=0)]) as command:
            backend.isolation(True)
        rules=command.call_args.kwargs['input']
        self.assertIn('udp sport 67 udp dport 68 accept',rules)
        self.assertIn('fib daddr type local tcp dport 8080 accept',rules)
        self.assertNotIn('tcp dport 22 accept',rules)
        self.assertIn('iifname "wlan0" drop',rules)
        self.assertIn('oifname "wlan0" drop',rules)
    def test_root_helper_socket_group_does_not_require_chown_capability(self):
        root=Path(__file__).resolve().parents[1]
        unit=(root/'scripts/y-scores-network.service').read_text()
        source=(root/'network_helper.py').read_text()
        self.assertIn('User=root\nGroup=yscores',unit)
        self.assertIn('RuntimeDirectoryMode=0750',unit)
        self.assertIn('CapabilityBoundingSet=CAP_NET_ADMIN',unit)
        self.assertNotIn('CAP_CHOWN',unit)
        self.assertNotIn('os.chown(',source)
        self.assertIn('socket.SO_PEERCRED',source)


if __name__=='__main__': unittest.main()
