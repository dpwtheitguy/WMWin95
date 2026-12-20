"""Qualified coverage must follow Cairo's actual fill rule and clip holes."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
import cairo
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from win95lx.assets.live_regions import LiveContext
from win95lx.control_panel.theme_appearance import appearance, DEFAULT_COLORS
from win95lx.control_panel.system_colors import SystemColors
from win95lx.shell.widgets import Painter
from win95lx.shell.window_caption import draw_frame_edges


def alpha(context, x, y):
    mask = context.region.mask
    mask.flush()
    return bytes(mask.get_data())[y * mask.get_stride() + x]


class LiveClip(unittest.TestCase):
    def test_bounded_clip_hole_tracks_device_origin_and_later_translation(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,30,20);native=cairo.Context(image)
        native.translate(4,5);context=LiveContext(native,10,8,origin=(4,5))
        context.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        context.rectangle(0,0,10,8);context.rectangle(2,2,6,4);context.clip()
        context.set_source_rgb(1,1,1);context.qualify();context.paint()
        self.assertEqual(alpha(context,0,0),255);self.assertEqual(alpha(context,4,3),0)
        context.reset_clip();context.translate(1,0);context.set_source_rgb(1,1,1)
        context.qualify();context.rectangle(3,3,1,1);context.fill()
        self.assertEqual(alpha(context,4,3),255)
    def test_region_origin_rejects_noninteger_or_ambiguous_coordinates(self):
        native=cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24,10,8))
        for origin in ((True,0),(1.5,0),(0,),[0,0],'00'):
            with self.assertRaises(ValueError):LiveContext(native,10,8,origin=origin)
    def context(self, inherited=False):
        surface = cairo.ImageSurface(cairo.FORMAT_RGB24, 30, 20)
        native = cairo.Context(surface)
        if inherited:
            native.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        return LiveContext(native, 30, 20)
    def test_even_odd_clip_hole_excludes_client_coverage(self):
        context = self.context()
        context.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        context.rectangle(0, 0, 30, 20)
        context.rectangle(4, 4, 22, 12)
        context.clip()
        context.set_source_rgb(1, 1, 1)
        context.qualify()
        context.paint()
        self.assertEqual(alpha(context, 2, 10), 255)
        self.assertEqual(alpha(context, 15, 10), 0)
    def test_inherited_fill_rule_is_mirrored(self):
        context = self.context(inherited=True)
        self.assertEqual(context.tags.get_fill_rule(), cairo.FILL_RULE_EVEN_ODD)
    def test_save_restore_keeps_both_fill_rule_stacks(self):
        context = self.context()
        context.save()
        context.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        context.restore()
        self.assertEqual(context.native.get_fill_rule(), cairo.FILL_RULE_WINDING)
        self.assertEqual(context.tags.get_fill_rule(), cairo.FILL_RULE_WINDING)
    def test_actual_frame_never_qualifies_client_art(self):
        old_values, old_state = appearance.values, appearance.color_state
        try:
            appearance.values = deepcopy(appearance.values)
            appearance.values['colors'] = deepcopy(DEFAULT_COLORS)
            appearance.values['colors'].update(ButtonFace=[112, 112, 112],
                                                ButtonShadow=[72, 72, 72],
                                                ButtonHilight=[184, 184, 184])
            appearance.color_state = SystemColors.prepare(appearance.values['colors'], {})
            context = self.context()
            draw_frame_edges(Painter(context, None), 30, 20)
            self.assertEqual(alpha(context, 2, 10), 255)
            self.assertEqual(alpha(context, 15, 10), 0)
        finally:
            appearance.values, appearance.color_state = old_values, old_state


if __name__ == '__main__':
    unittest.main()
