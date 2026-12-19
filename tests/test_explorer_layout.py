import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.shell.explorer_layout import IE4Metrics
from win95lx.shell.window_caption import CaptionMetrics


class ExplorerLayoutTests(unittest.TestCase):
    def test_stock_native_child_bounds(self):
        layout=IE4Metrics().layout(100,65,512,461)
        self.assertEqual(layout.menu,(104,87,504,24))
        self.assertEqual(layout.toolbar,(104,111,504,46))
        self.assertEqual(layout.address,(104,157,504,26))
        self.assertEqual(layout.view,(104,183,504,319))
        self.assertEqual(layout.interior,(106,185,500,315))
        self.assertEqual(layout.status,(104,502,504,20))

    def test_native_fonts_only_does_not_resize_viewport(self):
        layout=IE4Metrics(header_font_height=16,menu_font_height=15).layout(100,65,512,461)
        self.assertEqual(layout.interior,(106,185,500,315))

    def test_native_metrics_only_changes_top_and_bottom_independently(self):
        metrics=IE4Metrics(CaptionMetrics(width=23,height=23,icon_width=20,icon_height=20),20)
        layout=metrics.layout(100,65,512,466)
        self.assertEqual(layout.interior,(106,192,500,309))
        self.assertEqual(layout.status,(104,503,504,24))

    def test_combined_native_fonts_change_address_band_one_more_pixel(self):
        metrics=IE4Metrics(CaptionMetrics(width=23,height=23,icon_width=20,icon_height=20),21,15)
        layout=metrics.layout(100,65,512,466)
        self.assertEqual(layout.interior,(106,193,500,308))
        self.assertEqual(layout.address,(104,162,504,29))

    def test_nature_holdout_uses_wrapped_native_toolbar_height(self):
        layout=IE4Metrics(header_font_height=16,menu_font_height=12,
                          status_font_height=12,toolbar_button_height=55).layout(100,65,512,461)
        self.assertEqual(layout.toolbar,(104,111,504,61))
        self.assertEqual(layout.interior,(106,200,500,300))

    def test_each_hidden_band_reclaims_its_own_space(self):
        metrics=IE4Metrics()
        for toolbar,address,top in ((True,True,183),(False,True,137),(True,False,157),(False,False,111)):
            v=metrics.layout(100,65,512,461,toolbar=toolbar,address_bar=address)
            self.assertEqual(v.view[1],top)
            self.assertEqual(v.view[1]+v.view[3],502)

    def test_viewport_size_and_translation_do_not_scale_controls(self):
        metrics=IE4Metrics()
        for x,y,w,h in ((0,0,800,600),(-4,-4,1288,728),(212,107,512,461)):
            v=metrics.layout(x,y,w,h)
            self.assertEqual(v.interior,(x+6,y+120,w-12,h-146))
            self.assertEqual([v.menu[3],v.toolbar[3],v.address[3],v.status[3]],[24,46,26,20])

    def test_short_client_is_empty_instead_of_negative(self):
        layout=IE4Metrics().layout(0,0,8,8)
        self.assertEqual(layout.interior[2:],(0,0))

    def test_invalid_realized_inputs_fail_before_painting(self):
        for value in (0,-1,129,True,1.5):
            with self.assertRaises(ValueError):IE4Metrics(header_font_height=value)
        with self.assertRaises(TypeError):IE4Metrics(caption=None)
        with self.assertRaises(ValueError):IE4Metrics().layout(0,0,7,100)
        with self.assertRaises(TypeError):IE4Metrics().layout(0,0,512,461,toolbar=1)


if __name__=='__main__':unittest.main()
