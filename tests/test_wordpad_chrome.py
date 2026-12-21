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
from win95lx.control_panel.menu_typography import heading_geometry, heading_padding,ALPHABET,draw_heading, draw_band_edge
from win95lx.control_panel.status_bar import draw_wordpad_status
from win95lx.control_panel.wordpad_colors import draw_editor_bottom,draw_toolbar_button_border
from win95lx.control_panel.theme_appearance import appearance, DEFAULT_COLORS
from win95lx.shell.widgets import Painter
from win95lx.shell.window_caption import draw_frame_edges


class Font:
    height = 13
    def width(self, text):
        return {'File': 16, 'Edit': 18, 'Format': 32,ALPHABET:323}.get(text, len(text) * 4)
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
    def test_toolbar_inner_edge_follows_face_when_light_contrasts(self):
        appearance.values['colors'].update(ButtonFace=[176,224,160],ButtonLight=[192,192,192],ButtonHilight=[216,240,208])
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,23,22)
        draw_toolbar_button_border(Painter(cairo.Context(image),Font()))
        ring={(1+x,1)for x in range(20)}|{(1,1+y)for y in range(19)}
        self.assertEqual(len(ring),38)
        self.assertEqual({pixel(image,x,y)for x,y in ring},{(176,224,160)})
        self.assertEqual(pixel(image,0,0),(216,240,208))

    def test_toolbar_pressed_border_preserves_shared_sunken_pixels(self):
        appearance.values['colors'].update(ButtonFace=[1,2,3],ButtonLight=[4,5,6],ButtonHilight=[7,8,9],ButtonShadow=[10,11,12])
        expected=cairo.ImageSurface(cairo.FORMAT_RGB24,23,22)
        actual=cairo.ImageSurface(cairo.FORMAT_RGB24,23,22)
        Painter(cairo.Context(expected),Font()).bevel(0,0,23,22,True)
        draw_toolbar_button_border(Painter(cairo.Context(actual),Font()),True)
        expected.flush();actual.flush()
        self.assertEqual(bytes(actual.get_data()),bytes(expected.get_data()))

    def test_measured_heading_widths_and_font_height_centering(self):
        self.assertEqual(heading_geometry(Font(), '_File', 18), ('File', 0, 28, 2))
        self.assertEqual(heading_geometry(Font(), '_Edit', 18), ('Edit', 0, 30, 2))
        self.assertEqual(heading_geometry(Font(), 'F_ormat', 18), ('Format', 1, 44, 2))
        font = NS(height=14, width=lambda text:322 if text==ALPHABET else 17)
        self.assertEqual(heading_geometry(font, '_Edit', 18), ('Edit', 0, 29, 1))
    def test_wider_menu_font_changes_both_margin_and_item_width(self):
        font=NS(height=15,width=lambda text:409 if text==ALPHABET else 22)
        self.assertEqual(heading_padding(font),8)
        self.assertEqual(heading_geometry(font,'_File',18),('File',0,38,1))
    def test_prepared_padding_avoids_alphabet_measurement_during_paint(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,40,20)
        painter=Painter(cairo.Context(image),Font())
        with patch.object(painter.font,'width',side_effect=lambda text:(_ for _ in()).throw(AssertionError('warm alphabet measurement'))if text==ALPHABET else 16),patch.object(painter,'menu_text'):
            draw_heading(painter,'_File',28,18,padding=6)
    def test_native_menu_underline_follows_font_ascent(self):
        font=NS(height=15,ascent=12,width=lambda text:373 if text==ALPHABET else {'File':19,'F':7}.get(text,0))
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,40,20)
        painter=Painter(cairo.Context(image),Font())
        with patch.object(appearance,'font',return_value=font),patch.object(painter,'text'),patch.object(painter,'fill')as fill:
            draw_heading(painter,'_File',33,18)
            self.assertEqual(fill.call_args.args,(7,14,7,1,'MenuText'))
    def test_other_menu_text_consumers_retain_legacy_baseline_until_migrated(self):
        font=NS(height=17,ascent=13,width=lambda text:6*len(text))
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,40,20)
        painter=Painter(cairo.Context(image),Font())
        with patch.object(appearance,'font',return_value=font),patch.object(painter,'text'),patch.object(painter,'fill')as fill:
            painter.menu_text('File',0,0,'MenuText',0)
            self.assertEqual(fill.call_args.args,(0,12,6,1,'MenuText'))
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


class WordPadSizeSelection(unittest.TestCase):
    def method(self):
        source=Path(__file__).resolve().parents[1]/'src/win95lx/apps/wordpad.py'
        tree=ast.parse(source.read_text())
        node=next(n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name=='sync_formatting')
        namespace={};exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(source),'exec'),namespace)
        return namespace['sync_formatting']
    def test_known_size_selects_model_row_without_replacing_entry_text(self):
        from unittest.mock import Mock
        size=Mock();owner=NS(syncing=False,format_buttons={},pending_style=NS(half_points=20),point_sizes=(8,9,10,11),size=size)
        self.method()(owner)
        size.set_active.assert_called_once_with(2)
        size.get_child.assert_not_called()
        self.assertFalse(owner.syncing)
    def test_custom_half_point_text_clears_stale_row_and_restores_sync_guard(self):
        from unittest.mock import Mock
        size=Mock();owner=NS(syncing=False,format_buttons={},pending_style=NS(half_points=37),point_sizes=(8,9,10,11),size=size)
        self.method()(owner)
        size.set_active.assert_called_once_with(-1)
        size.get_child().set_text.assert_called_once_with('18.5')
        self.assertFalse(owner.syncing)
        size.set_active.side_effect=RuntimeError('entry unavailable')
        with self.assertRaises(RuntimeError):self.method()(owner)
        self.assertFalse(owner.syncing)


class WordPadEditFocus(unittest.TestCase):
    def test_select_all_targets_focused_entry_and_preserves_document_selection(self):
        from unittest.mock import Mock
        class Entry:
            def __init__(self):self.select_region=Mock()
        source=Path(__file__).resolve().parents[1]/'src/win95lx/apps/wordpad.py'
        node=next(n for n in ast.walk(ast.parse(source.read_text()))if isinstance(n,ast.FunctionDef)and n.name=='select_all')
        namespace={'Gtk':NS(Editable=Entry)};exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(source),'exec'),namespace)
        entry=Entry();buffer=Mock();owner=NS(get_focus=lambda:entry,buffer=buffer)
        namespace['select_all'](owner)
        entry.select_region.assert_called_once_with(0,-1)
        buffer.select_range.assert_not_called()
        owner.get_focus=lambda:object()
        namespace['select_all'](owner)
        buffer.select_range.assert_called_once_with(buffer.get_end_iter(),buffer.get_start_iter())

class WordPadUnchangedSizeEntry(unittest.TestCase):
    def test_retyping_current_size_restores_row_without_formatting_document(self):
        from unittest.mock import Mock
        source=Path(__file__).resolve().parents[1]/'src/win95lx/apps/wordpad.py'
        node=next(n for n in ast.walk(ast.parse(source.read_text()))if isinstance(n,ast.FunctionDef)and n.name=='size_entered')
        namespace={};exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(source),'exec'),namespace)
        owner=NS(syncing=False,pending_style=NS(half_points=20),sync_formatting=Mock(),change_format=Mock())
        self.assertFalse(namespace['size_entered'](owner,NS(get_text=lambda:'10')))
        owner.sync_formatting.assert_called_once_with()
        owner.change_format.assert_not_called()
