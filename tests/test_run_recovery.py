"""Run edit commands must preserve selection and dialog-instance ownership."""
from types import SimpleNamespace
from unittest.mock import Mock,patch
import unittest

class RunRecovery(unittest.TestCase):
    def setUp(self):
        try:
            import cairo
            import gi
        except ImportError:
            self.skipTest('Run input tests require the existing GTK/Pycairo development runtime')
        gi.require_version('Gdk','3.0');gi.require_version('Gtk','3.0')
        from win95lx.shell.run_dialog import RunDialog
        from gi.repository import Gdk,Gtk
        self.Gdk,self.Gtk=Gdk,Gtk
        self.run=RunDialog();self.shell=SimpleNamespace(state=SimpleNamespace(dialog='run'),area=SimpleNamespace(queue_draw=Mock()))

    def key(self,name,ctrl=False):
        event=SimpleNamespace(keyval=self.Gdk.keyval_from_name(name),state=self.Gdk.ModifierType.CONTROL_MASK if ctrl else 0,string='')
        self.run.handle_key(self.shell,event)

    def test_left_preserves_existing_run_caret_semantics(self):
        self.run.text='notepad';self.run.caret=7;self.run.selected=True
        self.key('Left')
        self.assertEqual(self.run.caret,6)
        self.assertFalse(self.run.selected)
        self.run.edit('x')
        self.assertEqual(self.run.text,'notepaxd')

    def test_right_preserves_existing_run_caret_semantics(self):
        self.run.text='notepad';self.run.caret=0;self.run.selected=True
        self.key('Right')
        self.assertEqual(self.run.caret,1)
        self.assertFalse(self.run.selected)

    def test_paste_from_closed_run_cannot_modify_reopened_run(self):
        clipboard=Mock()
        with patch.object(self.Gtk.Clipboard,'get',return_value=clipboard): self.key('v',ctrl=True)
        callback=clipboard.request_text.call_args.args[0]
        self.shell.state.dialog=None
        self.run.reset();self.run.text='calc';self.run.caret=4
        self.shell.state.dialog='run'
        callback(clipboard,'stale',None)
        self.assertEqual(self.run.text,'calc')
        self.shell.area.queue_draw.assert_not_called()

    def test_current_run_paste_still_works_and_filters_newlines(self):
        clipboard=Mock()
        with patch.object(self.Gtk.Clipboard,'get',return_value=clipboard): self.key('v',ctrl=True)
        clipboard.request_text.call_args.args[0](clipboard,'note\npad',None)
        self.assertEqual(self.run.text,'notepad')
        self.shell.area.queue_draw.assert_called_once()
