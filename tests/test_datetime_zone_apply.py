"""Time-zone wall-clock transactions; original workflows in native-clock36."""
from datetime import datetime,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from win95lx.control_panel.datetime_settings import (DateTimePreferences,
    DateTimeController,TimedateBackend,_restore_tzinfo,wall_timestamp)

class ClockSystem:
    def __init__(self,local=datetime(1997,11,4,14,1,11)):
        self.zone='America/Los_Angeles';self.ntp=True;self.calls=[]
        self.instant=wall_timestamp(local,DateTimePreferences());self.elapsed=100.
        self.fail_time=False;self.ignore_time=False
    def run(self,*args):
        self.calls.append(args)
        if args[1]=='show':return f'Timezone={self.zone}\nNTP={"yes" if self.ntp else "no"}\n'
        if 'set-timezone'in args:self.zone=args[-1]
        elif 'set-ntp'in args:self.ntp=args[-1]=='true'
        elif 'set-time'in args:
            if self.fail_time:self.fail_time=False;raise OSError('Clock write denied')
            if not self.ignore_time:self.instant=datetime.strptime(args[-1],'%Y-%m-%d %H:%M:%S').replace(tzinfo=_restore_tzinfo(self.zone)).timestamp()
        return ''
    def backend(self):return TimedateBackend(self.run)
    def local(self):return datetime.fromtimestamp(self.instant,_restore_tzinfo(self.zone)).replace(tzinfo=None)
    def patches(self):
        return (patch('win95lx.control_panel.datetime_settings.time.time',lambda:self.instant),
                patch('win95lx.control_panel.datetime_settings.time.monotonic',lambda:self.elapsed))

class ZoneApplyTests(TestCase):
    def test_apply_india_and_pacific_preserves_wall_time_and_shifts_utc(self):
        system=ClockSystem();start=system.local();instant=system.instant
        wall,mono=system.patches()
        with wall,mono:
            backend=system.backend();backend.apply(DateTimePreferences('Asia/Kolkata'))
            self.assertEqual(system.local(),start);self.assertEqual(system.instant-instant,-48600)
            self.assertFalse(system.ntp)
            backend.apply(DateTimePreferences())
            self.assertEqual(system.local(),start);self.assertEqual(system.instant,instant)
    def test_unchanged_zone_and_no_date_edit_has_no_clock_or_ntp_write(self):
        system=ClockSystem();wall,mono=system.patches()
        with wall,mono:system.backend().apply(DateTimePreferences())
        self.assertFalse(any('set-time'in c or 'set-ntp'in c or 'set-timezone'in c for c in system.calls))
    def test_explicit_date_and_zone_edit_uses_new_zone_once(self):
        system=ClockSystem();wanted=datetime(1997,7,4,12,3,4);wall,mono=system.patches()
        with wall,mono:system.backend().apply(DateTimePreferences('Asia/Kolkata'),wanted)
        self.assertEqual(system.local(),wanted)
        self.assertEqual(sum('set-time'in c for c in system.calls),1)
    def test_preserving_wall_time_rejects_a_new_zone_dst_gap_before_writes(self):
        system=ClockSystem();system.zone='Etc/UTC'
        system.instant=datetime(2026,3,8,2,30,tzinfo=timezone.utc).timestamp();wall,mono=system.patches()
        with wall,mono:
            with self.assertRaisesRegex(ValueError,'does not exist'):system.backend().apply(DateTimePreferences())
        self.assertFalse(any('set-timezone'in c or 'set-time'in c or 'set-ntp'in c for c in system.calls))
    def test_failed_zone_clock_write_restores_zone_clock_ntp_and_no_saved_file(self):
        system=ClockSystem();original=(system.zone,system.ntp,system.instant);wall,mono=system.patches()
        with wall,mono,TemporaryDirectory()as folder:
            controller=DateTimeController(Path(folder)/'prefs',system.backend());controller.pending=DateTimePreferences('Asia/Kolkata');system.fail_time=True
            with self.assertRaisesRegex(OSError,'Clock write denied'):controller.apply()
            self.assertEqual((system.zone,system.ntp,system.instant),original)
            self.assertFalse(controller.path.exists());self.assertEqual(controller.apply_revision,0)
    def test_silent_clock_write_failure_is_detected_and_rolled_back(self):
        system=ClockSystem();original=(system.zone,system.ntp,system.instant);wall,mono=system.patches()
        with wall,mono,TemporaryDirectory()as folder:
            controller=DateTimeController(Path(folder)/'prefs',system.backend());controller.pending=DateTimePreferences('Asia/Kolkata');system.ignore_time=True
            with self.assertRaisesRegex(RuntimeError,'clock'):controller.apply()
            self.assertEqual((system.zone,system.ntp,system.instant),original)
            self.assertFalse(controller.path.exists())

class TimedateBusyTests(TestCase):
    def test_ntp_service_job_rejection_is_retried_before_setting_clock(self):
        import subprocess
        system=ClockSystem();original_run=system.run;remaining=[2]
        def run(*args):
            if 'set-time'in args and remaining[0]:
                remaining[0]-=1
                raise subprocess.CalledProcessError(1,args,stderr='Failed to set time: Previous request is not finished, refusing.\n')
            return original_run(*args)
        wall,mono=system.patches()
        with wall,mono,patch('win95lx.control_panel.datetime_settings.time.sleep')as sleep:
            TimedateBackend(run).apply(DateTimePreferences('Asia/Kolkata'))
        self.assertEqual(system.local(),datetime(1997,11,4,14,1,11));self.assertEqual(sleep.call_count,2)
    def test_busy_retry_is_bounded_even_with_a_stalled_monotonic_clock(self):
        import subprocess
        calls=[]
        def run(*args):
            calls.append(args);raise subprocess.CalledProcessError(1,args,stderr='Previous request is not finished, refusing.')
        with patch('win95lx.control_panel.datetime_settings.time.monotonic',return_value=1),patch('win95lx.control_panel.datetime_settings.time.sleep')as sleep:
            with self.assertRaises(subprocess.CalledProcessError):TimedateBackend(run)._write('set-ntp','false')
        self.assertEqual(len(calls),41);self.assertEqual(sleep.call_count,40)
    def test_permission_denial_is_not_retried(self):
        import subprocess
        calls=[]
        def run(*args):
            calls.append(args);raise subprocess.CalledProcessError(1,args,stderr='Access denied')
        with patch('win95lx.control_panel.datetime_settings.time.sleep')as sleep:
            with self.assertRaises(subprocess.CalledProcessError):TimedateBackend(run)._write('set-time','1997-11-04 14:01:11')
        self.assertEqual(len(calls),1);sleep.assert_not_called()
