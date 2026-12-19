"""Portable default-off contracts; physical focus and art gates remain separate."""
import os,sys,unittest,ctypes,inspect
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
sys.path.insert(0,os.environ.get('WIN95LX_SOURCE_ROOT',str(Path(__file__).resolve().parents[1]/'src')))
from win95lx.shell.close_activation import focus_after_close
from win95lx.shell.command_button import draw_command_button
from win95lx.apps import dialogs

class HookTests(unittest.TestCase):
 def peer(self,focused):
  calls=[]
  class X:
   def XGetInputFocus(self,display,out,revert):out._obj.value=focused
   def XFlush(self,*a):pass
  class Set:
   def __call__(self,*args):calls.append(args)
  x=X();x.XSetInputFocus=Set()
  peer=NS(x=x,root=999,display=123)
  shell=NS(get_realized=lambda:True,get_window=lambda:NS(get_xid=lambda:456),taskbar_layer=NS(stacking=peer))
  return shell,calls
 def test_failed_display_preflight_preserves_desktop_keyboard_target(self):
  from win95lx.shell.app import Shell
  from win95lx.control_panel import display_body
  for focused in (False,True):
   shell=NS(desktop_focus=focused)
   with patch.object(display_body,'warm',side_effect=ValueError('missing roles')),patch.object(display_body,'show_error') as error:
    Shell.open(shell,'display')
   self.assertIs(shell.desktop_focus,focused)
   error.assert_called_once()
 def test_actual_xroot_reversion_is_default_off(self):
  shell,calls=self.peer(999);closing=NS(_win95_close_xid=789,is_active=lambda:True)
  self.assertIsNone(focus_after_close(shell,closing));self.assertEqual(calls,[])
  self.assertIs(focus_after_close(shell,closing,allow_root_reversion=True),shell);self.assertEqual(calls[0][1],456)
 def test_optional_root_reversion_never_steals_foreign_focus(self):
  shell,calls=self.peer(777);closing=NS(_win95_close_xid=789,is_active=lambda:True)
  self.assertIsNone(focus_after_close(shell,closing,allow_root_reversion=True));self.assertFalse(calls)
 def test_root_reversion_requires_cached_authoritative_owned_flag(self):
  shell,calls=self.peer(999);closing=NS(_win95_close_xid=789,is_active=lambda:False)
  self.assertIsNone(focus_after_close(shell,closing,allow_root_reversion=True));self.assertFalse(calls)
 def test_dialog_default_preserves_legacy_focus_and_optin_replaces_it(self):
  calls=[];parent=NS(get_window=lambda:NS(focus=lambda *_:calls.append('legacy')))
  dialog=NS(get_transient_for=lambda:parent,set_destroy_with_parent=lambda v:calls.append(('destroy',v)),present=lambda:None,get_window=lambda:NS(focus=lambda *_:None),run=lambda:42)
  self.assertEqual(dialogs.run_dialog(dialog),42);self.assertEqual(calls[-1],'legacy');calls.clear()
  self.assertEqual(dialogs.run_dialog(dialog,return_focus=lambda p,d:calls.append((p is parent,d is dialog))),42)
  self.assertEqual(calls,[('destroy',True),(True,True)])
 def test_dialog_rejects_invalid_callback_before_mapping(self):
  with self.assertRaises(TypeError):dialogs.run_dialog(NS(),return_focus=True)
 def test_native_command_colors_default_off(self):
  self.assertIs(inspect.signature(draw_command_button).parameters['native_colors'].default,False)
  class Font:
   height=13
   def width(self,s):return len(s)*6
  class Context:
   def save(self):pass
   def rectangle(self,*a):pass
   def clip(self):pass
   def restore(self):pass
  class Painter:
   font=Font();cr=Context()
   def __init__(self):self.colors=[];self.text_colors=[]
   def fill(self,*a):self.colors.append(a[-1])
   def text(self,*a,**kw):self.text_colors.append(a[-1])
  with patch('win95lx.shell.command_button.appearance.font',return_value=Font()):
   a=Painter();draw_command_button(a,'Apply',(0,0,75,23),enabled=False,default=True)
   b=Painter();draw_command_button(b,'Apply',(0,0,75,23),enabled=False,default=True,native_colors=False)
   c=Painter();draw_command_button(c,'Apply',(0,0,75,23),enabled=False,default=True,native_colors=True)
  self.assertEqual((a.colors,a.text_colors),(b.colors,b.text_colors));self.assertIn('GrayText',a.text_colors);self.assertNotIn('GrayText',c.text_colors);self.assertIn('WindowFrame',c.colors);self.assertIn('ButtonLight',c.colors)
if __name__=='__main__':unittest.main()
