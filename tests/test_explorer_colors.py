import hashlib,json,sys,tempfile,unittest,zlib
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import cairo
from win95lx.shell.explorer_colors import surface,foreground,INDEX,_rgb_digest
from win95lx.control_panel.theme_appearance import appearance,DEFAULTS
from win95lx.apps.theme_frame import SYSTEM_COLORS
from win95lx.assets.live_regions import LiveContext

class ExplorerColorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        old=appearance.values,appearance.color_state
        self.addCleanup(lambda:setattr(appearance,'values',old[0]));self.addCleanup(lambda:setattr(appearance,'color_state',old[1]))
        appearance.values=deepcopy(DEFAULTS);appearance.color_state=None
        self.name='toolbar-grip';self.source=self.root/'explorer-toolbar-grip.png'
        self.image=cairo.ImageSurface(cairo.FORMAT_RGB24,2,2);cr=cairo.Context(self.image)
        colors=[DEFAULTS['colors']['ButtonFace'],[17,33,65],DEFAULTS['colors']['Window'],DEFAULTS['colors']['ButtonShadow']]
        for i,rgb in enumerate(colors):cr.set_source_rgb(*(v/255 for v in rgb));cr.rectangle(i%2,i//2,1,1);cr.fill()
        self.image.write_to_png(str(self.source));self.plane=self.root/'roles.zlib';self.plane.write_bytes(zlib.compress(bytes((15,254,5,16))))
        self.item={'source_png':self.source.name,'source_png_sha256':self.sha(self.source),'source_rgb_sha256':_rgb_digest(self.image),'cells':self.plane.name,'cells_sha256':self.sha(self.plane),'dimensions':[2,2],'baseline':[DEFAULTS['colors'][role]for role in SYSTEM_COLORS]}
        self.index={'schema':1,'roles':list(SYSTEM_COLORS),'parts':{self.name:self.item}};self.save();self.shell=NS(assets=self.root)
    def sha(self,path):return hashlib.sha256(path.read_bytes()).hexdigest()
    def save(self):(self.root/INDEX).write_text(json.dumps(self.index))
    def draw(self,**kwargs):return surface(self.shell,self.name,self.image,**kwargs)
    def pixel(self,image,x,y):
        image.flush();p=y*image.get_stride()+x*4;raw=image.get_data();return tuple(raw[p+i]for i in ((2,1,0)if sys.byteorder=='little'else(1,2,3)))
    def test_window_role_is_independent_of_button_face_and_fixed_white(self):
        # Synthetic source aliases do not decide ownership: coordinate code5 does.
        appearance.values['colors']['Window']=[23,47,91]
        appearance.values['colors']['ButtonFace']=[61,83,109]
        result=self.draw()
        self.assertEqual(self.pixel(result,0,1),(23,47,91))
        self.assertEqual(self.pixel(result,0,0),(61,83,109))
        self.assertEqual(self.pixel(result,1,0),(17,33,65))
    def test_window_background_live_change_keeps_source_and_avoids_disk_reads(self):
        self.draw();source=_rgb_digest(self.image)
        appearance.values['colors']['Window']=[29,53,97]
        with patch.object(Path,'open',side_effect=AssertionError('warm theme paint read disk')):
            result=self.draw();self.assertEqual(self.pixel(result,0,1),(29,53,97))
        self.assertEqual(_rgb_digest(self.image),source)
    def test_clipped_window_image_qualification_stays_inside_visible_region(self):
        brushes={role:tuple(rgb)for role,rgb in appearance.values['colors'].items()}
        brushes['Window']=(7,11,19)
        appearance.color_state=NS(dynamic=True,brushes=brushes,unqualified=frozenset())
        target=cairo.ImageSurface(cairo.FORMAT_RGB24,8,8);ctx=LiveContext(cairo.Context(target),8,8)
        image=self.draw(context=ctx)
        ctx.save();ctx.rectangle(3,3,1,1);ctx.clip();ctx.set_source_surface(image,3,2);ctx.paint();ctx.restore()
        mask=ctx.region.mask;mask.flush();data=mask.get_data();stride=mask.get_stride()
        self.assertEqual(data[3*stride+3],255)
        self.assertEqual(sum(data),255)

    def test_default_preserves_original_pixels(self):
        result=self.draw();self.assertEqual(_rgb_digest(result),_rgb_digest(self.image))
    def test_explicit_roles_change_but_fixed_art_does_not(self):
        appearance.values['colors']['ButtonFace']=[1,2,3];result=self.draw()
        self.assertEqual(self.pixel(result,0,0),(1,2,3));self.assertEqual(self.pixel(result,1,0),(17,33,65))
    def test_palette_change_invalidates_warm_surface(self):
        first=self.draw();appearance.values['colors']['ButtonFace']=[2,3,4];second=self.draw()
        self.assertIsNot(first,second);self.assertIs(second,self.draw())
    def test_warm_draw_and_resize_do_no_file_io(self):
        self.draw()
        with patch.object(Path,'open',side_effect=AssertionError('painting performed file I/O')):
            self.assertEqual(self.draw(width=17).get_width(),17);self.draw(width=17)
    def test_repeat_cache_is_bounded_and_palette_aware(self):
        for width in range(3,20):self.draw(width=width)
        frame=next(iter(self.shell._explorer_color_cache['frames'].values()));self.assertEqual(len(frame._repeats),8)
        before=self.draw(width=19);appearance.values['colors']['ButtonFace']=[2,3,4];after=self.draw(width=19)
        self.assertIsNot(before,after);self.assertEqual(len(frame._repeats),1)
    def test_qualified_repeat_mask_covers_full_width_with_fixed_holes(self):
        brushes={role:tuple(rgb)for role,rgb in appearance.values['colors'].items()};brushes['ButtonFace']=(7,11,19)
        appearance.color_state=NS(dynamic=True,brushes=brushes,unqualified=frozenset())
        target=cairo.ImageSurface(cairo.FORMAT_RGB24,16,8);ctx=LiveContext(cairo.Context(target),16,8)
        result=self.draw(context=ctx,width=7);ctx.save();ctx.rectangle(3,2,7,2);ctx.clip();ctx.set_source_surface(result,3,2);ctx.paint();ctx.restore()
        mask=ctx.region.mask;mask.flush();data=mask.get_data();stride=mask.get_stride()
        for y in range(8):
            for x in range(16):
                expected=255 if 2<=y<4 and 3<=x<10 and(y==3 or(x-3)%2==0)else 0
                self.assertEqual(data[y*stride+x],expected,(x,y))
        self.assertEqual(self.pixel(target,9,2),(7,11,19))
    def test_foreground_retains_parent_coverage_through_transparent_face(self):
        brushes={role:tuple(rgb)for role,rgb in appearance.values['colors'].items()};brushes['ButtonShadow']=(7,11,19)
        appearance.color_state=NS(dynamic=True,brushes=brushes,unqualified=frozenset())
        target=cairo.ImageSurface(cairo.FORMAT_ARGB32,2,2);ctx=LiveContext(cairo.Context(target),2,2)
        ctx.set_source_rgb(.1,.2,.3);ctx.qualify();ctx.paint()
        result=foreground(self.shell,self.name,self.image,ctx);ctx.set_source_surface(result);ctx.paint()
        mask=ctx.region.mask;mask.flush();data=mask.get_data();stride=mask.get_stride()
        self.assertEqual([data[y*stride+x]for y in range(2)for x in range(2)],[255,0,255,255])
        self.assertEqual(self.pixel(target,1,0),(17,33,65));self.assertEqual(self.pixel(target,1,1),(7,11,19))
        with patch.object(Path,'open',side_effect=AssertionError('foreground performed file I/O')):
            self.assertIs(foreground(self.shell,self.name,self.image,ctx),result)
    def test_legacy_foreground_has_no_unmeasured_overlay(self):
        (self.root/INDEX).unlink();self.assertIsNone(foreground(self.shell,self.name,self.image,None))
    def test_role_order_cannot_reuse_misallocated_planes(self):
        self.index['roles']=list(reversed(SYSTEM_COLORS));self.save()
        with self.assertRaises(ValueError):self.draw()
    def test_wrong_in_memory_source_is_rejected(self):
        other=cairo.ImageSurface(cairo.FORMAT_RGB24,2,2)
        with self.assertRaises(ValueError):surface(self.shell,self.name,other)
    def test_tampered_plane_is_rejected(self):
        self.plane.write_bytes(b'changed')
        with self.assertRaises(ValueError):self.draw()
    def test_invalid_compressed_payloads_are_rejected(self):
        for payload in (zlib.compress(bytes((15,254,5))),zlib.compress(bytes((15,254,5,255))),zlib.compress(bytes((15,254,5,16)))+b'extra'):
            with self.subTest(payload=payload):
                self.plane.write_bytes(payload);self.item['cells_sha256']=self.sha(self.plane);self.save();self.shell=NS(assets=self.root)
                with self.assertRaises(ValueError):self.draw()
    def test_source_and_index_symlinks_are_rejected(self):
        for path in (self.source,self.root/INDEX):
            with self.subTest(path=path):
                data=path.read_bytes();other=path.with_name(path.name+'.saved');other.write_bytes(data);path.unlink();path.symlink_to(other)
                self.shell=NS(assets=self.root)
                with self.assertRaises(ValueError):self.draw()
                path.unlink();path.write_bytes(data)
    def test_traversal_and_invalid_widths_are_rejected(self):
        for width in (False,0,-1,32769):
            with self.assertRaises(ValueError):self.draw(width=width)
        self.item['cells']='../outside';self.save()
        with self.assertRaises(ValueError):self.draw()
    def test_legacy_and_unrelated_art_remain_unchanged(self):
        self.assertIs(surface(self.shell,'other',self.image),self.image)
        (self.root/INDEX).unlink();self.shell=NS(assets=self.root);self.assertIs(self.draw(),self.image)
        self.assertEqual(self.draw(width=5).get_width(),5)
    def test_session_cannot_reuse_cache_for_another_asset_root(self):
        self.draw();self.shell.assets=self.root/'another'
        with self.assertRaises(ValueError):self.draw()

if __name__=='__main__':unittest.main()
