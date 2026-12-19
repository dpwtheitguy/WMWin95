"""Close activation contract measured in the original Plus preview.

Execute the real handlers without importing GTK; actual GTK routing is a separate gate.
"""
import ast,unittest
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]

def subject():
 tree=ast.parse((ROOT/'src/win95lx/apps/theme_previews.py').read_text())
 cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ThemePreviews')
 methods=[n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name in ('key','key_release','active','set_focus_item','held')]
 ns={'Gdk':SimpleNamespace(keyval_name=lambda x:x,ModifierType=SimpleNamespace(CONTROL_MASK=1,SHIFT_MASK=2,MOD1_MASK=4))}
 exec(compile(ast.fix_missing_locations(ast.Module(body=[ast.ClassDef(name='Handlers',bases=[],keywords=[],body=methods,decorator_list=[])],type_ignores=[])),'<real-preview-handlers>','exec'),ns)
 w=ns['Handlers']();w.focus='close';w.tab=1;w.live=True;w.close_space_armed=False;w.pressed=None;w.inside=False;w.caret_timer=0;w.closed=0;w.area=SimpleNamespace(queue_draw=lambda:None)
 def destroy():w.closed+=1;w.live=False
 w.destroy=destroy;return w

def event(name='space',state=0):return SimpleNamespace(keyval=name,state=state)

class CloseKeyboard(unittest.TestCase):
 def test_down_and_repeat_do_not_close(self):
  w=subject();w.key(None,event());w.key(None,event());self.assertEqual(w.closed,0);self.assertTrue(w.close_space_armed)
 def test_release_activates_exactly_once(self):
  w=subject();w.key(None,event());w.key_release(None,event());w.key_release(None,event());self.assertEqual(w.closed,1)
 def test_unarmed_release_does_nothing(self):
  w=subject();w.key_release(None,event());self.assertEqual(w.closed,0)
 def test_focus_loss_cancels_release(self):
  w=subject();w.key(None,event());w.active(None,SimpleNamespace(in_=False));w.key_release(None,event());self.assertEqual(w.closed,0)
 def test_tab_away_cancels_release(self):
  w=subject();w.key(None,event());w.set_focus_item('list');w.key_release(None,event());self.assertEqual(w.closed,0)
 def test_modified_space_is_not_close(self):
  for state in (1,4):
   w=subject();w.key(None,event(state=state));self.assertEqual(w.closed,0);self.assertFalse(w.close_space_armed)
 def test_return_keeps_existing_immediate_action(self):
  w=subject();w.key(None,event('Return'));self.assertEqual(w.closed,1)

 def test_armed_close_uses_pressed_painter_state(self):
  w=subject();w.key(None,event());self.assertTrue(w.held('close'));self.assertFalse(w.held('play'))
 def test_focus_loss_removes_pressed_painter_state(self):
  w=subject();w.key(None,event());w.active(None,SimpleNamespace(in_=False));self.assertFalse(w.held('close'))


class CloseFocusRaster(unittest.TestCase):
 def painter(self,rect):
  tree=ast.parse((ROOT/'src/win95lx/apps/theme_previews.py').read_text())
  cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ThemePreviews')
  method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='draw_close')
  calls=[]
  ns={'CLOSE':(179,367,75,23),'draw_command_button':lambda *a,**kw:SimpleNamespace(focus_rect=rect)}
  exec(compile(ast.fix_missing_locations(ast.Module(body=[method],type_ignores=[])),'<real-close-painter>','exec'),ns)
  w=SimpleNamespace(focus='close',held=lambda _t:True)
  ns['draw_close'](w,SimpleNamespace(fill=lambda *args:calls.append(args)))
  return calls
 def test_measured_even_phase_clears_exact_eighty_border_pixels(self):
  cells=self.painter((183,371,67,15));self.assertEqual(len(cells),80)
  self.assertTrue(all((x+y)%2==0 and (x in (183,249)or y in (371,385)) and (w,h,color)==(1,1,'ButtonFace')for x,y,w,h,color in cells))
 def test_unfocused_button_does_not_change_face(self):self.assertEqual(self.painter(None),[])
