"""Reentrant combo callbacks may close the list before selection returns."""
from types import SimpleNamespace as NS
from unittest import TestCase
from unittest.mock import Mock
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
from win95lx.apps.combo_popup import ComboPopup

class ComboSelectionLifetimeTests(TestCase):
    def test_selection_callback_can_destroy_popup_without_late_model_access(self):
        w=NS(finished=False,updating=False,list=NS(model=NS(value=2)),entry=None,area=Mock())
        def close(index):self.assertEqual(index,2);w.finished=True;w.combo=None
        w.combo=NS(set_active=close,get_active=Mock(side_effect=AssertionError('destroyed model access')))
        ComboPopup.keyboard_selection(w);self.assertFalse(w.updating);w.area.queue_draw.assert_not_called()
    def test_failed_callback_retains_error_and_releases_updating_guard(self):
        error=OSError('Clock denied');w=NS(finished=False,updating=False,list=NS(model=NS(value=2)),combo=NS(set_active=Mock(side_effect=error)),area=Mock())
        with self.assertRaises(OSError)as caught:ComboPopup.keyboard_selection(w)
        self.assertIs(caught.exception,error);self.assertFalse(w.updating);w.area.queue_draw.assert_not_called()
    def test_live_selection_still_updates_committed_index_and_draw(self):
        w=NS(finished=False,updating=False,list=NS(model=NS(value=2)),combo=NS(set_active=Mock(),get_active=Mock(return_value=2)),entry=None,area=Mock())
        ComboPopup.keyboard_selection(w);self.assertEqual(w.committed_index,2);w.combo.set_active.assert_called_once_with(2);w.area.queue_draw.assert_called_once()
    def test_stale_selection_event_after_finish_is_ignored(self):
        w=NS(finished=True,combo=None);ComboPopup.keyboard_selection(w)
