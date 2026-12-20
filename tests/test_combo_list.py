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
    def test_readonly_focus_is_explicit_and_bounded_to_selected_row(self):
        from unittest.mock import Mock
        item=self.model();focus=Mock();p=Painter(cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24,80,200)),Font())
        item.draw(p,7,5,focus_pattern=focus)
        focus.draw.assert_called_once_with(p,'10',10,6,(8,6,35,13),(8,6))
        focus.reset_mock();item.draw(p);focus.draw.assert_not_called()
    def test_datetime_fifteen_rows_preserve_native_selection_and_viewport(self):
        item=ComboList(ComboBox(tuple(str(n)for n in range(52)),4),362,16,max_rows=15);item.open()
        self.assertEqual((item.height,item.rows,item.scroll,item.maximum),(197,15,4,37))
        item.step(14);self.assertEqual((item.model.value,item.scroll),(18,4))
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
        gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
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


class CustomOpening(unittest.TestCase):
    def test_native_custom_and_prefix_opening_never_fabricates_a_first_row(self):
        from win95lx.control_panel.combo_list import opening_selection
        for text,index in(('18.5',-1),('7',15),('99',-1),('10',2)):
            selected=opening_selection(CHOICES,text)
            self.assertEqual(selected,index)
            item=ComboList(ComboBox(CHOICES,selected),50);item.open()
            self.assertEqual(item.scroll,max(0,min(index,3)))
        item=ComboList(ComboBox(CHOICES,-1),50);item.open();item.step(1)
        self.assertEqual((item.model.value,item.scroll),(0,0))

    def test_keyboard_changes_field_immediately_and_escape_keeps_it(self):
        import gi
        gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
        from gi.repository import Gdk
        from win95lx.apps.combo_popup import ComboPopup
        from unittest.mock import Mock
        entry=Mock();combo=Mock();combo.get_has_entry.return_value=True;combo.get_child.return_value=entry
        item=ComboList(ComboBox(CHOICES,-1),50);item.open()
        popup=NS(finished=False,list=item,combo=combo,entry=entry,updating=False,area=Mock(),finish=Mock(return_value=True))
        popup.keyboard_selection=lambda:ComboPopup.keyboard_selection(popup)
        ComboPopup.key(popup,None,NS(keyval=Gdk.keyval_from_name('Down'),state=0))
        combo.set_active.assert_called_once_with(0)
        entry.select_region.assert_called_once_with(0,-1)
        ComboPopup.key(popup,None,NS(keyval=Gdk.keyval_from_name('Escape'),state=0))
        popup.finish.assert_called_once_with(None)
        self.assertEqual(combo.set_active.call_count,1)


class EditablePopup(unittest.TestCase):
    def test_home_end_and_typing_route_to_edit_child_without_list_navigation(self):
        import gi
        gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
        from gi.repository import Gdk
        from win95lx.apps.combo_popup import ComboPopup
        from unittest.mock import Mock
        item=ComboList(ComboBox(CHOICES,2),50);item.open()
        popup=NS(finished=False,list=item,entry=object(),edit_key=Mock(return_value=True),keyboard_selection=Mock())
        for name in('Home','End','2','BackSpace'):
            event=NS(keyval=Gdk.keyval_from_name(name),state=0)
            self.assertTrue(ComboPopup.key(popup,None,event))
        self.assertEqual(popup.edit_key.call_count,4)
        popup.keyboard_selection.assert_not_called()
        self.assertEqual((item.model.value,item.scroll),(2,2))

    def test_typing_clears_selection_and_scrolls_to_prefix_without_committing(self):
        from win95lx.apps.combo_popup import ComboPopup
        from unittest.mock import Mock
        item=ComboList(ComboBox(CHOICES,2),50);item.open()
        popup=NS(finished=False,updating=False,list=item,area=Mock(),combo=Mock())
        ComboPopup.edited(popup,NS(get_text=lambda:'2'))
        self.assertEqual((item.model.value,item.scroll),(-1,3))
        popup.combo.set_active.assert_not_called()
        popup.updating=True;item.model.value=0
        ComboPopup.edited(popup,NS(get_text=lambda:'99'))
        self.assertEqual(item.model.value,0)

    def test_close_discards_edit_text_but_preserves_last_keyboard_selection(self):
        from win95lx.apps.combo_popup import ComboPopup
        from unittest.mock import Mock
        for index,text in((2,'10'),(-1,'18.5'),(0,'8')):
            entry=Mock();combo=Mock()
            popup=NS(finished=False,owner=NS(get_visible=lambda:True,present=Mock()),combo=combo,restore=None,entry=entry,committed_index=index,committed_text=text,cleanup=Mock(),destroy=Mock())
            self.assertTrue(ComboPopup.finish(popup,-1))
            combo.set_active.assert_called_once_with(index)
            if index<0:entry.set_text.assert_called_once_with(text)
            else:entry.set_text.assert_not_called()


class OutsideClickFocusTests(unittest.TestCase):
    def test_owner_menu_restores_document_but_peer_click_does_not_raise_owner(self):
        import gi
        gi.require_version('Gtk','3.0')
        from gi.repository import Gdk
        from unittest.mock import Mock
        from win95lx.apps.combo_popup import ComboPopup
        owner=NS(get_position=lambda:(80,65),get_size=lambda:(600,411))
        popup=NS(finished=False,list=NS(width=50,height=171),get_position=lambda:(336,163),owner=owner,anchor=(256,66,50,21),field_arrow=13,finish=Mock(return_value=True))
        with patch('win95lx.apps.combo_popup.dismiss_and_replay',side_effect=lambda e,f:f()):
            for x,y,restore in((100,100,True),(750,100,False),(70,100,False),(100,500,False)):
                popup.finish.reset_mock()
                ComboPopup.press(popup,None,NS(type=Gdk.EventType.BUTTON_PRESS,x_root=x,y_root=y,button=1))
                popup.finish.assert_called_once_with(None,restore=restore)

    def test_first_owner_menubar_click_is_consumed_after_native_closeup(self):
        import gi
        gi.require_version('Gtk','3.0')
        from gi.repository import Gdk
        from unittest.mock import Mock
        from win95lx.apps.combo_popup import ComboPopup
        bar=NS(get_mapped=lambda:True,translate_coordinates=lambda owner,x,y:(4,22),get_allocated_width=lambda:592,get_allocated_height=lambda:20)
        owner=NS(get_position=lambda:(80,65),get_size=lambda:(600,411),menubar=bar)
        popup=NS(finished=False,list=NS(width=50,height=171),get_position=lambda:(336,163),owner=owner,anchor=(256,66,50,21),field_arrow=13,finish=Mock(return_value=True))
        with patch('win95lx.apps.combo_popup.dismiss_and_replay')as replay:
            ComboPopup.press(popup,None,NS(type=Gdk.EventType.BUTTON_PRESS,x_root=100,y_root=96,button=1))
        popup.finish.assert_called_once_with(None);replay.assert_not_called()
