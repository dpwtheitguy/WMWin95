"""Run reuses its GTK window. Test real-XID policy separately from the XTest gates."""
import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch


class RunFocusTests(unittest.TestCase):
    def setUp(self):
        try:
            import cairo
            import gi
        except ImportError:
            self.skipTest('The Run host requires Pycairo and GTK')
        gi.require_version('Gtk', '3.0')
        gi.require_version('Gdk', '3.0')
        from win95lx.shell.run_surface import RunSurface
        self.cls = RunSurface
        self.dock = Mock(stacking=NS(root=935, has_input_focus=lambda: True), retained_start_focus=False)
        self.shell = NS(taskbar_layer=self.dock, get_mapped=lambda: True, area=Mock(),
                        state=NS(active=NS(kind='display'), dialog=None),
                        run_dialog=NS(executed=True, text='control desk.cpl'))
        self.host = Mock(shell=self.shell, closing=False, pressed=('dialog-submit',),
                         drag=(1, 2, 3, 4))
        self.host.get_mapped.return_value = True
        self.host.get_window.return_value.get_xid.return_value = 222
        self.host._finish_focus.side_effect = lambda: RunSurface._finish_focus(self.host)
        self.host._handoff_time.side_effect = lambda: RunSurface._handoff_time(self.host)

    def finish(self, *focus):
        self.host._input_xid.side_effect = focus
        with patch('gi.repository.Gtk.get_current_event_time', return_value=7331):
            self.cls.finished(self.host)

    def no_target(self):
        self.host.focus_desktop.assert_not_called()
        self.dock.get_window.return_value.focus.assert_not_called()
        self.assertFalse(self.dock.retained_start_focus)

    def test_run_owns_input_then_root_reversion(self):
        self.finish(222, 935)
        self.host.hide.assert_called_once()
        self.host.get_display.return_value.sync.assert_called_once()
        self.host.focus_desktop.assert_called_once_with(7331)
        self.assertFalse(self.dock.retained_start_focus)
        self.assertIsNone(self.host.pressed)
        self.assertIsNone(self.host.drag)

    def test_both_neutral_targets_and_legacy_closing_xid(self):
        for xid in (0, 1, 222):
            with self.subTest(xid=xid):
                self.host.focus_desktop.reset_mock()
                self.finish(222, xid)
                self.host.focus_desktop.assert_called_once_with(7331)

    def test_never_steal_foreign_or_unqueryable_focus(self):
        for executed in (True, False):
            self.shell.run_dialog.executed = executed
            for pair in ((811, 935), (222, 811), (None, 935), (222, None)):
                with self.subTest(executed=executed, focus=pair):
                    self.finish(*pair)
                    self.no_target()

    def test_existing_canvas_must_match_the_command(self):
        for text in ('notepad', 'calc', 'control', 'control main.cpl', 'unrecognized'):
            with self.subTest(text=text):
                self.shell.run_dialog.text = text
                self.finish(222, 935)
                self.no_target()
        self.shell.state.active = None
        self.shell.run_dialog.text = 'desk.cpl'
        self.finish(222, 935)
        self.no_target()

    def test_failed_command_is_still_editable(self):
        self.shell.state.dialog = 'run'
        self.finish()
        self.host.hide.assert_not_called()
        self.host.area.queue_draw.assert_called_once()
        self.no_target()

    def test_cancel_when_owned_preserves_taskbar_policy(self):
        self.shell.run_dialog.executed = False
        self.finish(222, 935)
        self.dock.get_window.return_value.focus.assert_called_once_with(7331)
        self.assertTrue(self.dock.retained_start_focus)
        self.host.focus_desktop.assert_not_called()

    def test_shutdown_or_hidden_run_cannot_take_input(self):
        self.host.closing = True
        self.finish(222, 935)
        self.host.closing = False
        self.shell.get_mapped = lambda: False
        self.finish(222, 935)
        self.shell.get_mapped = lambda: True
        self.host.get_mapped.return_value = False
        self.finish()
        self.no_target()

    def test_flat_shell_hits_latest_first_and_half_open(self):
        self.host.hits = [(12, 15, 42, 10, ('field',)), (20, 20, 8, 8, ('ok',))]
        for x, y, expected in ((19, 20, ('field',)), (20, 20, ('ok',)),
                               (27, 27, ('ok',)), (28, 27, None), (27, 28, None)):
            self.assertEqual(self.cls.target(self.host, x, y), expected)

    def test_never_request_server_time_without_property_events(self):
        from gi.repository import GdkX11
        self.host.get_window.return_value.get_events.return_value = 0
        self.host._input_xid.side_effect = (222, 935)
        with patch('gi.repository.Gtk.get_current_event_time', return_value=0), \
                patch.object(GdkX11, 'x11_get_server_time') as get_time:
            self.cls.finished(self.host)
        self.host.hide.assert_called_once()
        get_time.assert_not_called()
        self.no_target()

    def test_idle_focus_uses_server_time_before_hiding(self):
        from gi.repository import Gdk, GdkX11
        self.host.get_window.return_value.get_events.return_value = Gdk.EventMask.PROPERTY_CHANGE_MASK
        self.host._input_xid.side_effect = (222, 935)

        def timestamp(window):
            self.host.hide.assert_not_called()
            self.assertIs(window, self.host.get_window.return_value)
            return 4598

        with patch('gi.repository.Gtk.get_current_event_time', return_value=0), \
                patch.object(GdkX11, 'x11_get_server_time', side_effect=timestamp):
            self.cls.finished(self.host)
        self.host.focus_desktop.assert_called_once_with(4598)

    def test_zero_server_time_is_never_forwarded(self):
        from gi.repository import Gdk, GdkX11
        self.host.get_window.return_value.get_events.return_value = Gdk.EventMask.PROPERTY_CHANGE_MASK
        self.host._input_xid.side_effect = (222, 935)
        with patch('gi.repository.Gtk.get_current_event_time', return_value=0), \
                patch.object(GdkX11, 'x11_get_server_time', return_value=0):
            self.cls.finished(self.host)
        self.no_target()

    def test_stale_cancel_never_leaves_retained_taskbar_focus(self):
        self.shell.run_dialog.executed = False
        self.dock.stacking.has_input_focus = lambda: False
        self.finish(222, 935)
        self.dock.get_window.return_value.focus.assert_called_once_with(7331)
        self.assertFalse(self.dock.retained_start_focus)
        self.dock.set_accept_focus.assert_called_with(False)
