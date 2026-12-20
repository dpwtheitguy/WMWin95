"""Contrasting roles catch fixed gray/white/black islands in live list content."""
import ast
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'src/win95lx/apps/addremove.py'
BLACK=(0,0,0);LIGHT=(255,255,255);FACE=(192,192,192);NAVY=(0,0,128)
COLORS=dict(Window=(14,28,42),WindowText=(220,221,222),ButtonFace=(70,80,90),ButtonText=(1,2,3),Hilight=(153,34,102),HilightText=(244,233,222))

def functions():
 tree=ast.parse(SOURCE.read_text());cls=next(x for x in tree.body if isinstance(x,ast.ClassDef)and x.name=='ComponentList')
 nodes=[x for x in cls.body if isinstance(x,ast.FunctionDef)and x.name in ('draw_list','text_block')]
 scope=dict(BLACK=BLACK,LIGHT=LIGHT,FACE=FACE,NAVY=NAVY,wrapped=lambda text,font,width:[text])
 exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),str(SOURCE),'exec'),scope)
 return scope

class Painter:
 def __init__(self,colors=COLORS):
  self.colors=colors;self.fills=[];self.texts=[];self.font=None
  self.cr=NS(save=lambda:None,restore=lambda:None,rectangle=lambda *a:None,clip=lambda:None)
 def resolve(self,color):return self.colors[color]if isinstance(color,str)else color
 def fill(self,x,y,w,h,color):self.fills.append(((x,y,w,h),self.resolve(color)))
 def text(self,label,x,y,color):self.texts.append((label,self.resolve(color)))

class AddRemoveThemeRoles(unittest.TestCase):
 def draw(self,selected,colors=COLORS):
  p=Painter(colors);owner=NS(focus_action=None,caption_active=True,hit=lambda *a:None)
  functions()['draw_list'](owner,p,(0,0,100,30),(('app','Example',None,True,''),),selected,0)
  return p
 def test_unselected_list_uses_window_colors(self):
  p=self.draw(-1);self.assertEqual(p.fills[0][1],COLORS['Window']);self.assertEqual(p.texts,[('Example',COLORS['WindowText'])])
 def test_selection_uses_both_highlight_roles(self):
  p=self.draw(0);self.assertEqual(p.fills[1][1],COLORS['Hilight']);self.assertEqual(p.texts,[('Example',COLORS['HilightText'])])
 def test_dialog_text_is_windowtext_not_buttontext(self):
  p=Painter();functions()['text_block'](NS(),p,'Description',(1,2,50,20))
  self.assertEqual(p.fills[0][1],COLORS['ButtonFace']);self.assertEqual(p.texts,[('Description',COLORS['WindowText'])])
 def test_stock_list_rgb_is_preserved(self):
  colors=dict(Window=LIGHT,WindowText=BLACK,Hilight=NAVY,HilightText=LIGHT)
  p=self.draw(0,colors);self.assertEqual([x[1]for x in p.fills],[LIGHT,NAVY]);self.assertEqual(p.texts,[('Example',LIGHT)])

if __name__=='__main__':unittest.main()
