"""Actual Cairo/GTK-filter boundary with translated semantic caption paint.

No display is needed here. Real guest captures separately verify the accessory
factory, input focus and lifetime; this exercises the final conversion boundary.
"""
import sys,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import cairo
from win95lx.assets.live_regions import LiveContext
from win95lx.control_panel.display_preferences import install_palette_filter
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.widgets import Painter,widget_painter

class Window:
    def connect(self,name,callback):self.before=callback
    def connect_after(self,name,callback):self.after=callback
    def get_allocated_width(self):return 24
    def get_allocated_height(self):return 16

class CaptionPaletteTests(unittest.TestCase):
    def setUp(self):
        self.window=Window();self.regions=[];self.palette=1
        install_palette_filter(self.window,lambda:self.palette,qualified_regions=lambda:self.regions,begin_frame=self.regions.clear)
        self.image=cairo.ImageSurface(cairo.FORMAT_RGB24,24,16);self.context=cairo.Context(self.image)
        old=appearance.color_state;self.addCleanup(lambda:setattr(appearance,'color_state',old))
        appearance.color_state=SimpleNamespace(dynamic=True,brushes={'ActiveTitle':(7,11,19)},display={'ActiveTitle':(7,11,19)},unqualified=frozenset())
    def white_conversion(self,image,palette):
        out=cairo.ImageSurface(cairo.FORMAT_RGB24,24,16);cr=cairo.Context(out);cr.set_source_rgb(1,1,1);cr.paint();return out
    def pixel(self,x,y):
        self.image.flush();off=y*self.image.get_stride()+x*4;data=self.image.get_data()
        return tuple(data[off+i]for i in ((2,1,0)if sys.byteorder=='little'else(1,2,3)))
    def caption(self):
        self.context.save();self.context.translate(4,5)
        cr=LiveContext(self.context,24,16);self.regions.append(cr.region);p=Painter(cr,None)
        p.fill(0,0,12,6,'ActiveTitle');p.fill(2,2,1,1,(3,5,13));self.context.restore()
    def after(self):
        with patch('win95lx.control_panel.display_preferences.color_surface',side_effect=self.white_conversion):
            self.window.after(self.window,self.context)
    def test_resolved_caption_survives_filter_at_child_translation_only(self):
        self.window.before(self.window,self.context);self.caption();self.after()
        for y in range(16):
            for x in range(24):
                expected=(7,11,19)if 4<=x<16 and 5<=y<11 and(x,y)!=(6,7)else(255,255,255)
                self.assertEqual(self.pixel(x,y),expected,(x,y))
    def test_bounded_role_mask_preserves_only_translated_qualified_operations(self):
        self.window.before(self.window,self.context)
        self.context.save();self.context.translate(4,5)
        cr=LiveContext(self.context,12,6,origin=(4,5));self.regions.append(cr.region)
        p=Painter(cr,None);p.fill(0,0,12,6,'ActiveTitle');p.fill(2,2,1,1,(3,5,13))
        self.context.restore();self.after()
        self.assertEqual((cr.region.mask.get_width(),cr.region.mask.get_height()),(12,6))
        for y in range(16):
            for x in range(24):
                expected=(7,11,19)if 4<=x<16 and 5<=y<11 and(x,y)!=(6,7)else(255,255,255)
                self.assertEqual(self.pixel(x,y),expected,(x,y))
    def test_many_color_frame_does_not_requantize_role_or_exempt_rgb_twin(self):
        appearance.color_state.brushes['ActiveTitle']=(191,167,159)
        appearance.color_state.display['ActiveTitle']=(191,167,159)
        self.window.before(self.window,self.context)
        for y in range(16):
            for x in range(24):
                index=y*24+x
                self.context.set_source_rgb((index%256)/255,(index//256)/255,((index*17)%256)/255)
                self.context.rectangle(x,y,1,1);self.context.fill()
        self.context.set_source_rgb(191/255,167/255,159/255)
        self.context.rectangle(20,12,1,1);self.context.fill()
        self.context.save();self.context.translate(4,5)
        cr=LiveContext(self.context,12,6,origin=(4,5));self.regions.append(cr.region)
        Painter(cr,None).fill(0,0,12,6,'ActiveTitle');self.context.restore()
        self.window.after(self.window,self.context)
        self.assertEqual(self.pixel(5,6),(191,167,159))
        self.assertEqual(self.pixel(20,12),(204,153,153))
    def child(self):
        return SimpleNamespace(get_toplevel=lambda:self.window,
            get_allocated_width=lambda:12,get_allocated_height=lambda:6)

    def test_widget_painter_bounds_and_later_ordinary_overlay(self):
        self.window.win95_register_qualified_region=self.regions.append
        self.window.before(self.window,self.context)
        self.context.save();self.context.translate(4,5)
        p=widget_painter(self.child(),self.context,None)
        p.fill(0,0,12,6,'ActiveTitle');p.fill(2,2,1,1,(7,11,19))
        self.context.restore();self.after()
        self.assertEqual(len(self.regions),1)
        region=self.regions[0]
        self.assertEqual((region.x,region.y,region.mask.get_width(),region.mask.get_height()),(4,5,12,6))
        self.assertEqual(self.pixel(5,6),(7,11,19))
        self.assertEqual(self.pixel(6,7),(255,255,255))
        self.assertEqual(self.pixel(16,6),(255,255,255))

    def test_stock_indexed_art_retains_only_registered_sprite_coverage(self):
        appearance.color_state.dynamic=False
        self.window.win95_register_qualified_region=self.regions.append
        self.window.before(self.window,self.context)
        self.context.translate(4,5)
        self.assertIs(widget_painter(self.child(),self.context,None).cr,self.context)
        p=widget_painter(self.child(),self.context,None,indexed_art=True)
        art=cairo.ImageSurface(cairo.FORMAT_RGB24,12,6)
        ac=cairo.Context(art);ac.set_source_rgb(7/255,11/255,19/255);ac.paint()
        mask=cairo.ImageSurface(cairo.FORMAT_A8,12,6)
        mc=cairo.Context(mask);mc.set_source_rgba(1,1,1,1);mc.rectangle(0,0,3,6);mc.fill()
        p.cr.register(art,mask);p.image(art,0,0)
        self.context.identity_matrix();self.after()
        self.assertEqual(self.pixel(5,6),(7,11,19))
        self.assertEqual(self.pixel(8,6),(255,255,255))

    def test_toolbar_background_excludes_child_art_from_parent_coverage(self):
        from win95lx.control_panel.wordpad_colors import draw_toolbar_background
        colors={'ButtonFace':(7,11,19),'ButtonHilight':(23,29,31),'ButtonShadow':(37,41,43)}
        appearance.color_state.brushes.update(colors);appearance.color_state.display.update(colors)
        self.window.win95_register_qualified_region=self.regions.append
        self.window.before(self.window,self.context)
        self.context.set_source_rgb(7/255,11/255,19/255);self.context.paint()
        self.context.save();self.context.translate(4,5)
        p=widget_painter(self.child(),self.context,None)
        draw_toolbar_background(p,12,6,[(3,1,5,4)])
        self.context.restore();self.after()
        self.assertEqual(self.pixel(5,5),colors['ButtonHilight'])
        self.assertEqual(self.pixel(5,10),colors['ButtonShadow'])
        self.assertEqual(self.pixel(5,7),colors['ButtonFace'])
        self.assertEqual(self.pixel(8,7),(255,255,255))

    def test_local_strip_bounds_use_device_translation_without_qualifying_body(self):
        self.window.win95_register_qualified_region=self.regions.append
        self.window.before(self.window,self.context)
        self.context.save();self.context.translate(4,5)
        p=widget_painter(self.child(),self.context,None,bounds=(1,4,10,1))
        p.fill(0,0,12,6,'ActiveTitle')
        self.context.restore();self.after()
        region=self.regions[0]
        self.assertEqual((region.x,region.y,region.mask.get_width(),region.mask.get_height()),(5,9,10,1))
        self.assertEqual(self.pixel(5,9),(7,11,19))
        self.assertEqual(self.pixel(4,9),(255,255,255))
        self.assertEqual(self.pixel(5,8),(255,255,255))

    def test_strip_bounds_reject_overflow_and_ambiguous_coordinates(self):
        for bounds in ((-1,0,1,1),(0,0,13,1),(0,5,1,2),(0,0,0,1),(True,0,1,1),[0,0,1,1]):
            with self.subTest(bounds=bounds),self.assertRaises(ValueError):
                widget_painter(self.child(),self.context,None,bounds=bounds)

    def test_editor_inner_edge_distinguishes_face_from_light(self):
        from win95lx.control_panel.wordpad_colors import draw_editor_side
        colors={'ButtonFace':(7,11,19),'ButtonLight':(23,29,31),'ButtonHilight':(37,41,43)}
        appearance.color_state.brushes.update(colors);appearance.color_state.display.update(colors)
        self.window.win95_register_qualified_region=self.regions.append
        self.window.before(self.window,self.context)
        self.context.save();self.context.translate(4,5)
        p=widget_painter(self.child(),self.context,None,bounds=(10,2,2,4))
        draw_editor_side(p,12,2,4,right=True)
        self.context.restore();self.after()
        self.assertEqual(self.pixel(14,7),colors['ButtonFace'])
        self.assertEqual(self.pixel(14,8),colors['ButtonFace'])
        self.assertEqual(self.pixel(14,10),colors['ButtonLight'])
        self.assertEqual(self.pixel(15,8),colors['ButtonHilight'])
        self.assertEqual(self.pixel(13,8),(255,255,255))

    def test_unsupported_transforms_and_missing_owner_do_not_claim_coverage(self):
        self.window.win95_register_qualified_region=self.regions.append
        for matrix in (cairo.Matrix(xx=1.25,yy=1.25),cairo.Matrix(x0=.5,y0=0)):
            self.context.set_matrix(matrix)
            self.assertIs(widget_painter(self.child(),self.context,None).cr,self.context)
        self.context.identity_matrix();del self.window.win95_register_qualified_region
        self.assertIs(widget_painter(self.child(),self.context,None).cr,self.context)
        self.assertEqual(self.regions,[])
    def test_next_frame_clears_old_coverage_before_ordinary_paint(self):
        self.window.before(self.window,self.context);self.caption();self.after();self.assertTrue(self.regions)
        self.window.before(self.window,self.context);self.assertFalse(self.regions)
        self.context.set_source_rgb(0,0,1);self.context.paint();self.after()
        self.assertEqual(self.pixel(5,6),(255,255,255))
    def test_sixteen_color_conversion_is_not_overridden_by_live_tags(self):
        self.palette=0
        self.window.before(self.window,self.context);self.caption();self.assertTrue(self.regions);self.after()
        self.assertEqual(self.pixel(5,6),(255,255,255))

    def test_owned_child_uses_the_live_parent_palette_provider(self):
        child=Window()
        install_palette_filter(child,self.window.win95_palette_preferences)
        for palette,expected in ((0,(128,128,128)),(3,(112,112,112))):
            self.palette=palette
            child.before(child,self.context)
            self.context.set_source_rgb(112/255,112/255,112/255);self.context.paint()
            child.after(child,self.context)
            self.assertEqual(self.pixel(5,6),expected)

    def test_truecolor_frame_clears_regions_without_quantizing(self):
        self.window.before(self.window,self.context);self.caption();self.after();self.palette=3
        self.window.before(self.window,self.context);self.assertFalse(self.regions)
        self.context.set_source_rgb(23/255,47/255,91/255);self.context.paint();self.window.after(self.window,self.context)
        self.assertEqual(self.pixel(5,6),(23,47,91))

if __name__=='__main__':unittest.main()
