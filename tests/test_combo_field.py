"""Closed-field safety and state logic; native comparison remains a separate gate."""
import struct
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import cairo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from win95lx.control_panel.combo_field import ComboField
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.widgets import Painter


class Font:
    height = 13

    def width(self, text):
        return len(text) * 6

    def glyph(self, char):
        return 6, ((0, 0),)


class ComboFieldTests(unittest.TestCase):
    def setUp(self):
        self.colors = appearance.color_snapshot()
        self.surface = cairo.ImageSurface(cairo.FORMAT_RGB24, 100, 40)
        self.cr = cairo.Context(self.surface)
        self.cr.set_source_rgb(.1, .2, .3)
        self.cr.paint()
        self.painter = Painter(self.cr, Font())
        self.field = ComboField((7, 5, 75, 21))

    def tearDown(self):
        appearance.restore_colors(self.colors, notify=False)

    def pixel(self, x, y):
        self.surface.flush()
        value = struct.unpack_from('=I', self.surface.get_data(),
                                   y * self.surface.get_stride() + 4 * x)[0]
        return ((value >> 16) & 255, (value >> 8) & 255, value & 255)

    def test_native_field_and_selection_geometry(self):
        self.assertEqual(self.field.client, (9, 7, 55, 17))
        self.assertEqual(self.field.selection, (10, 8, 53, 15))
        self.assertEqual(ComboField((21, 58, 362, 21)).selection,
                         (24, 61, 340, 15))

    def test_rejects_unqualified_or_invalid_geometry(self):
        for rect, arrow in (((0, 0, 75, 20), 16), ((0, 0, 23, 21), 16),
                            ((0, 0, True, 21), 16), ((0, 0, 75, 21), True),
                            ((0, 0, 75), 16), ((0, 0, 75, 21), 7)):
            with self.assertRaises(ValueError):
                ComboField(rect, arrow)

    def test_closed_selection_and_open_unselected_field(self):
        self.field.draw(self.painter, '', focused=True)
        self.assertEqual(self.pixel(20, 12), appearance.color('Hilight'))
        self.field.draw(self.painter, '', focused=True, expanded=True)
        self.assertEqual(self.pixel(20, 12), appearance.color('Window'))
        self.field.draw(self.painter, '', focused=False)
        self.assertEqual(self.pixel(20, 12), appearance.color('Window'))

    def test_fresh_colors_are_used_without_recreating_field(self):
        from win95lx.control_panel.theme_appearance import DEFAULT_COLORS
        custom = dict(DEFAULT_COLORS, Window=(12, 34, 56), Hilight=(78, 90, 123))
        appearance._install_colors(custom, None, notify=False)
        self.field.draw(self.painter, '', focused=False)
        self.assertEqual(self.pixel(20, 12), (12, 34, 56))
        self.field.draw(self.painter, '', focused=True)
        self.assertEqual(self.pixel(20, 12), (78, 90, 123))

    def test_long_label_cannot_escape_control_or_cover_arrow(self):
        self.surface.flush()
        before = bytes(self.surface.get_data())
        self.field.draw(self.painter, '')
        arrow_before = [self.pixel(x, y) for x in range(64, 80)
                        for y in range(7, 24)]
        self.field.draw(self.painter, 'X' * 200, focused=True)
        self.assertEqual(arrow_before, [self.pixel(x, y) for x in range(64, 80)
                                       for y in range(7, 24)])
        after = bytes(self.surface.get_data())
        for y in range(40):
            for x in range(100):
                if not (7 <= x < 82 and 5 <= y < 26):
                    offset = y * self.surface.get_stride() + x * 4
                    self.assertEqual(before[offset:offset + 4], after[offset:offset + 4])

    def test_warm_paint_has_no_file_reads_and_restores_clip(self):
        clip = self.cr.clip_extents()
        with patch.object(Path, 'read_bytes', side_effect=AssertionError('paint I/O')):
            self.field.draw(self.painter, 'January')
        self.assertEqual(self.cr.clip_extents(), clip)
        with patch.object(self.painter, 'text', side_effect=RuntimeError('font failed')):
            with self.assertRaises(RuntimeError):
                self.field.draw(self.painter, 'January')
        self.assertEqual(self.cr.clip_extents(), clip)

    def test_prepared_focus_is_used_only_for_closed_focused_field(self):
        from unittest.mock import Mock
        focus = Mock()
        self.field.draw(self.painter, 'January', focused=True,
                        focus_pattern=focus)
        focus.draw.assert_called_once_with(self.painter, 'January', 11, 9,
                                           (10, 8, 53, 15), (10, 8))
        focus.reset_mock()
        self.field.draw(self.painter, 'January', focused=True, expanded=True,
                        focus_pattern=focus)
        self.field.draw(self.painter, 'January', focus_pattern=focus)
        focus.draw.assert_not_called()


if __name__ == '__main__':
    unittest.main()
