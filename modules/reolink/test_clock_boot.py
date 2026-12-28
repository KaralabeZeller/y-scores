import unittest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch
from datetime import datetime

import clock_boot as clock


class ClockTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        history = patch.object(clock, 'HISTORY', Path(temp.name)/'events.jsonl')
        history.start()
        self.addCleanup(history.stop)
        # The Windows development host has no POSIX clock setter.
        flag = patch.object(clock.time, 'CLOCK_REALTIME', 0, create=True)
        flag.start()
        self.addCleanup(flag.stop)
        for name in ('request', 'synced', 'time.clock_settime'):
            mock = patch('clock_boot.' + name, create=name.startswith('time.'))
            setattr(self, name.split('.')[-1], mock.start())
            self.addCleanup(mock.stop)
        self.reading = dict(camera='2026-12-28 00:11:41', difference=29384)
        self.request.return_value = self.reading

    def test_offline_late_camera(self):
        self.synced.return_value = False
        self.request.side_effect = [dict(camera=None), self.reading]
        self.assertIsNone(clock.compare())
        self.assertTrue(clock.compare())
        self.clock_settime.assert_called_once_with(clock.time.CLOCK_REALTIME,
                                                   datetime(2026,12,28,0,11,41).timestamp())

    def test_online_both_directions(self):
        self.synced.return_value = True
        for delta in (-2, 2):
            self.request.side_effect = [dict(self.reading,difference=delta), dict(difference=1)]
            self.assertTrue(clock.compare())
            self.request.assert_called_with('syncClock')
        self.clock_settime.assert_not_called()

    def test_threshold(self):
        for delta in (-1,0,1):
            self.reading['difference'] = delta
            self.assertTrue(clock.compare())
        self.synced.assert_not_called()
        self.assertFalse(clock.HISTORY.exists())
        self.clock_settime.assert_not_called()

    def test_offline_then_online_then_resync(self):
        self.synced.return_value = None
        state = clock.check_update(clock.INITIAL)
        self.clock_settime.assert_called_once()
        clock.check_update(state)
        self.request.assert_called_once_with('clock')
        self.synced.return_value = 123
        self.request.side_effect = [dict(camera=None),dict(self.reading,difference=-2),
                                    dict(difference=0,applied='2026-12-28 00:52:15'),dict(self.reading,difference=1)]
        self.assertIsNone(clock.check_update(state))
        state = clock.check_update(state)
        self.assertEqual(state,123)
        self.request.assert_called_with('syncClock')
        self.synced.return_value = None
        self.assertEqual(clock.check_update(state),123)
        self.synced.return_value = 456
        self.assertEqual(clock.check_update(state),456)
        self.assertEqual(self.request.call_count,5)
        self.assertEqual([json.loads(line) for line in clock.HISTORY.read_text().splitlines()],
                         [['Reolink', self.reading['camera']],['Pi','2026-12-28 00:52:15']])
        self.clock_settime.assert_called_once()

    def test_sync_race_and_bad_date(self):
        self.synced.side_effect = [False,True,False]
        self.assertIsNone(clock.compare())
        self.reading['camera'] = '1970-01-01 00:00:00'
        self.assertIsNone(clock.compare())
        self.clock_settime.assert_not_called()
