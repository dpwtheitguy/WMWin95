"""Date/time control routing and close recovery; real XTest evidence is separate."""
from datetime import datetime,timezone
from types import SimpleNamespace as NS
from unittest import TestCase
from unittest.mock import Mock
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
from win95lx.apps.datetime import DateTimeWindow
from win95lx.control_panel.datetime_settings import DateTimePreferences

class DateTimeTransactionUiTests(TestCase):
    def test_date_preview_value_ticks_but_pending_time_value_stays_frozen(self):
        c=NS(applied=DateTimePreferences(),edited=datetime(1997,7,4,14),time_pending=False)
        instant=datetime(1997,7,4,21,1,2,tzinfo=timezone.utc).timestamp();w=NS(controller=c,clock=lambda:instant)
        self.assertEqual(DateTimeWindow.value(w),datetime(1997,7,4,14,1,2))
        instant+=3;self.assertEqual(DateTimeWindow.value(w),datetime(1997,7,4,14,1,5))
        c.time_pending=True;self.assertEqual(DateTimeWindow.value(w),datetime(1997,7,4,14))
    def test_calendar_and_time_fields_have_distinct_controller_paths(self):
        c=Mock();w=NS(controller=c,value=lambda:datetime(1997,1,31,14),area=Mock(),error=Mock())
        DateTimeWindow.edit(w,month=2);c.preview_date.assert_called_once_with(datetime(1997,2,28,14));c.edit_time.assert_not_called()
        DateTimeWindow.edit(w,hour=16);c.edit_time.assert_called_once_with(datetime(1997,1,31,16));w.error.assert_not_called()
    def test_failed_preview_uses_native_error_path_without_destroying_window(self):
        c=Mock();c.preview_date.side_effect=OSError('Clock denied');w=NS(controller=c,value=lambda:datetime(1997,11,4,14),area=Mock(),error=Mock(),destroy=Mock())
        DateTimeWindow.edit(w,month=7);w.error.assert_called_once();w.destroy.assert_not_called()
    def test_failed_cancel_keeps_window_open_and_retry_uses_same_command(self):
        c=Mock();c.cancel.side_effect=[OSError('Clock denied'),None];w=NS(controller=c,error=Mock(),destroy=Mock())
        DateTimeWindow.action(w,('cancel',));w.error.assert_called_once();w.destroy.assert_not_called()
        DateTimeWindow.action(w,('cancel',));w.destroy.assert_called_once();self.assertEqual(c.cancel.call_count,2)
    def test_ok_calls_commit_and_cannot_destroy_after_failure(self):
        c=Mock();c.commit.side_effect=[OSError('Full disk'),None];w=NS(controller=c,error=Mock(),destroy=Mock())
        DateTimeWindow.action(w,('ok',));w.error.assert_called_once();w.destroy.assert_not_called()
        DateTimeWindow.action(w,('ok',));w.destroy.assert_called_once();c.cancel.assert_not_called()
    def test_window_manager_close_routes_cancel_and_consumes_default_delete(self):
        w=NS(action=Mock());self.assertTrue(DateTimeWindow.close_requested(w));w.action.assert_called_once_with(('cancel',))
