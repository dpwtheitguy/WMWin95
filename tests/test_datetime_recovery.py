"""Clock transaction failure contracts, with every system call mocked."""
import tempfile,unittest
from pathlib import Path
from datetime import datetime,timezone,timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfoNotFoundError
from win95lx.control_panel.datetime_settings import DateTimePreferences,DateTimeController,TimedateBackend,fixed_zone_name

class DateTimeRecoveryTests(unittest.TestCase):
    def test_invalid_dst_gap_never_issues_a_privileged_write(self):
        calls=[]
        def run(*args):
            calls.append(args)
            return 'Timezone=Etc/UTC\nNTP=yes\n'
        with self.assertRaises(ValueError):TimedateBackend(run).apply(DateTimePreferences('America/Los_Angeles'),datetime(2026,3,8,2,30))
        self.assertFalse(any('set-timezone'in row or'set-time'in row or'set-ntp'in row for row in calls),calls)
    def test_fixed_zone_clock_rollback_does_not_require_a_custom_zoneinfo_file(self):
        calls=[];zone=fixed_zone_name(-480)
        with patch('win95lx.control_panel.datetime_settings.time.time',return_value=2000),patch('win95lx.control_panel.datetime_settings.time.monotonic',return_value=105),patch('win95lx.control_panel.datetime_settings.ZoneInfo',side_effect=ZoneInfoNotFoundError('missing generated file')):
            TimedateBackend(lambda *args:calls.append(args)).restore((zone,True,1000,100))
        expected=datetime.fromtimestamp(1005,timezone(timedelta(minutes=-480))).strftime('%Y-%m-%d %H:%M:%S')
        self.assertIn(('timedatectl','--no-ask-password','set-time',expected),calls)
        self.assertEqual(calls[-1],('timedatectl','--no-ask-password','set-ntp','true'))
    def test_rollback_failure_preserves_the_original_apply_error_and_rollback_cause(self):
        class Backend:
            def preferences(self):return DateTimePreferences()
            def snapshot(self):return ('unchanged',)
            def apply(self,*_):raise OSError('original permission error')
            def restore(self,*_):raise RuntimeError('rollback unavailable')
        with tempfile.TemporaryDirectory()as folder:
            controller=DateTimeController(Path(folder)/'prefs.json',Backend())
            with self.assertRaisesRegex(OSError,'original permission error')as caught:controller.apply()
            self.assertIsInstance(caught.exception.__cause__,RuntimeError)
            self.assertEqual(str(caught.exception.__cause__),'rollback unavailable')
            self.assertFalse(controller.path.exists())
