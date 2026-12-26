"""GTK scrollbar color inheritance, without importing/displaying GTK."""
import base64
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.theme_appearance import Appearance
from win95lx.control_panel.system_colors import css_colors
from win95lx.shell.scrollbar_colors import css, track_image, ROOTS


class ScrollbarColors(unittest.TestCase):
    def test_stock_also_installs_explicit_color_provider(self):
        data=css_colors(Appearance()).decode()
        self.assertIn('background-color:#c0c0c0',data)
        self.assertIn('data:image/png;base64,',data)

    def test_every_root_has_live_thumb_stepper_and_disabled_colors(self):
        runtime=Appearance()
        for face,shadow in (((176,224,160),(104,184,72)),((77,43,99),(19,37,61))):
            runtime.values=deepcopy(runtime.values)
            runtime.values['colors'].update(ButtonFace=list(face),GrayText=list(shadow))
            data=css(runtime).decode()
            for root in ROOTS:
                for node in (' slider',' button',' button:disabled','.win95-unscrollable button'):
                    self.assertIn(root+node,data)
            self.assertIn('background-color:#%02x%02x%02x'%face,data)
            self.assertIn('color:#%02x%02x%02x'%shadow,data)

    def test_distinct_scrollbar_role_is_solid_not_baked_stock_tile(self):
        runtime=Appearance();runtime.values['colors']['Scrollbar']=[17,39,91]
        data=css(runtime).decode()
        self.assertIn('background-color:#11275b;background-image:none',data)
        self.assertNotIn('data:image',data)

    def test_generated_tile_has_valid_png_pixels_and_cache_is_bounded(self):
        import struct,zlib
        uri=track_image((77,43,99),(203,217,229))
        raw=base64.b64decode(uri.split(',',1)[1][:-2]);self.assertEqual(raw[:8],b'\x89PNG\r\n\x1a\n')
        offset=8;compressed=b''
        while offset<len(raw):
            size=struct.unpack_from('>I',raw,offset)[0];kind=raw[offset+4:offset+8];body=raw[offset+8:offset+8+size]
            self.assertEqual(struct.unpack_from('>I',raw,offset+8+size)[0],zlib.crc32(kind+body))
            if kind==b'IDAT':compressed+=body
            offset+=12+size
        self.assertEqual(zlib.decompress(compressed),b'\0'+bytes((203,217,229,77,43,99))+b'\0'+bytes((77,43,99,203,217,229)))
        for i in range(40):track_image((i,i,i),(255,255,255))
        self.assertLessEqual(track_image.cache_info().currsize,16)

    def test_return_to_stock_removes_custom_colors(self):
        runtime=Appearance();stock=css_colors(runtime)
        runtime.values['colors']['ButtonFace']=[77,43,99]
        self.assertNotEqual(css_colors(runtime),stock)
        self.assertEqual(css_colors(Appearance()),stock)

    def test_thumb_roles_qualify_only_painted_operations_and_ordinary_paint_revokes(self):
        import cairo
        from unittest.mock import patch
        from win95lx.assets.live_regions import LiveContext
        from win95lx.control_panel.theme_appearance import appearance
        from win95lx.control_panel.system_colors import SystemColors
        from win95lx.shell.scrollbar_colors import draw_thumb
        from win95lx.shell.widgets import Painter
        colors=deepcopy(appearance.values['colors']);colors['ButtonFace']=[176,224,160]
        values=deepcopy(appearance.values);values['colors']=colors
        surface=cairo.ImageSurface(cairo.FORMAT_RGB24,60,60)
        context=LiveContext(cairo.Context(surface),60,60)
        with patch.object(appearance,'values',values),patch.object(appearance,'color_state',SystemColors.prepare(colors,{})):
            p=Painter(context,None);draw_thumb(p,10,12,16,25)
            # An ordinary image pixel of the same RGB cannot inherit the tag.
            p.fill(35,20,1,1,(176,224,160))
            p.fill(18,25,1,1,(176,224,160))
        context.region.mask.flush();data=bytes(context.region.mask.get_data());stride=context.region.mask.get_stride()
        self.assertEqual(data[24*stride+18],255)
        self.assertEqual(data[25*stride+18],0)
        self.assertEqual(data[20*stride+35],0)
        self.assertEqual(data[11*stride+18],0)
        self.assertEqual(data[38*stride+18],0)

    def test_stepper_arrow_orientation_disabled_ink_and_pressed_offset(self):
        import cairo
        from unittest.mock import patch
        from win95lx.control_panel.theme_appearance import appearance
        from win95lx.shell.scrollbar_colors import draw_stepper
        from win95lx.shell.widgets import Painter
        values=deepcopy(appearance.values)
        values['colors'].update(ButtonText=[128,0,0],GrayText=[0,128,0])
        with patch.object(appearance,'values',values),patch.object(appearance,'color_state',None):
            for vertical in (False,True):
                for forward in (False,True):
                    for disabled in (False,True):
                        for pressed in (False,True):
                            s=cairo.ImageSurface(cairo.FORMAT_RGB24,20,20)
                            draw_stepper(Painter(cairo.Context(s),None),1,1,16,16,vertical=vertical,forward=forward,disabled=disabled,pressed=pressed)
                            s.flush();raw=bytes(s.get_data());stride=s.get_stride()
                            x,y=(9+pressed,7+pressed)if vertical else(7+pressed,9+pressed)
                            offset=y*stride+4*x
                            rgb=tuple(raw[offset+n]for n in(2,1,0))
                            self.assertEqual(rgb,(0,128,0)if disabled else(128,0,0))

if __name__=='__main__':unittest.main()
