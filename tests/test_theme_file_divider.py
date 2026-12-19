"""Plus 95 Save/Open, 96 dpi. Direct hits and motion feedback use different points."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import sys
import unittest

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from win95lx.apps.file_report import FileReport, Viewport, header_divider_cursor


class HeaderDividerTests(unittest.TestCase):
    def setUp(self):
        self.view = Viewport.calculate((120, 60, 120, 120), 13, 17)

    def test_zero_width_and_scrollbar_transition(self):
        self.assertEqual((self.view.width, self.view.height, self.view.page), (388, 118, 5))
        for column, delta, result in [
            (0, -20, (0, 60, 120, 120)),
            (1, -30, (120, 0, 120, 120)),
        ]:
            with self.subTest(column=column):
                hidden = Viewport.calculate(self.view.resized(column, delta), 13, 17)
                self.assertEqual(hidden.widths, result)
                self.assertEqual((hidden.width, hidden.height, hidden.page), (388, 134, 6))
                self.assertEqual(hidden.resized(column, self.view.widths[column]), self.view.widths)
        self.assertEqual(self.view.resized(3, 10000)[3], 4096)

    def test_direct_hits_and_scroll_offset(self):
        hidden = Viewport.calculate((120, 0, 120, 120), 13, 17)
        for y in (0, 8, 16):
            for offset in (0, 20):
                for delta in range(-12, 12):
                    x = 120 - offset + delta
                    inside = -8 <= delta < 8
                    self.assertEqual(self.view.divider(x, y, offset), 0 if inside else None)
                    target = 0 if delta <= 0 else 1
                    self.assertEqual(hidden.divider(x, y, offset), target if inside else None)
                    self.assertIsNone(self.view.divider(x, 17, offset))
        self.assertIsNone(self.view.divider(388, 16, 32))
        self.assertEqual(self.view.divider(387, 16, 32), 3)

    def test_collapsed_double_click_keeps_width(self):
        from gi.repository import Gdk
        for column, widths, x in [(0, (0, 60, 120, 120), 4), (1, (120, 0, 120, 120), 125)]:
            with self.subTest(column=column):
                actions = []
                obj = FileReport.__new__(FileReport)
                obj.viewport = Viewport.calculate(widths, 13, 17)
                obj.x = 0
                obj.end = lambda: None
                obj.view = SimpleNamespace(grab_focus=lambda: actions.append('focus'))
                obj.autofit = lambda i: actions.append(i)
                event = SimpleNamespace(x=x, y=8, button=1, type=Gdk.EventType.DOUBLE_BUTTON_PRESS)
                self.assertTrue(obj.press(event))
                self.assertEqual(actions, ['focus'])
                self.assertEqual(obj.viewport.widths[column], 0)

    def test_sweep_direction_and_vertical_recheck(self):
        # Native screen x 230 corresponds to client x 112 at the default origin.
        obj = FileReport.__new__(FileReport)
        obj.viewport = self.view
        obj.x = 0
        obj.last_header_point = None
        seen = []
        obj.cursor = seen.append
        for x, y in [(113, 8), (112, 8), (111, 8), (110, 8),
                     (111, 8), (112, 8), (112, 9)]:
            obj.update_grip(x, y)
        self.assertEqual(seen, [1, 1, 1, 0, 0, 0, 1])
        obj.viewport = Viewport.calculate((0, 60, 120, 120), 13, 17)
        self.assertEqual([obj.grip(x, 8) for x in (0, 1, 7, 8)], [1, 2, 2, 0])

    def test_absent_or_untrusted_asset_never_reaches_the_decoder(self):
        with TemporaryDirectory() as tmp:
            for hidden, filename in [(False, 'comctl32-header-divider.png'),
                                     (True, 'comctl32-header-divider-open.png')]:
                folder = Path(tmp)
                self.assertIsNone(header_divider_cursor(None, folder, hidden))
                header_divider_cursor.cache_clear()
                (folder / filename).write_bytes(b'x' * 65536)
                self.assertIsNone(header_divider_cursor(None, folder, hidden))
        header_divider_cursor.cache_clear()
