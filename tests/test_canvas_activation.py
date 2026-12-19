"""Detached ownership policy tests; physical focus cases live in check_activation."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from unittest.mock import patch
from types import SimpleNamespace as NS
try:
 import gi
 gi.require_version('Gtk','3.0')
 from win95lx.shell import canvas_activation
 CanvasActivation=canvas_activation.CanvasActivation
except (ImportError,ValueError) as error:
 CanvasActivation=None
 IMPORT_ERROR=str(error)
else:
 IMPORT_ERROR=''
class Owner:
 def __init__(self,parent=None):self.parent=parent
 def get_transient_for(self):return self.parent
 def get_children(self):return []
@unittest.skipIf(CanvasActivation is None,IMPORT_ERROR)
class CanvasActivationTests(unittest.TestCase):
 def setUp(self):
  self.win=object();self.shell=Owner();self.layer=Owner();self.shell.taskbar_layer=self.layer;self.shell.state=NS(active=self.win);self.shell.start_context=None
  self.a=CanvasActivation.__new__(CanvasActivation);self.a.shell=self.shell;self.a.sample=canvas_activation._UNSET;self.owner=self.shell;self.a.focused=lambda:self.owner
 def test_selected_model_is_not_focus(self):
  self.owner=Owner(self.shell);self.assertFalse(self.a.canvas_active());self.assertIsNone(self.a.task({}));self.assertIs(self.shell.state.active,self.win)
 def test_root_and_pointer_grab_focus(self):
  self.assertTrue(self.a.canvas_active());self.assertIs(self.a.task({}),self.win)
 def test_system_menu_retains_only_actual_model(self):
  self.owner=self.layer;self.shell.start_context=NS(window=self.win);self.assertTrue(self.a.canvas_active());self.shell.start_context=NS(window=object());self.assertFalse(self.a.canvas_active())
 def test_start_layer_does_not_imply_canvas_focus(self):
  self.owner=self.layer;self.assertFalse(self.a.canvas_active());self.assertIsNone(self.a.task({}))
 def test_native_modal_retains_own_task_not_internal_task(self):
  app=Owner();self.owner=Owner(app);self.assertIs(self.a.task({app:'notepad'}),app);self.assertFalse(self.a.canvas_active())
 def test_skip_taskbar_parent_is_not_root_task(self):
  self.owner=Owner(self.shell);self.assertIsNone(self.a.task({Owner():'notepad'}))
 def test_unknown_focus_fails_inactive(self):
  self.owner=None;self.assertFalse(self.a.canvas_active());self.assertIsNone(self.a.task({}))
 def test_frame_samples_once_and_restores_on_error(self):
  calls=[];self.a.query_focused=lambda:(calls.append(1),self.shell)[1]
  del self.a.focused
  with self.a.frame():
   for _ in range(30):self.assertTrue(self.a.canvas_active());self.a.task({})
  self.assertEqual(len(calls),1)
  self.a.canvas_active();self.assertEqual(len(calls),2)
  with self.assertRaisesRegex(RuntimeError,'controlled'):
   with self.a.frame():raise RuntimeError('controlled')
  self.assertIs(self.a.sample,canvas_activation._UNSET)
 def test_cyclic_transient_is_bounded(self):
  self.owner=Owner();self.owner.parent=self.owner;self.assertIsNone(self.a.task({}))
 def test_query_uses_server_focus_not_virtual_active_state(self):
  class Native:
   def __init__(self,xid):self.xid=xid
   def get_window(self):return self
   def get_xid(self):return self.xid
   def is_active(self):return self.xid==101
  first,second=Native(101),Native(202)
  class X:
   def XGetInputFocus(self,display,focus,revert):focus._obj.value=202
  self.layer.stacking=NS(display=object(),x=X())
  with patch.object(canvas_activation.Gtk.Window,'list_toplevels',return_value=[first,second]):
   self.assertIs(self.a.query_focused(),second)

 def test_task_multiclick_notifications_have_no_side_effects(self):
  from win95lx.shell.app import Shell
  from gi.repository import Gdk
  owner=NS(marker=object())
  before=dict(vars(owner))
  for kind in ('task','accessory-task'):
   for event_type in (Gdk.EventType._2BUTTON_PRESS,Gdk.EventType._3BUTTON_PRESS):
    Shell.action(owner,(kind,object()),NS(type=event_type))
    self.assertEqual(vars(owner),before)
 def test_hidden_native_restores_without_stale_active_query(self):
  from win95lx.shell.app import Shell
  calls=[]
  def forbidden():raise AssertionError('A hidden native window is not the active task')
  native=NS(get_visible=lambda:False,is_active=forbidden,show_all=lambda:calls.append('show'),present=lambda:calls.append('present'),get_window=lambda:NS(focus=lambda time:calls.append('focus')),get_display=lambda:NS(sync=lambda:calls.append('sync')))
  owner=NS(state=NS(dialog=None),canvas_activation=NS(query_focused=forbidden),area=NS(queue_draw=lambda:calls.append('draw')))
  Shell.action(owner,('accessory-task',native))
  self.assertEqual(calls,['show','present','focus','sync','draw'])

if __name__=='__main__':unittest.main()
