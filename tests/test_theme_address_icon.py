"""Exercise the actual Explorer address renderer after a live icon replacement."""
import sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import cairo
from win95lx.shell.computer_view import draw
from win95lx.shell.model import Window


def solid(w,h,rgb):
    image=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h);cr=cairo.Context(image);cr.set_source_rgb(*rgb);cr.paint();return image


class Painter:
    def __init__(self,image):self.cr=cairo.Context(image)
    def fill(self,x,y,w,h,role):
        self.cr.set_source_rgb(*( (1,1,1) if role=='Window' else (0,0,0)))
        self.cr.rectangle(x,y,w,h);self.cr.fill()
    def image(self,image,x,y):self.cr.set_source_surface(image,x,y);self.cr.paint()
    def bevel(self,*args):pass
    def text(self,*args):pass


class AddressIconTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.shell=NS(assets=Path(self.tmp.name),images={'mouse':None},small_images={},theme_icon_values={'computer':{'small':'owned test icon'}},popup=None,address_window=None,item_selection=None,hit=lambda *a:None)
        for name,w in [('left',76),('middle',1),('right',24)]:
            self.shell.images['explorer-address-'+name]=solid(w,26,(0,0,1))
        self.win=Window('computer','My Computer',x=10,y=20,width=400,height=300,toolbar=False,address_bar=True,web_view=False)
    def render(self):
        image=solid(440,360,(.5,.5,.5))
        with patch('win95lx.shell.namespace_view.draw'):
            draw(self.shell,Painter(image),self.win)
        image.flush();return image
    def pixel(self,image,x,y):
        off=y*image.get_stride()+x*4;data=image.get_data()
        return tuple(data[off+i]for i in ((2,1,0)if sys.byteorder=='little'else(1,2,3)))
    def test_my_computer_preserves_stock_address_after_theme_changes(self):
        self.shell.small_images['computer']=solid(16,16,(1,0,0));first=self.render()
        self.assertEqual(self.pixel(first,71,68),(0,0,255))
        self.shell.small_images['computer']=solid(16,16,(0,1,0));second=self.render()
        self.assertEqual(self.pixel(second,71,68),(0,0,255))
        self.assertEqual(self.pixel(first,15,67),self.pixel(second,15,67))
    def test_missing_desktop_icon_does_not_remove_native_address_art(self):
        image=self.render()
        for y in range(67,84):
            for x in range(70,90):self.assertEqual(self.pixel(image,x,y),(0,0,255))
    def test_status_uses_application_icon_not_desktop_override(self):
        self.shell.small_images['computer']=solid(16,16,(0,1,0))
        self.shell._theme_icon_defaults={'computer':{'small':solid(16,16,(1,0,0))}}
        image=self.render()
        width=self.win.width-8;last=max(max(120,round(width*.30))+60,width-215)
        self.assertEqual(self.pixel(image,self.win.x+4+last+5,self.win.y+self.win.height-22),(255,0,0))
    def test_address_hidden_has_no_icon_overlay(self):
        self.win.address_bar=False;self.shell.small_images['computer']=solid(16,16,(1,0,0))
        image=self.render();self.assertNotEqual(self.pixel(image,71,68),(255,0,0))
    def test_return_to_default_preserves_native_frame_icon(self):
        self.shell.small_images['computer']=solid(16,16,(1,0,0));self.render()
        self.shell.theme_icon_values={};image=self.render()
        self.assertEqual(self.pixel(image,71,68),(0,0,255))

if __name__=='__main__':unittest.main()
