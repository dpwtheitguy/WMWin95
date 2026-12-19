"""Portable raster-operation contracts, separate from native asset evidence."""
import sys,unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.assets.icon_stretch import prepare,PreparedIcon

class IconStretchTests(unittest.TestCase):
    def source(self):return [(0,0,0,0)]*256
    def test_color_and_mask_rows_are_independent(self):
        pixels=self.source();pixels[2*16+4]=(128,128,128,255)
        image=prepare(pixels)
        # Native color row2 and mask row1 meet at destination row2.
        self.assertEqual(image.and_mask[2*20+5],255)
        self.assertEqual(image.xor_indices[2*20+5],248)
        self.assertEqual(image.composite_indices(4)[2*20+5],252)
        self.assertEqual(image.composite_indices(255)[2*20+5],7)
        # Both planes use row2 at destination row3, making an opaque gray.
        self.assertEqual(image.and_mask[3*20+5],0)
        self.assertEqual(image.composite_indices(4)[3*20+5],248)
    def test_reverse_row_boundary_preserves_native_black_fringe(self):
        pixels=self.source();pixels[1*16+4]=(128,128,128,255)
        image=prepare(pixels)
        self.assertEqual(image.and_mask[2*20+5],0)
        self.assertEqual(image.xor_indices[2*20+5],0)
        self.assertEqual(image.composite_indices(255)[2*20+5],0)
    def test_transparency_and_opaque_pixels_at_identity_size(self):
        pixels=self.source();pixels[0]=(0,255,255,255)
        image=prepare(pixels,size=16);out=image.composite_indices(4)
        self.assertEqual(out[0],254);self.assertEqual(out[1:],bytes([4])*255)
    def test_transparent_xor_bits_are_not_discarded(self):
        pixels=self.source();pixels[0]=(255,255,255,0)
        image=prepare(pixels,size=16)
        self.assertEqual(image.composite_indices(4)[0],251)
    def test_dynamic_palette_entries_are_resolved_explicitly(self):
        pixels=self.source();pixels[2*16+4]=(128,128,128,255)
        palette=[(0,0,0)]*256;palette[240]=(11,23,47)
        image=prepare(pixels);rgb=image.rgb(8,palette)
        offset=(2*20+5)*3;self.assertEqual(rgb[offset:offset+3],bytes((11,23,47)))
    def test_no_silent_resize_or_source_palette_fallback(self):
        for kw in ({'size':24},{'size':True},{'source_size':32},{'source_size':True}):
            with self.assertRaises(ValueError):prepare(self.source(),**kw)
        for pixel in ((1,2,3,255),(0,0,0,128),(False,0,0,0)):
            p=self.source();p[0]=pixel
            with self.assertRaises(ValueError):prepare(p)
    def test_planes_are_immutable_and_bounded(self):
        with self.assertRaises(TypeError):PreparedIcon(16,bytearray(256),bytes(256))
        with self.assertRaises(ValueError):PreparedIcon(16,bytes(255),bytes(256))
        with self.assertRaises(ValueError):PreparedIcon(16,bytes([1])*256,bytes(256))
        with self.assertRaises(ValueError):PreparedIcon(16,bytes(256),bytes([16])*256)
        image=prepare(self.source());self.assertEqual(len(image.and_mask),400)
        for background in(-1,256,True,0.5):
            with self.assertRaises(ValueError):image.composite_indices(background)
    def test_complete_typed_palette_is_required(self):
        image=prepare(self.source())
        for palette in ([],[(0,0,0)]*255,[(0,0,True)]*256):
            with self.assertRaises(ValueError):image.rgb(0,palette)

    def test_palette_replacement_changes_only_its_resolved_indices(self):
        pixels=self.source();pixels[2*16+4]=(128,128,128,255)
        image=prepare(pixels);palette=[(0,0,0)]*256
        first=image.rgb(8,palette);palette[240]=(11,23,47);second=image.rgb(8,palette)
        self.assertNotEqual(first,second)
        self.assertEqual(image.rgb(8,[(0,0,0)]*256),first)
        indices=image.composite_indices(8)
        for n,index in enumerate(indices):
            self.assertEqual(second[n*3:n*3+3],bytes((11,23,47))if index==240 else bytes(3))

    def test_resolved_sprite_keeps_qualified_pixels_and_painter_order(self):
        import cairo
        from win95lx.assets.live_regions import LiveContext,present
        from win95lx.control_panel.display_preferences import color_surface
        from win95lx.shell.widgets import Painter
        pixels=self.source();pixels[2*16+4]=(128,128,128,255)
        palette=[(0,0,0)]*256;palette[8]=(192,223,192);palette[240]=(11,23,47);palette[248]=(128,128,128)
        resolved=prepare(pixels).resolve(8,palette)
        frame=cairo.ImageSurface(cairo.FORMAT_RGB24,64,64);context=LiveContext(cairo.Context(frame),64,64);p=Painter(context,None)
        for i in range(4096):
            context.set_source_rgb((i%256)/255,((i//256)*17)/255,((i*19)%256)/255);context.rectangle(i%64,i//64,1,1);context.fill()
        with patch.object(Path,'open',side_effect=AssertionError('warm icon paint performed I/O')):
            resolved.paint(p,10,12)
        # A later unknown overlay must remove earlier icon qualification.
        p.fill(14,13,2,2,(17,33,65))
        converted=color_surface(frame,1);self.assertIsNot(converted,frame)
        result=present(frame,converted,1,context)
        def rgb(surface,x,y):
            surface.flush();raw=surface.get_data();offset=y*surface.get_stride()+x*4
            return bytes(raw[offset+i]for i in((2,1,0)if sys.byteorder=='little'else(1,2,3)))
        changed=False
        for y in range(20):
            for x in range(20):
                off=(y*20+x)*3;expected=resolved.prepared.rgb[off:off+3]
                if 4<=x<6 and 1<=y<3:self.assertEqual(rgb(result,10+x,12+y),rgb(converted,10+x,12+y))
                else:
                    self.assertEqual(rgb(result,10+x,12+y),expected)
                    changed|=rgb(converted,10+x,12+y)!=expected
        self.assertTrue(changed,'test did not exercise legacy color conversion')

    def test_resolved_sprite_is_immutable_after_palette_mutation(self):
        pixels=self.source();pixels[2*16+4]=(128,128,128,255)
        palette=[(0,0,0)]*256;image=prepare(pixels);old=image.resolve(8,palette);data=old.prepared.rgb
        palette[240]=(11,23,47);new=image.resolve(8,palette)
        self.assertEqual(old.prepared.rgb,data);self.assertNotEqual(new.prepared.rgb,data)
        self.assertEqual((old.get_width(),old.get_height()),(20,20))
        with self.assertRaises(ValueError):old.paint(None,0.5,0)

if __name__=='__main__':unittest.main()
