import ast
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace as NS
import sys,tempfile,unittest
from unittest.mock import patch
import cairo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.theme_appearance import DEFAULT_COLORS
from win95lx.control_panel.wordpad_colors import css,caret_color
from win95lx.shell.widgets import widget_painter

class WordPadColors(unittest.TestCase):
 def test_stock_style_is_unchanged(self):
  self.assertEqual(css(NS(values={'colors':deepcopy(DEFAULT_COLORS)})),b'')
 def test_editor_toolbar_and_selection_have_separate_roles(self):
  values={name:(i,2*i,3*i)for i,name in enumerate(DEFAULT_COLORS)}
  data=css(NS(values={'colors':values},display_color=values.__getitem__,color_state=None)).decode()
  self.assertIn('background:#%02x%02x%02x;color:#%02x%02x%02x;caret-color:'%(*values['Window'],*values['WindowText']),data)
  self.assertIn('background-color:#%02x%02x%02x;color:#%02x%02x%02x;'%(*values['ButtonFace'],*values['ButtonText']),data)
  self.assertIn('selection {background:#%02x%02x%02x;color:#%02x%02x%02x;}'%(*values['Hilight'],*values['HilightText']),data)
 def test_native_caret_inverts_window_device_index_not_text_color(self):
  from win95lx.control_panel.system_colors import SystemColors
  from win95lx.control_panel.display_preferences import VGA
  from win95lx.apps.theme_frame import SYSTEM_COLORS
  for phase,expected in ((1,(192,192,192)),(2,(128,0,128))):
   colors={role:VGA[(i+3)%16 if phase==1 else (i*5+(8 if i>=16 else 0)+1)%16]for i,role in enumerate(SYSTEM_COLORS)}
   state=SystemColors.prepare(colors,{})
   self.assertEqual(caret_color(NS(color_state=state)),expected)
 def test_native_ruler_warm_draw_has_no_file_operations(self):
  source=Path(__file__).resolve().parents[1]/'src/win95lx/apps/wordpad.py'
  tree=ast.parse(source.read_text());node=next(n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name=='draw_ruler')
  with tempfile.TemporaryDirectory()as temp:
   namespace={'cairo':cairo,'assets':Path(temp),'widget_painter':widget_painter};exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(source),'exec'),namespace)
   image=cairo.ImageSurface(cairo.FORMAT_RGB24,40,23);cr=cairo.Context(image);cr.set_source_rgb(1,0,0);cr.paint()
   owner=NS(ruler_image=image,_control_font=None,paint_art=lambda p,name,surface,x=0,y=0:p.image(surface,x,y))
   with patch.object(Path,'is_file',side_effect=AssertionError('paint stat')),patch.object(Path,'read_bytes',side_effect=AssertionError('paint read')):
    for width in (40,80,25):
     widget=NS(get_allocated_width=lambda:width,get_allocated_height=lambda:23,get_toplevel=lambda:owner)
     output=cairo.ImageSurface(cairo.FORMAT_RGB24,width,23);namespace['draw_ruler'](owner,widget,cairo.Context(output))
     output.flush();self.assertEqual(bytes(output.get_data()[0:4]),bytes(image.get_data()[0:4]))

if __name__=='__main__':unittest.main()
