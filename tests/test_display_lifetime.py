"""A second Display activation must preserve the live sheet and its pending edits."""
from copy import deepcopy
import os
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.environ.get('WIN95LX_SOURCE_ROOT', str(Path(__file__).resolve().parents[1] / 'src')))
from win95lx.control_panel import background, display_body, screen_saver
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.app import Shell
from win95lx.shell.model import DesktopState


class DisplayLifetime(unittest.TestCase):
    def replace(self, item):
        result = item.start()
        self.addCleanup(item.stop)
        return result

    def setUp(self):
        self.replace(patch.object(appearance, 'values', deepcopy(appearance.values)))
        self.replace(patch.object(appearance, 'color_state', None))
        self.replace(patch('win95lx.shell.app.play_event'))
        self.host = self.replace(patch('win95lx.apps.screensaver_host.host_for')).return_value
        self.errors = self.replace(patch.object(display_body, 'show_error'))
        self.replace(patch.object(display_body, 'image'))
        self.replace(patch.dict(display_body._CACHE, {}, clear=True))
        screen = NS(get_width=lambda: 800, get_height=lambda: 600)
        sh = self.shell = NS(
            state=DesktopState(), area=Mock(), menu_path=[], popup=None, desktop_focus=True,
            assets=Path('unused'), get_screen=lambda: screen, resize_to_display=Mock(),
            reset_display_combos=Mock(), wallpaper_max_scroll=0, display_preferences=object(),
            wallpaper=NS(name='(None)', names=['(None)'], mode=background.MODES[0], pattern=None, pattern_rows=()),
            background_frame=object(), background_enabled=object(), settings_frame=object(),
            screen_saver_frame=object(), display_tab='background')
        sh.open = Shell.open.__get__(sh)
        sh.action = Shell.action.__get__(sh)
        self.frames = {'background': sh.background_frame, 'settings': sh.settings_frame,
                       'saver': screen_saver.frame_for(sh)}
        for kind, frame in self.frames.items():
            display_body._CACHE[frame, kind] = NS()
        display_body._CACHE[sh.background_enabled, 'background'] = NS()

    def paint_snapshot(self, kind):
        frame = self.frames[kind]
        display_body.draw(Mock(), frame, 100, 65, self.shell, kind)
        return display_body._CACHE[frame, kind].preview_snapshot

    @staticmethod
    def change_colors():
        appearance.values['colors'] = dict(appearance.values['colors'], Background=[11, 12, 13])

    def test_reopen_existing_keeps_tab_selection_edits_and_host(self):
        sh = self.shell
        sh.open('display')
        win = sh.state.active
        first = self.paint_snapshot('settings')
        sh.display_tab, sh.resolution_focus = 'settings', 253
        sh.pending_resolution = (640, 480)
        sh.pending_wallpaper = 'user choice'
        pending = sh.pending_display = object()
        self.change_colors()
        win.minimized = True
        sh.state.open('computer')
        sh.open('display')
        self.assertIs(sh.state.active, win)
        self.assertFalse(win.minimized)
        self.assertEqual((sh.display_tab, sh.resolution_focus), ('settings', 253))
        self.assertEqual(sh.pending_resolution, (640, 480))
        self.assertEqual(sh.pending_wallpaper, 'user choice')
        self.assertIs(sh.pending_display, pending)
        self.assertIs(self.paint_snapshot('settings'), first)
        self.assertIs(self.paint_snapshot('saver'), first)
        self.host.cancel.assert_called_once_with()

    def test_page_entry_and_sheet_creation_have_distinct_lifetimes(self):
        sh = self.shell
        sh.open('display')
        win = sh.state.active
        entry = self.paint_snapshot('background')
        created = sh._display_monitor_initial
        self.change_colors()
        sh.open('display')
        self.assertIs(self.paint_snapshot('background'), entry)
        self.assertIs(self.paint_snapshot('settings'), created)
        self.assertIs(self.paint_snapshot('saver'), created)
        new_entry = self.paint_snapshot('background')
        self.assertIsNot(new_entry, entry)
        self.assertIs(new_entry[0], appearance.values['colors'])
        sh.state.close()
        sh.open('display')
        self.assertIsNot(sh.state.active, win)
        self.assertIsNot(sh._display_monitor_initial, created)
        self.assertIs(self.paint_snapshot('settings')[0], appearance.values['colors'])
        self.assertEqual(self.host.cancel.call_count, 2)

    def test_failed_tray_open_cannot_select_settings_on_active_sheet(self):
        sh = self.shell
        sh.open('display')
        win = sh.state.active
        entry = self.paint_snapshot('background')
        created = sh._display_monitor_initial
        self.change_colors()
        missing = sh.screen_saver_frame, 'saver'
        old = display_body._CACHE.pop(missing)
        prior = list(display_body._CACHE.items())
        with patch.object(display_body, 'prepare', side_effect=ValueError('invalid plane')):
            sh.action(('display-tray-open',))
        self.errors.assert_called_once()
        self.assertIs(sh.state.active, win)
        self.assertEqual(sh.display_tab, 'background')
        self.assertIs(self.paint_snapshot('background'), entry)
        self.assertEqual(list(display_body._CACHE.items()), prior)
        display_body._CACHE[missing] = old
        sh.action(('display-tray-open',))
        self.assertIs(sh.state.active, win)
        self.assertEqual(sh.display_tab, 'settings')
        self.assertIs(self.paint_snapshot('settings'), created)

    def test_failed_new_sheet_then_retry_uses_latest_palette(self):
        sh = self.shell
        old = sh.settings_frame
        sh.settings_frame = None
        sh.action(('display-tray-open',))
        self.errors.assert_called_once()
        self.assertEqual(sh.state.windows, [])
        self.assertEqual(sh.display_tab, 'background')
        self.assertFalse(hasattr(sh, '_display_monitor_initial'))
        self.host.cancel.assert_not_called()
        self.change_colors()
        sh.settings_frame = old
        self.assertIs(sh.open('display'), sh.state.active)
        self.assertIs(self.paint_snapshot('saver')[0], appearance.values['colors'])

    def test_explicit_tray_tab_stops_preview_without_cancelling_host(self):
        sh = self.shell
        sh.open('display')
        sh.display_tab = 'screensaver'
        sh.action(('display-tray-open',))
        self.assertEqual(sh.display_tab, 'settings')
        self.host.stop_preview.assert_called_once_with()
        self.host.cancel.assert_called_once_with()
        sh.resolution_focus = 321
        sh.action(('display-tray-open',))
        self.assertEqual(sh.resolution_focus, 321)


if __name__ == '__main__':
    unittest.main()
