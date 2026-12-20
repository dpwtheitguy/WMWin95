"""Native date preview vs pending time; actual backend effects tested separately."""
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from test_datetime_zone_apply import ClockSystem
from win95lx.control_panel.datetime_settings import DateTimeController,DateTimePreferences

class DateTransactionTests(TestCase):
    def setUp(self):
        self.folder=TemporaryDirectory();self.addCleanup(self.folder.cleanup)
        self.system=ClockSystem();wall,mono=self.system.patches();wall.start();mono.start();self.addCleanup(wall.stop);self.addCleanup(mono.stop)
        self.path=Path(self.folder.name)/'prefs';self.controller=DateTimeController(self.path,self.system.backend())
    def advance(self,seconds):self.system.instant+=seconds;self.system.elapsed+=seconds
    def test_calendar_preview_changes_system_date_and_keeps_clock_ticking(self):
        c=self.controller;c.preview_date(datetime(1997,7,4,14,1,11));self.assertEqual(self.system.local(),datetime(1997,7,4,14,1,11));self.assertIsNotNone(c.edited)
        self.advance(5);self.assertEqual(self.system.local().second,16);self.assertFalse(c.time_pending)
        self.assertFalse(self.path.exists());self.assertEqual(c.apply_revision,0)
    def test_date_apply_then_cancel_restores_opening_date_but_keeps_current_time(self):
        c=self.controller;c.preview_date(datetime(1997,7,4,14,1,11));self.advance(5);c.apply();self.assertEqual(self.system.local().second,16)
        self.assertIsNone(c.edited);self.advance(4);c.cancel()
        self.assertEqual(self.system.local(),datetime(1997,11,4,14,1,20));self.assertTrue(self.system.ntp);self.assertFalse(c.date_previewed)
    def test_time_edit_is_pending_frozen_and_cancel_does_not_change_system_clock(self):
        c=self.controller;original=self.system.instant;c.edit_time(datetime(1997,11,4,16,1,11));self.advance(5)
        self.assertEqual(self.system.instant,original+5);self.assertTrue(c.time_pending);self.assertEqual(c.edited.hour,16)
        c.cancel();self.assertEqual(self.system.instant,original+5);self.assertTrue(self.system.ntp);self.assertIsNone(c.edited)
    def test_applied_time_survives_cancel(self):
        c=self.controller;c.edit_time(datetime(1997,11,4,16,1,11));c.apply();self.advance(3);c.cancel()
        self.assertEqual(self.system.local(),datetime(1997,11,4,16,1,14));self.assertFalse(self.system.ntp)
    def test_mixed_date_preview_does_not_apply_pending_time(self):
        c=self.controller;c.edit_time(datetime(1997,11,4,16,1,11));c.preview_date(datetime(1997,7,4,16,1,11))
        self.assertEqual(self.system.local().hour,14);self.assertEqual(self.system.local().month,7);self.assertEqual(c.edited.hour,16)
        c.apply();self.advance(2);c.cancel();self.assertEqual(self.system.local(),datetime(1997,11,4,16,1,13));self.assertFalse(self.system.ntp)
    def test_cancel_mixed_unapplied_date_and_time_discards_only_unapplied_time(self):
        c=self.controller;c.edit_time(datetime(1997,11,4,17,1,11));c.preview_date(datetime(1997,8,4,17,1,11));self.advance(3);c.cancel()
        self.assertEqual(self.system.local(),datetime(1997,11,4,14,1,14));self.assertTrue(self.system.ntp)
    def test_ok_commits_date_and_time_and_never_replays_date_on_reopen(self):
        c=self.controller;c.edit_time(datetime(1997,11,4,17,1,11));c.preview_date(datetime(1997,7,4,17,1,11));c.commit();self.advance(2)
        self.assertEqual(self.system.local(),datetime(1997,7,4,17,1,13));self.assertFalse(c.date_previewed)
        reopened=DateTimeController(self.path,self.system.backend());reopened.cancel();self.assertEqual(self.system.local().month,7)
    def test_cancel_after_applied_zone_keeps_zone_and_manual_clock_policy(self):
        c=self.controller;c.preview_date(datetime(1997,7,4,14,1,11));c.apply();c.pending=DateTimePreferences('Asia/Kolkata');c.apply();self.advance(2);c.cancel()
        self.assertEqual(self.system.zone,'Asia/Kolkata');self.assertEqual(self.system.local(),datetime(1997,11,4,14,1,13));self.assertFalse(self.system.ntp)
        self.assertEqual(DateTimeController(self.path,self.system.backend()).applied.zone,'Asia/Kolkata')
    def test_failed_preview_rolls_back_and_does_not_mark_date_or_file(self):
        c=self.controller;old=(self.system.zone,self.system.ntp,self.system.instant);self.system.fail_time=True
        with self.assertRaises(OSError):c.preview_date(datetime(1997,7,4,14,1,11))
        self.assertEqual((self.system.zone,self.system.ntp,self.system.instant),old);self.assertFalse(c.date_previewed);self.assertIsNone(c.edited);self.assertFalse(self.path.exists())
    def test_failed_save_keeps_preview_and_pending_time_and_cancel_still_restores_date(self):
        c=self.controller;c.edit_time(datetime(1997,11,4,16,1,11));c.preview_date(datetime(1997,7,4,16,1,11));old=self.system.instant
        with patch('win95lx.control_panel.preferences.save_preferences',side_effect=OSError('Full disk')):
            with self.assertRaises(OSError):c.apply()
        self.assertEqual(self.system.instant,old);self.assertTrue(c.time_pending);self.assertEqual(c.edited.hour,16);self.assertEqual(c.apply_revision,0)
        c.cancel();self.assertEqual(self.system.local().month,11);self.assertEqual(self.system.local().hour,14)
    def test_failed_cancel_keeps_preview_retryable_and_does_not_clear_pending_edits(self):
        c=self.controller;c.preview_date(datetime(1997,7,4,14,1,11));old=self.system.instant;pending=c.edited;self.system.fail_time=True
        with self.assertRaises(OSError):c.cancel()
        self.assertTrue(c.date_previewed);self.assertEqual(c.edited,pending);self.assertEqual(self.system.instant,old)
        c.cancel();self.assertEqual(self.system.local().month,11)
    def test_cancel_does_not_overwrite_an_external_zone_change(self):
        c=self.controller;c.preview_date(datetime(1997,7,4,14,1,11));self.system.zone='Asia/Kolkata';self.system.ntp=True
        c.cancel();self.assertEqual(self.system.zone,'Asia/Kolkata');self.assertTrue(self.system.ntp);self.assertEqual(self.system.local().month,11)
    def test_invalid_calendar_preview_gap_has_no_writes(self):
        from win95lx.control_panel.datetime_settings import wall_timestamp
        self.system.instant=wall_timestamp(datetime(2026,2,8,2,30),DateTimePreferences());self.controller=DateTimeController(self.path,self.system.backend());calls=len(self.system.calls)
        with self.assertRaises(ValueError):self.controller.preview_date(datetime(2026,3,8,2,30))
        self.assertFalse(any('set-time'in row or 'set-timezone'in row or 'set-ntp'in row for row in self.system.calls[calls:]));self.assertFalse(self.controller.date_previewed)
    def test_year_text_preview_does_not_enable_apply_but_cancel_still_restores(self):
        c=self.controller;c.preview_date(datetime(1998,11,4,14,1,11),mark_changed=False)
        self.assertEqual(self.system.local().year,1998);self.assertIsNone(c.edited);self.assertTrue(c.date_previewed)
        c.cancel();self.assertEqual(self.system.local().year,1997);self.assertTrue(self.system.ntp)
    def test_keyboard_year_spin_stages_without_writing_and_apply_remains_date_only(self):
        c=self.controller;old=self.system.instant;c.stage_date(datetime(1998,11,4,14,1,11))
        self.assertEqual(self.system.instant,old);self.assertTrue(c.date_staged);self.assertIsNotNone(c.edited)
        self.advance(5);c.apply();self.assertEqual(self.system.local(),datetime(1998,11,4,14,1,16));self.assertTrue(c.date_previewed);self.assertFalse(c.manual_committed)
        c.cancel();self.assertEqual(self.system.local().year,1997);self.assertTrue(self.system.ntp)
    def test_silent_year_preview_keeps_existing_pending_time_and_apply_marker(self):
        c=self.controller;c.edit_time(datetime(1997,11,4,16,1,11));c.preview_date(datetime(1998,11,4,16,1,11),mark_changed=False)
        self.assertEqual(self.system.local().hour,14);self.assertTrue(c.time_pending);self.assertEqual(c.edited,datetime(1998,11,4,16,1,11))
    def test_staged_year_cancel_without_preview_performs_no_clock_write(self):
        c=self.controller;c.stage_date(datetime(1998,11,4,14,1,11));calls=len(self.system.calls);c.cancel()
        self.assertEqual(len(self.system.calls),calls);self.assertFalse(c.date_staged);self.assertIsNone(c.edited)
    def test_staged_year_failed_save_preserves_retry_and_live_clock(self):
        c=self.controller;c.stage_date(datetime(1998,11,4,14,1,11));old=self.system.instant
        with patch('win95lx.control_panel.preferences.save_preferences',side_effect=OSError('Full disk')):
            with self.assertRaises(OSError):c.apply()
        self.assertEqual(self.system.instant,old);self.assertTrue(c.date_staged);self.assertEqual(c.apply_revision,0)
        self.advance(3);c.apply();self.assertEqual(self.system.local(),datetime(1998,11,4,14,1,14));self.assertFalse(c.date_staged)
    def test_staged_year_and_pending_time_apply_together(self):
        c=self.controller;c.edit_time(datetime(1997,11,4,16,1,11));c.stage_date(datetime(1998,11,4,16,1,11))
        self.advance(3);c.apply();self.assertEqual(self.system.local(),datetime(1998,11,4,16,1,11));self.assertTrue(c.manual_committed)
        c.cancel();self.assertEqual(self.system.local(),datetime(1997,11,4,16,1,11));self.assertFalse(self.system.ntp)
