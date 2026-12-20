"""Frame skip avoids coverage allocation only when the old drawing has no pixels."""
import ast,sys,unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import cairo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.shell.window_caption import frame_damage_visible,draw_frame_edges
from win95lx.shell.widgets import Painter


class FrameDamage(unittest.TestCase):
    def test_interior_skip_is_pixel_equivalent_under_transforms_and_guarded_at_edges(self):
        for matrix in(cairo.Matrix(),cairo.Matrix(xx=1.25,yy=1.25),cairo.Matrix(xx=.5,yy=.5),cairo.Matrix(xx=2,yy=2),cairo.Matrix(xx=1,yx=.1,xy=.2,yy=1)):
            image=cairo.ImageSurface(cairo.FORMAT_RGB24,200,160);cr=cairo.Context(image)
            cr.set_source_rgb(1,0,1);cr.paint();before=bytes(image.get_data())
            cr.transform(matrix);cr.rectangle(7,7,60,40);cr.clip()
            # Cairo overestimates user-space bounds for a sheared clip; that
            # conservative case stays on the ordinary drawing path.
            self.assertEqual(frame_damage_visible(cr,80,60),bool(matrix.xy or matrix.yx))
            draw_frame_edges(Painter(cr,None),80,60);image.flush()
            self.assertEqual(bytes(image.get_data()),before)
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,80,60);cr=cairo.Context(image)
        for rect in((0,0,80,4),(0,0,4,60),(76,0,4,60),(0,56,80,4),(4,4,72,52)):
            cr.reset_clip();cr.rectangle(*rect);cr.clip();self.assertTrue(frame_damage_visible(cr,80,60))
        cr.reset_clip();cr.rectangle(0,0,0,0);cr.clip();self.assertFalse(frame_damage_visible(cr,80,60))
    def test_factory_checks_damage_before_allocating_dynamic_coverage(self):
        source=Path(__file__).resolve().parents[1]/'src/win95lx/shell/accessories.py'
        node=next(n for n in ast.walk(ast.parse(source.read_text()))if isinstance(n,ast.FunctionDef)and n.name=='native_role_edges')
        regions=[];scope=dict(appearance=NS(color_state=NS(dynamic=True)),qualified_caption_regions=regions)
        exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(source),'exec'),scope)
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,600,411);cr=cairo.Context(image)
        cr.rectangle(256,77,50,22);cr.clip()
        with patch('win95lx.assets.live_regions.LiveContext',side_effect=AssertionError('interior frame allocation')):
            self.assertFalse(scope['native_role_edges'](NS(get_allocated_width=lambda:600,get_allocated_height=lambda:411),cr))
        self.assertEqual(regions,[])
