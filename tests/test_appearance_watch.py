import unittest
from copy import deepcopy
from win95lx.apps.gtk_controls import watch_system_appearance
from win95lx.control_panel.theme_appearance import appearance
class Widget:
 def __init__(self):self.calls=0;self.destroyers=[]
 def queue_draw(self):self.calls+=1
 def connect(self,signal,callback):assert signal=='destroy';self.destroyers.append(callback)
 def destroy(self):
  for callback in self.destroyers:callback(self)
class WatchTests(unittest.TestCase):
 def setUp(self):self.old=deepcopy(appearance.values['colors']);self.widgets=[]
 def tearDown(self):
  for w in self.widgets:w.destroy()
  appearance.update('colors',self.old)
 def test_live_change_redraws_without_touching_pending_data(self):
  w=Widget();w.pending='draft';self.widgets.append(w);watch_system_appearance(w);colors=deepcopy(self.old);colors['Window']=[73,93,113];appearance.update('colors',colors);self.assertEqual(w.calls,1);self.assertEqual(w.pending,'draft')
 def test_repeat_registration_is_idempotent(self):
  w=Widget();self.widgets.append(w);watch_system_appearance(w);watch_system_appearance(w);self.assertEqual(len(w.destroyers),1)
 def test_destroy_releases_listener_and_repeat_destroy_is_safe(self):
  w=Widget();self.widgets.append(w);before=len(appearance.listeners);watch_system_appearance(w);w.destroy();w.destroy();self.assertEqual(len(appearance.listeners),before)
 def test_destroyed_widget_not_redrawn(self):
  w=Widget();self.widgets.append(w);watch_system_appearance(w);w.destroy();appearance.update('colors',self.old);self.assertEqual(w.calls,0)
 def test_explicit_callback_supported(self):
  w=Widget();self.widgets.append(w);out=[];watch_system_appearance(w,lambda:out.append('change'));appearance.update('colors',self.old);self.assertEqual(out,['change'])
 def test_invalid_callback_rejected_before_registration(self):
  w=Widget();before=len(appearance.listeners)
  with self.assertRaises(TypeError):watch_system_appearance(w,123)
  self.assertEqual(len(appearance.listeners),before)
