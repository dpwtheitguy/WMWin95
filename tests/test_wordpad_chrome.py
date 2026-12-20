"""Chrome contracts; actual native-region and guest input gates are separate."""
import ast
from copy import deepcopy
from pathlib import Path
import struct
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch
import cairo
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from win95lx.control_panel.menu_typography import heading_geometry, draw_heading, draw_band_edge
from win95lx.control_panel.status_bar import draw_wordpad_status
from win95lx.control_panel.wordpad_colors import draw_editor_bottom
from win95lx.control_panel.theme_appearance import appearance, DEFAULT_COLORS
from win95lx.shell.widgets import Painter
from win95lx.shell.window_caption import draw_frame_edges


class Font:
    height = 13
    def width(self, text):
        return {'File': 16, 'Edit': 18, 'Format': 32}.get(text, len(text) * 4)
    def glyph(self, char):
        return 4, ((0, 0),)


def pixel(image, x, y):
    image.flush()
    n = struct.unpack_from('=I', image.get_data(), y * image.get_stride() + x * 4)[0]
    return n >> 16 & 255, n >> 8 & 255, n & 255


class WordPadChrome(unittest.TestCase):
    def setUp(self):
        self.old_values = deepcopy(appearance.values)
        self.old_state = appearance.color_state
        appearance.color_state = None
        appearance.values['colors'] = deepcopy(DEFAULT_COLORS)
        self.addCleanup(self.restore)
    def restore(self):
        appearance.values = self.old_values
        appearance.color_state = self.old_state
    def test_measured_heading_widths_and_font_height_centering(self):
        self.assertEqual(heading_geometry(Font(), '_File', 18), ('File', 0, 28, 2))
        self.assertEqual(heading_geometry(Font(), '_Edit', 18), ('Edit', 0, 30, 2))
        self.assertEqual(heading_geometry(Font(), 'F_ormat', 18), ('Format', 1, 44, 2))
        font = NS(height=14, width=lambda text: 17)
        self.assertEqual(heading_geometry(font, '_Edit', 18), ('Edit', 0, 29, 1))
    def test_band_does_not_extend_menu_color_into_toolbar_seam(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,40,20)
        painter=Painter(cairo.Context(image),Font())
        appearance.values['colors'].update(Menu=[1,2,3],ButtonFace=[4,5,6],ButtonShadow=[7,8,9])
        painter.fill(0,0,40,20,'Menu')
        draw_band_edge(painter,40,20)
        self.assertEqual(pixel(image,10,17),(1,2,3))
        self.assertEqual(pixel(image,10,18),(4,5,6))
        self.assertEqual(pixel(image,10,19),(7,8,9))
    def test_heading_invalid_geometry_is_rejected(self):
        for height in (True, 0, -1, 1.5):
            with self.assertRaises(ValueError):
                heading_geometry(Font(), '_File', height)
    def test_heading_uses_separate_menu_and_selection_roles(self):
        image = cairo.ImageSurface(cairo.FORMAT_RGB24, 40, 20)
        painter = Painter(cairo.Context(image), Font())
        with patch.object(painter, 'menu_text') as text, patch.object(painter, 'fill') as fill:
            draw_heading(painter, '_File', 28, 18, selected=True)
            self.assertEqual(fill.call_args.args, (0, 0, 28, 18, 'Hilight'))
            self.assertEqual(text.call_args.args, ('File', 6, 2, 'HilightText', 0))
    def test_disabled_heading_uses_embossed_system_ink(self):
        image = cairo.ImageSurface(cairo.FORMAT_RGB24, 40, 20)
        painter = Painter(cairo.Context(image), Font())
        with patch.object(painter, 'menu_text') as text:
            draw_heading(painter, '_File', 28, 18, enabled=False)
            self.assertEqual([call.args for call in text.call_args_list],
                             [('File', 7, 3, 'ButtonHilight', 0), ('File', 6, 2, 'GrayText', 0)])
    def test_frame_edges_preserve_client_pixels_and_use_active_border_ring(self):
        image = cairo.ImageSurface(cairo.FORMAT_RGB24, 100, 60)
        ctx = cairo.Context(image)
        ctx.set_source_rgb(18/255, 52/255, 86/255)
        ctx.paint()
        appearance.values['colors']['ActiveBorder'] = [1, 2, 3]
        appearance.values['colors']['InactiveBorder'] = [4, 5, 6]
        draw_frame_edges(Painter(ctx, Font()), 100, 60)
        self.assertEqual(pixel(image, 2, 20), (1, 2, 3))
        self.assertEqual(pixel(image, 20, 20), (18, 52, 86))
        self.assertEqual(pixel(image, 99, 0), (0, 0, 0))
        self.assertEqual(pixel(image, 0, 59), (0, 0, 0))
        draw_frame_edges(Painter(ctx, Font()), 100, 60, active=False)
        self.assertEqual(pixel(image, 2, 20), (4, 5, 6))
    def test_status_has_control_font_origin_and_native_pane_bounds(self):
        image = cairo.ImageSurface(cairo.FORMAT_RGB24, 592, 18)
        painter = Painter(cairo.Context(image), Font())
        with patch.object(painter, 'text') as text, patch.object(painter, 'bevel') as bevel:
            draw_wordpad_status(painter, 'For Help, press F1', 592)
            self.assertEqual(text.call_args.args, ('For Help, press F1', 4, 4, 'ButtonText'))
            self.assertEqual(text.call_args.kwargs, {})  # No system-status font override.
            self.assertEqual([call.args for call in bevel.call_args_list],
                             [(521, 3, 25, 15), (548, 3, 29, 15)])
    def test_editor_bottom_replaces_gtk_corner_blends_with_native_roles(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,100,5);p=Painter(cairo.Context(image),Font())
        appearance.values['colors'].update(ButtonFace=[10,11,12],ButtonLight=[1,2,3],ButtonShadow=[4,5,6],ButtonHilight=[7,8,9])
        draw_editor_bottom(p,100,4)
        self.assertEqual(pixel(image,0,4),(4,5,6));self.assertEqual(pixel(image,50,4),(1,2,3));self.assertEqual(pixel(image,99,4),(7,8,9))
    def test_warm_chrome_does_not_read_assets(self):
        image = cairo.ImageSurface(cairo.FORMAT_RGB24, 100, 60)
        painter = Painter(cairo.Context(image), Font())
        with patch.object(Path, 'read_bytes', side_effect=AssertionError('paint I/O')):
            draw_frame_edges(painter, 100, 60)
            draw_wordpad_status(painter, 'For Help, press F1', 100)
            draw_heading(painter, '_File', 28, 18)
    def test_native_caption_and_status_do_not_expose_dirty_markers(self):
        source = Path(__file__).resolve().parents[1] / 'src/win95lx/apps/wordpad.py'
        tree = ast.parse(source.read_text())
        node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == 'update_title')
        scope = {}
        exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])), str(source), 'exec'), scope)
        titles, statuses = [], []
        owner = NS(snapshot=lambda: ['edited'], saved=[], path=None, set_title=titles.append,
                   status_label=NS(set_text=statuses.append))
        scope['update_title'](owner)
        self.assertTrue(owner.dirty)
        self.assertEqual(titles, ['Document - WordPad'])
        self.assertEqual(statuses, ['For Help, press F1'])


if __name__ == '__main__':
    unittest.main()
