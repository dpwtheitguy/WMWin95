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
from win95lx.control_panel.held_repeat import HeldRepeat


class YearWindow(SimpleNamespace):
    enter_year=DateTimeWindow.enter_year
    finish_year=DateTimeWindow.finish_year
    year_spin=DateTimeWindow.year_spin
    focus_changed=DateTimeWindow.focus_changed
    year_clipboard=DateTimeWindow.year_clipboard
    year_position=DateTimeWindow.year_position
    year_focus_in=DateTimeWindow.year_focus_in
    year_focus_out=DateTimeWindow.year_focus_out
    year_grab_broken=DateTimeWindow.year_grab_broken
    year_event_after=DateTimeWindow.year_event_after


class YearUiTests(TestCase):
    def window(self):
        return YearWindow(year_entry=YearEdit('1997'),year_focused=False,
            year_paste_generation=0,year_closed=False,year_view_start=0,
            year_finishing=False,year_error_active=False,
            year_window_focused=True,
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
    def pointer_window(self):
        w=self.window();w.shell=SimpleNamespace(font=SimpleNamespace(width=lambda text:len(text)*6))
        w.hits=[((115,79,63,21),('year',)),((178,79,16,10),('year-step',1))]
        w.contains=DateTimeWindow.contains;w.year_dragging=False;w.pressed=None
        w.year_repeat=HeldRepeat(w.year_spin,Mock(return_value=1),Mock())
        return w
    def event(self,x,state=0,kind=Gdk.EventType.BUTTON_PRESS):
        return SimpleNamespace(button=1,x=x,y=85,state=state,type=kind)
    def test_drag_last_two_digits_matches_native_selection(self):
        w=self.pointer_window();DateTimeWindow.press(w,None,self.event(130))
        DateTimeWindow.motion(w,None,self.event(142));DateTimeWindow.release(w,None,self.event(142))
        self.assertEqual((w.year_entry.anchor,w.year_entry.cursor),(2,4));self.assertFalse(w.year_dragging)
        w.controller.preview_date.assert_not_called()
    def test_reverse_drag_keeps_active_left_endpoint(self):
        w=self.pointer_window();DateTimeWindow.press(w,None,self.event(142))
        DateTimeWindow.motion(w,None,self.event(118));DateTimeWindow.release(w,None,self.event(118))
        self.assertEqual((w.year_entry.anchor,w.year_entry.cursor),(4,0))
    def test_double_click_and_shift_click_match_native_anchor(self):
        w=self.pointer_window();DateTimeWindow.press(w,None,self.event(127,kind=Gdk.EventType._2BUTTON_PRESS))
        self.assertEqual((w.year_entry.anchor,w.year_entry.cursor),(0,4))
        DateTimeWindow.press(w,None,self.event(124,Gdk.ModifierType.SHIFT_MASK));DateTimeWindow.release(w,None,self.event(124))
        self.assertEqual((w.year_entry.anchor,w.year_entry.cursor),(0,1))
    def test_spinner_press_stages_then_release_previews_once(self):
        w=self.pointer_window();DateTimeWindow.press(w,None,self.event(184))
        w.controller.preview_date.assert_not_called();self.assertEqual(w.year_entry.text,'1998')
        DateTimeWindow.release(w,None,self.event(184));w.controller.preview_date.assert_called_once_with(datetime(1998,11,4,14,12,30),mark_changed=True)
        self.assertIsNone(w.year_repeat.command)
    def test_synthetic_double_press_does_not_add_an_extra_spinner_step(self):
        w=self.pointer_window();DateTimeWindow.press(w,None,self.event(184))
        DateTimeWindow.press(w,None,self.event(184,kind=Gdk.EventType._2BUTTON_PRESS))
        self.assertEqual(w.year_entry.text,'1998');self.assertEqual(w.controller.stage_date.call_count,1)
    def test_held_repeat_routes_elapsed_time_to_accelerated_model(self):
        w=self.window();w.enter_year();w.year_entry.text='2012';w.year_repeat=SimpleNamespace(elapsed=3.)
        DateTimeWindow.repeat_year(w,1);self.assertEqual(w.year_entry.text,'2020')
        self.assertEqual(w.controller.stage_date.call_args.args[0].year,2020);w.controller.preview_date.assert_not_called()
    def test_keyboard_arrow_remains_single_step_after_a_long_pointer_hold(self):
        w=self.window();w.enter_year();w.year_entry.text='2012';w.year_repeat=SimpleNamespace(elapsed=3.)
        self.key(w,'Up');self.assertEqual(w.year_entry.text,'2013');w.controller.preview_date.assert_not_called()
    def test_actual_focus_loss_stops_repeat_and_previews_current_year(self):
        w=self.pointer_window();w.year_repeat.start(1)
        with patch('win95lx.shell.window_activation.has_input_focus',return_value=False):w.year_focus_out()
        self.assertIsNone(w.year_repeat.command);self.assertFalse(w.year_dragging)
        w.controller.preview_date.assert_called_once_with(datetime(1998,11,4,14,12,30),mark_changed=True)
    def test_virtual_focus_out_does_not_stop_or_commit_tracking(self):
        w=self.pointer_window();w.year_repeat.start(1)
        with patch('win95lx.shell.window_activation.has_input_focus',return_value=True):w.year_focus_out()
        self.assertEqual(w.year_repeat.command,1);w.controller.preview_date.assert_not_called()
    def test_error_dialog_focus_out_cannot_recursively_preview(self):
        w=self.window();w.enter_year(select_all=True);w.year_entry.paste('2000');w.year_error_active=True
        with patch('win95lx.shell.window_activation.has_input_focus',return_value=False):w.year_focus_out()
        w.controller.preview_date.assert_not_called();self.assertTrue(w.year_focused)
    def test_preview_error_focus_callback_is_guarded_and_remains_retryable(self):
        w=self.window();w.enter_year(select_all=True);w.year_entry.paste('2000')
        w.controller.preview_date.side_effect=OSError('Clock denied')
        w.error=lambda error:w.year_focus_out()
        with patch('win95lx.shell.window_activation.has_input_focus',return_value=False):self.assertFalse(w.finish_year())
        self.assertEqual(w.controller.preview_date.call_count,1);self.assertTrue(w.year_focused);self.assertFalse(w.year_finishing)
        w.controller.preview_date.side_effect=None;self.assertTrue(w.finish_year())
    def test_pointer_capture_break_commits_once_and_retains_focused_year(self):
        w=self.pointer_window();w.year_repeat.start(1)
        with patch('win95lx.shell.window_activation.has_input_focus',return_value=True):
            w.year_grab_broken(None,SimpleNamespace(keyboard=False));w.year_grab_broken(None,SimpleNamespace(keyboard=False))
        self.assertEqual(w.controller.preview_date.call_count,1);self.assertIsNone(w.year_repeat.command);self.assertTrue(w.year_focused)
    def test_keyboard_grab_break_does_not_cancel_pointer_capture(self):
        w=self.pointer_window();w.year_repeat.start(1);w.year_grab_broken(None,SimpleNamespace(keyboard=True))
        self.assertEqual(w.year_repeat.command,1);w.controller.preview_date.assert_not_called()
    def test_focus_return_restores_caret_without_select_all(self):
        w=self.window();w.focus_action=('year',)
        with patch('win95lx.shell.window_activation.has_input_focus',return_value=True):w.year_focus_in()
        self.assertTrue(w.year_focused);self.assertEqual(w.year_entry.selection,[0,0]);w.year_caret.refresh.assert_called_once_with(reset=True)
    def test_closed_input_ignores_late_focus_events(self):
        w=self.pointer_window();w.year_repeat.start(1);DateTimeWindow.close_year_input(w)
        w.year_focus_out();w.year_focus_in();w.year_grab_broken(None,SimpleNamespace(keyboard=False))
        self.assertTrue(w.year_closed);self.assertTrue(w.year_repeat.closed);w.controller.preview_date.assert_not_called()
    def test_virtual_focus_in_does_not_reactivate_year_or_caret(self):
        w=self.window();w.focus_action=('year',)
        with patch('win95lx.shell.window_activation.has_input_focus',return_value=False):w.year_focus_in()
        self.assertFalse(w.year_focused);self.assertFalse(w.year_window_focused)
    def test_real_gdk_grab_union_keyboard_flag_is_respected(self):
        w=self.pointer_window();w.year_repeat.start(1);event=Gdk.Event.new(Gdk.EventType.GRAB_BROKEN)
        event.grab_broken.keyboard=True;w.year_event_after(None,event)
        self.assertEqual(w.year_repeat.command,1);w.controller.preview_date.assert_not_called()
    def test_event_after_cancels_tracking_once_even_if_specialized_signal_was_consumed(self):
        w=self.pointer_window();w.year_repeat.start(1);event=Gdk.Event.new(Gdk.EventType.GRAB_BROKEN)
        event.grab_broken.keyboard=False
        with patch('win95lx.shell.window_activation.has_input_focus',return_value=True):
            w.year_event_after(None,event);w.year_grab_broken(None,event)
        self.assertIsNone(w.year_repeat.command);self.assertEqual(w.controller.preview_date.call_count,1)
    def test_event_after_does_not_intercept_ordinary_pointer_events(self):
        w=self.pointer_window();w.year_repeat.start(1)
        w.year_event_after(None,SimpleNamespace(type=Gdk.EventType.MOTION_NOTIFY))
        self.assertEqual(w.year_repeat.command,1);w.controller.preview_date.assert_not_called()
