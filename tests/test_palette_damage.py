"""Damage optimization preserves the legacy full-surface pixel result."""
from pathlib import Path
from unittest.mock import patch
import sys,unittest
import cairo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.display_preferences import install_palette_filter,color_surface


class Window:
    def connect(self,name,callback):self.before=callback
    def connect_after(self,name,callback):self.after=callback
    def get_allocated_width(self):return 80
    def get_allocated_height(self):return 60


def legacy(widget,palette):
    def before(_widget,cr):cr.push_group();return False
    def after(_widget,cr):
        pattern=cr.pop_group();image=cairo.ImageSurface(cairo.FORMAT_RGB24,80,60)
        canvas=cairo.Context(image);canvas.set_source(pattern);canvas.paint()
        cr.set_source_surface(color_surface(image,palette),0,0);cr.paint();return False
    widget.connect('draw',before);widget.connect_after('draw',after)


def paint(cr):
    cr.set_source_rgb(.16,.23,.49);cr.paint()
    for y in range(0,60,5):
        for x in range(0,80,7):
            cr.set_source_rgb((x%19)/19,(y%17)/17,((x+y)%31)/31)
            cr.rectangle(x,y,6,4);cr.fill()


class PaletteDamage(unittest.TestCase):
    def render(self,palette,rects,matrix,old=False):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,100,80);cr=cairo.Context(image)
        cr.set_source_rgb(1,0,1);cr.paint();cr.transform(matrix)
        for rect in rects:cr.rectangle(*rect)
        cr.clip();window=Window()
        if old:legacy(window,palette)
        else:install_palette_filter(window,lambda:palette)
        window.before(window,cr);paint(cr);window.after(window,cr);image.flush()
        return bytes(image.get_data())
    def test_pointwise_conversion_matches_legacy_for_disjoint_fractional_and_transformed_damage(self):
        for palette in(0,2):
            for rects in(((4,7,12,13),),((1.25,2.5,9.5,13.25),),((2,3,10,11),(30,35,6,7)),((-7,-4,15,12),),((77,57,20,20),)):
                for matrix in(cairo.Matrix(),cairo.Matrix(x0=3,y0=4),cairo.Matrix(xx=1.25,yy=1.25),cairo.Matrix(xx=.5,yy=.5),cairo.Matrix(xx=2,yy=2)):
                    with self.subTest(palette=palette,rects=rects,matrix=matrix):
                        self.assertEqual(self.render(palette,rects,matrix),self.render(palette,rects,matrix,True))
    def test_only_damage_and_filter_guard_are_converted_in_pointwise_modes(self):
        for palette in(0,2):
            window=Window();image=cairo.ImageSurface(cairo.FORMAT_RGB24,80,60);cr=cairo.Context(image)
            cr.rectangle(4,7,12,13);cr.clip();install_palette_filter(window,lambda:palette)
            dimensions=[]
            def convert(surface,mode):dimensions.append((surface.get_width(),surface.get_height(),mode));return color_surface(surface,mode)
            with patch('win95lx.control_panel.display_preferences.color_surface',side_effect=convert):
                window.before(window,cr);paint(cr);window.after(window,cr)
            self.assertEqual(dimensions,[(16,17,palette)])
    def test_256_color_mode_retains_full_window_color_count_semantics(self):
        window=Window();image=cairo.ImageSurface(cairo.FORMAT_RGB24,80,60);cr=cairo.Context(image)
        cr.rectangle(4,7,12,13);cr.clip();install_palette_filter(window,lambda:1)
        dimensions=[]
        def convert(surface,mode):dimensions.append((surface.get_width(),surface.get_height()));return color_surface(surface,mode)
        with patch('win95lx.control_panel.display_preferences.color_surface',side_effect=convert):
            window.before(window,cr);paint(cr);window.after(window,cr)
        self.assertEqual(dimensions,[(80,60)])
    def test_empty_damage_balances_group_and_skips_conversion(self):
        for palette in(0,2):
            window=Window();image=cairo.ImageSurface(cairo.FORMAT_RGB24,80,60);cr=cairo.Context(image)
            cr.rectangle(0,0,0,0);cr.clip();install_palette_filter(window,lambda:palette)
            with patch('win95lx.control_panel.display_preferences.color_surface',side_effect=AssertionError('empty conversion')):
                window.before(window,cr);paint(cr);window.after(window,cr)
            cr.reset_clip();cr.set_source_rgb(1,0,0);cr.paint()
            self.assertEqual(tuple(image.get_data()[:3]),(0,0,255))
