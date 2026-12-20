"""Year routing/transaction regressions; actual X11 input evidence is separate."""
from datetime import datetime
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock,patch
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
from gi.repository import Gdk
from win95lx.apps.datetime import DateTimeWindow
from win95lx.control_panel.year_edit import YearEdit


class YearWindow(SimpleNamespace):
    enter_year=DateTimeWindow.enter_year
    finish_year=DateTimeWindow.finish_year
    year_spin=DateTimeWindow.year_spin
    focus_changed=DateTimeWindow.focus_changed
    year_clipboard=DateTimeWindow.year_clipboard


class YearUiTests(TestCase):
    def window(self):
        return YearWindow(year_entry=YearEdit('1997'),year_focused=False,
            year_paste_generation=0,year_closed=False,year_view_start=0,
            focus_action=('month',),year_caret=Mock(),controller=Mock(),
            value=lambda:datetime(1997,11,4,14,12,30),area=Mock(),error=Mock())
    def key(self,w,name,state=0):
        return DateTimeWindow.key(w,None,SimpleNamespace(keyval=Gdk.keyval_from_name(name),state=state))
    def test_tab_entry_selects_all_and_typing_invalid_prefix_does_not_preview(self):
        w=self.window();w.focus_action=('year',);w.focus_changed()
        self.assertEqual(w.year_entry.selection,[0,4])
        for key in '2000':self.assertTrue(self.key(w,key))
        self.assertEqual(w.year_entry.text,'1997');w.controller.preview_date.assert_not_called();w.controller.stage_date.assert_not_called()
    def test_keyboard_spin_stages_without_global_preview(self):
        w=self.window();w.enter_year();self.assertTrue(self.key(w,'Up'))
        w.controller.stage_date.assert_called_once_with(datetime(1998,11,4,14,12,30));w.controller.preview_date.assert_not_called()
        self.assertTrue(w.year_entry.sheet_modified)
    def test_partial_typing_blur_previews_without_apply_marker(self):
        w=self.window();w.enter_year();w.year_entry.cursor=4;w.year_entry.anchor=3;self.key(w,'8')
        self.assertTrue(w.finish_year());w.controller.preview_date.assert_called_once_with(datetime(1998,11,4,14,12,30),mark_changed=False)
        self.assertFalse(w.year_focused)
    def test_empty_blur_uses_native_maximum(self):
        w=self.window();w.enter_year(select_all=True);self.key(w,'BackSpace');w.finish_year()
        self.assertEqual(w.year_entry.text,'2099');self.assertEqual(w.controller.preview_date.call_args.args[0].year,2099)
    def test_failed_blur_retains_field_and_focus_for_retry(self):
        w=self.window();w.enter_year(select_all=True);w.year_entry.paste('2000');w.controller.preview_date.side_effect=OSError('Clock denied')
        self.assertFalse(w.finish_year());self.assertTrue(w.year_focused);self.assertEqual(w.year_entry.text,'2000');self.assertEqual(w.focus_action,('year',))
        w.controller.preview_date.side_effect=None;self.assertTrue(w.finish_year());self.assertFalse(w.year_focused)
    def test_mouse_spin_previews_immediately_and_retains_year_focus(self):
        w=self.window();w.year_spin(1,preview=True)
        w.controller.preview_date.assert_called_once_with(datetime(1998,11,4,14,12,30),mark_changed=True)
        self.assertTrue(w.year_focused);self.assertEqual(w.focus_action,('year',))
    def test_left_moves_caret_without_changing_year(self):
        w=self.window();w.enter_year(select_all=True);self.key(w,'Left')
        self.assertEqual(w.year_entry.selection,[3,3]);w.controller.stage_date.assert_not_called();w.controller.preview_date.assert_not_called()
    def test_leap_day_clamps_before_year_preview(self):
        w=self.window();w.value=lambda:datetime(2000,2,29,14);w.enter_year(select_all=True);w.year_entry.paste('2001');w.finish_year()
        self.assertEqual(w.controller.preview_date.call_args.args[0],datetime(2001,2,28,14))
    def test_paste_callback_is_discarded_after_focus_leaves(self):
        w=self.window();w.enter_year(select_all=True);clipboard=Mock()
        with patch('win95lx.apps.datetime.Gtk.Clipboard.get',return_value=clipboard):w.year_clipboard('paste')
        received=clipboard.request_text.call_args.args[0];w.finish_year();received(clipboard,'2000')
        self.assertEqual(w.year_entry.text,'1997');w.controller.preview_date.assert_not_called()
    def test_paste_callback_cannot_overwrite_intervening_caret_input(self):
        w=self.window();w.enter_year(select_all=True);clipboard=Mock()
        with patch('win95lx.apps.datetime.Gtk.Clipboard.get',return_value=clipboard):w.year_clipboard('paste')
        received=clipboard.request_text.call_args.args[0];self.key(w,'Left');received(clipboard,'2000')
        self.assertEqual((w.year_entry.text,w.year_entry.selection),('1997',[3,3]))
    def test_paste_callback_cannot_update_destroyed_owner(self):
        w=self.window();w.enter_year(select_all=True);clipboard=Mock()
        with patch('win95lx.apps.datetime.Gtk.Clipboard.get',return_value=clipboard):w.year_clipboard('paste')
        received=clipboard.request_text.call_args.args[0];w.year_closed=True;received(clipboard,'2000')
        self.assertEqual(w.year_entry.text,'1997')
    def test_large_legal_paste_does_not_paint_or_measure_all_30000_digits(self):
        w=self.window();w.enter_year(select_all=True);w.year_entry.paste('0'*29996+'2000')
        measured=[]
        def width(text):measured.append(len(text));return len(text)*6
        painter=Mock();painter.font=SimpleNamespace(width=width)
        DateTimeWindow.draw_year(w,painter,1997)
        self.assertLessEqual(max(measured),60);self.assertLessEqual(len(measured),65)
        self.assertLessEqual(max(len(call.args[0])for call in painter.text.call_args_list),60)
