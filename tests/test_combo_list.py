"""Viewport, native-bound geometry and drawing safety; native pixels separate."""
from pathlib import Path
from types import SimpleNamespace as NS
import sys,unittest,struct
from unittest.mock import patch
import cairo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.combo_list import ComboList
from win95lx.shell.combo_box import ComboBox
from win95lx.shell.widgets import Painter

CHOICES=tuple(map(str,(8,9,10,11,12,14,16,18,20,22,24,26,28,36,48,72)))
class Font:
    height=13
    def width(self,text):return len(text)*6
    def glyph(self,char):return 6,((0,0),)

class ListTests(unittest.TestCase):
    def model(self,width=13):
        item=ComboList(ComboBox(CHOICES,2),50,width);item.open();return item
    def test_native_initial_viewport_and_borders(self):
        item=self.model();self.assertEqual((item.height,item.rows,item.scroll,item.maximum),(171,13,2,3))
        self.assertEqual(item.row_at(1,1),2);self.assertEqual(item.row_at(35.9,169.9),14)
        for x,y in((0,1),(36,1),(49,1),(1,0),(1,170),(1,171),(-1,5)):
            self.assertIsNone(item.row_at(x,y))
    def test_native_thumb_geometry_for_both_metrics(self):
        for width,thumb,top in((13,116,31),(16,111,33)):
            item=self.model(width);self.assertEqual((item.bar.thumb,item.bar.thumb_top(item.scroll)),(thumb,top))
            for n in range(item.maximum+1):self.assertEqual(item.bar.value_at(item.bar.thumb_top(n)),n)
    def test_selection_reveals_at_endpoints_without_resetting_view(self):
        item=self.model();item.step(1);self.assertEqual((item.model.value,item.scroll),(3,2))
        item.step(999);self.assertEqual((item.model.value,item.scroll),(15,3))
        item.step(-999);self.assertEqual((item.model.value,item.scroll),(0,0))
    def test_short_list_has_no_scroll_gutter(self):
        item=ComboList(ComboBox(('A','B'),1),50);item.open()
        self.assertEqual((item.height,item.gutter,item.scroll),(28,0,0));self.assertEqual(item.row_at(48,27-0.1),1)
    def test_invalid_profiles_fail_before_drawing(self):
        for kwargs in(dict(width=True),dict(width=16),dict(width=50,scrollbar_width=14),dict(width=50,max_rows=0)):
            with self.assertRaises(ValueError):ComboList(ComboBox(CHOICES,2),**kwargs)
        for choices,value in(((),0),(('x\ny',),0),(('x',),2),(('x',),True)):
            with self.assertRaises(ValueError):ComboList(ComboBox(choices,value),50)
    def test_long_labels_and_scrollbar_cannot_overwrite_surroundings(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,80,200);cr=cairo.Context(image);cr.set_source_rgb(.1,.2,.3);cr.paint();before=bytes(image.get_data())
        item=ComboList(ComboBox(tuple('x'*200 for _ in range(16)),2),50);item.open();item.draw(Painter(cr,Font()),7,5);image.flush();after=bytes(image.get_data());stride=image.get_stride()
        for x,y in((6,5),(57,5),(20,4),(20,176),(79,199)):
            offset=y*stride+x*4;self.assertEqual(after[offset:offset+4],before[offset:offset+4])
    def test_paint_is_io_free_and_restores_clip_on_failure(self):
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,80,200);cr=cairo.Context(image);p=Painter(cr,Font());clip=cr.clip_extents();item=self.model()
        with patch.object(Path,'read_bytes',side_effect=AssertionError('paint I/O')):item.draw(p)
        self.assertEqual(cr.clip_extents(),clip)
        with patch.object(p,'text',side_effect=RuntimeError('glyph unavailable')):
            with self.assertRaises(RuntimeError):item.draw(p)
        self.assertEqual(cr.clip_extents(),clip)



class VisualActivation(unittest.TestCase):
    def test_only_a_visible_unfinished_owned_popup_preserves_caption_activation(self):
        import gi
        gi.require_version('Gtk','3.0')
        from win95lx.shell.window_activation import visual_active
        owner=NS(is_active=lambda:False,win95_combo_popup=None)
        self.assertFalse(visual_active(owner))
        popup=NS(finished=False,owner=owner,get_visible=lambda:True)
        owner.win95_combo_popup=popup;self.assertTrue(visual_active(owner))
        popup.finished=True;self.assertFalse(visual_active(owner))
        popup.finished=False;popup.get_visible=lambda:False;self.assertFalse(visual_active(owner))
        popup.get_visible=lambda:True;popup.owner=object();self.assertFalse(visual_active(owner))
        owner.is_active=lambda:True;self.assertTrue(visual_active(owner))


class InputFocus(unittest.TestCase):
    def test_authoritative_x11_focus_overrides_virtual_gtk_state(self):
        import gi
        gi.require_version('Gtk','3.0')
        from win95lx.shell.window_activation import has_input_focus
        from unittest.mock import Mock
        focused=[123]
        def query(_display,focus,_revert):focus._obj.value=focused[0]
        peer=NS(display=object(),x=NS(XGetInputFocus=query))
        root=NS(taskbar_layer=NS(stacking=peer))
        display=NS(sync=Mock())
        window=NS(get_realized=lambda:True,get_display=lambda:display,get_window=lambda:NS(get_xid=lambda:123),get_transient_for=lambda:root,has_toplevel_focus=lambda:True)
        self.assertTrue(has_input_focus(window))
        focused[0]=456;self.assertFalse(has_input_focus(window));self.assertEqual(display.sync.call_count,2)
        window.get_realized=lambda:False;self.assertFalse(has_input_focus(window))


class PressNotifications(unittest.TestCase):
    def test_supplemental_double_and_triple_events_do_not_toggle_again(self):
        import gi
        gi.require_version('Gtk','3.0')
        from gi.repository import Gdk
        from win95lx.apps.combo_popup import ComboPopup
        from unittest.mock import Mock
        popup=NS(finished=False,list=NS(width=50,height=171),get_position=lambda:(0,21),owner=NS(get_position=lambda:(0,0)),anchor=(0,0,50,21),field_arrow=13,finish=Mock(return_value=True))
        for kind in(Gdk.EventType._2BUTTON_PRESS,Gdk.EventType._3BUTTON_PRESS):
            self.assertTrue(ComboPopup.press(popup,None,NS(type=kind,x_root=40,y_root=10,button=1)))
        popup.finish.assert_not_called()
        self.assertTrue(ComboPopup.press(popup,None,NS(type=Gdk.EventType.BUTTON_PRESS,x_root=40,y_root=10,button=1)))
        popup.finish.assert_called_once_with(None)

if __name__=='__main__':unittest.main()
