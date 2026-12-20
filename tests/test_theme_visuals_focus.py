"""Native Plus Visuals uses a solid black focused frame and no yellow striping."""
import ast,unittest
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]

class Canvas:
    def __init__(self):
        self.pixels={};self.cr=SimpleNamespace(save=lambda:None,restore=lambda:None,rectangle=lambda *a:None,clip=lambda:None)
    def fill(self,x,y,w,h,color):
        if color=='WindowText':color=(255,0,0)  # Native contrast probe changes this role.
        for py in range(y,y+h):
            for px in range(x,x+w):self.pixels[px,py]=color
    def bevel(self,*a):pass
    def text(self,*a):pass

def draw(focus,selected):
    tree=ast.parse((ROOT/'src/win95lx/apps/theme_previews.py').read_text());cls=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='ThemePreviews');method=next(n for n in cls.body if isinstance(n,ast.FunctionDef)and n.name=='draw_rows')
    def outline(p,rect,color):
        x,y,w,h=rect;p.fill(x,y,w,1,color);p.fill(x,y+h-1,w,1,color);p.fill(x,y,1,h,color);p.fill(x+w-1,y,1,h,color)
    namespace={'outline':outline};exec(compile(ast.fix_missing_locations(ast.Module(body=[method],type_ignores=[])),'<actual-preview-row-painter>','exec'),namespace)
    rows=[SimpleNamespace(label=str(i),reason='',path=None,icon=object()if 1<=i<=4 else None)for i in range(6)]
    window=SimpleNamespace(tab=2,focus=focus,scroll=[0,0,0],selection=[0,0,selected],pages=[(),(),rows],art={'2':[]});p=Canvas();namespace['draw_rows'](window,p);return p

class VisualSelectionEdges(unittest.TestCase):
    def test_keyboard_and_pointer_focus_use_solid_fixed_black_perimeter(self):
        for selected in (0,2):
            with self.subTest(selected=selected):
                p=draw('list',selected);top=81+16*selected
                self.assertTrue(all(p.pixels[x,y]==(0,0,0)for x in range(26,318)for y in(top,top+15)))
                self.assertTrue(all(p.pixels[x,y]==(0,0,0)for x in(26,317)for y in range(top,top+16)))
    def test_tab_away_keeps_native_solid_selection(self):
        for focus in ('edit','close','tabs'):
            with self.subTest(focus=focus):
                p=draw(focus,2);self.assertTrue(all(p.pixels[x,113]=='Hilight'for x in range(26,318)))
    def test_unselected_rows_keep_window_background(self):
        p=draw('list',2)
        for row in (0,1,3,4,5):self.assertTrue(all(p.pixels[x,81+16*row]=='Window'for x in range(26,318)))
