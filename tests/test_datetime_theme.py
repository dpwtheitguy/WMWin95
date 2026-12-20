"""Dynamic Date/Time roles measured in independent native color vectors."""
from datetime import datetime,timezone
import json,sys,unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
from win95lx.apps.datetime import DateTimeWindow
from win95lx.control_panel.year_edit import YearEdit


class Paint:
    def __init__(self):self.fills=[];self.texts=[];self.sources=[];self.cr=Mock();self.font=NS(width=lambda text:len(text)*6)
    def fill(self,*args):self.fills.append(args)
    def text(self,*args):self.texts.append(args)
    def source(self,*args,**kwargs):self.sources.append((args,kwargs))


class DateTimeThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference=json.loads((Path(__file__).resolve().parents[1]/'config/datetime-color-reference.json').read_text())
    def draw(self,tab=0,focus=('month',),daylight=True):
        pending=NS(tzinfo=timezone.utc,zone='UTC',daylight=daylight)
        window=NS(zone_text='Current time zone:  UTC',command_mnemonics={},daylight_enabled=lambda:True,tab=tab,focus_action=focus,segment=1,controller=NS(pending=pending),value=lambda:datetime(1997,11,21,7,48,19),hit=Mock(),zones=(('UTC','UTC',0),))
        window.year_entry=YearEdit('1997');window.year_focused=False;window.year_view_start=0
        painter=Paint()
        with patch.object(Path,'read_bytes',side_effect=AssertionError('warm asset read')),patch.object(Path,'read_text',side_effect=AssertionError('warm text read')),patch('win95lx.control_panel.check_box.draw_unfocused_check_box')as checkbox:
            DateTimeWindow.draw_content(window,painter)
            painter.checkbox_calls=checkbox.call_args_list
        painter.window=window
        return painter
    def test_calendar_day_uses_caption_roles_not_list_selection_roles(self):
        painter=self.draw()
        for row in self.reference['profiles'].values():
            self.assertEqual(row['calendar_selected_background'],'ActiveTitle')
            self.assertIn((151,188,14,13,row['calendar_selected_background']),painter.fills)
            self.assertIn(('21',152,189,row['calendar_selected_text']),painter.texts)
        self.assertNotIn(('21',152,189,'HilightText'),painter.texts)
    def test_month_selected_and_unfocused_follow_distinct_native_field_roles(self):
        selected=self.draw();plain=self.draw(focus=('year',))
        self.assertIn((33,82,51,16,'Hilight'),selected.fills)
        self.assertIn(('November',34,83,'HilightText'),selected.texts)
        self.assertIn((33,82,51,16,'Window'),plain.fills)
        self.assertIn(('November',34,83,'WindowText'),plain.texts)
    def test_plain_fields_and_clock_background_use_semantic_system_brushes(self):
        painter=self.draw()
        for rect in ((117,81,59,17),(32,132,156,107),(259,224,72,16)):
            self.assertIn((*rect,'Window'),painter.fills)
        self.assertIn(('1997',118,82,'WindowText'),painter.texts)
        self.assertIn((('ButtonFace',),{'brush':True}),painter.sources)
        self.assertIn((18,271,367,17,'ButtonFace'),painter.fills)
        self.assertIn(('Current time zone:  UTC',19,272,'WindowText'),painter.texts)
    def test_zone_combo_and_unchecked_box_use_window_and_selection_roles(self):
        selected=self.draw(tab=1,focus=('zone',),daylight=False)
        self.assertIn((25,62,338,13,'Hilight'),selected.fills)
        self.assertIn(('UTC',25,62,'HilightText'),selected.texts)
        self.assertEqual(selected.checkbox_calls[0].kwargs,dict(checked=False,enabled=True))
        plain=self.draw(tab=1,focus=('daylight',))
        self.assertIn((25,62,338,13,'Window'),plain.fills)
        self.assertIn(('UTC',25,62,'WindowText'),plain.texts)

    def test_enabled_daylight_mnemonic_routes_through_shared_sheet_commands(self):
        from gi.repository import Gdk
        from win95lx.apps.property_sheet import PropertySheet
        painter=self.draw(tab=1,focus=('zone',))
        window=painter.window;window.action=Mock()
        self.assertTrue(PropertySheet.key(window,None,NS(keyval=Gdk.KEY_d,state=Gdk.ModifierType.MOD1_MASK)))
        self.assertEqual(window.focus_action,('daylight',))
        window.action.assert_called_once_with(('daylight',))

    def test_disabled_daylight_has_no_hit_target_or_mnemonic_and_keeps_reason(self):
        window=NS(tab=1,focus_action=('zone',),controller=NS(pending=NS(zone='UTC',daylight=True)),
                  value=lambda:datetime(1997,11,21),zones=(('UTC','UTC',0),),hit=Mock(),
                  daylight_enabled=lambda:False,disabled=[],command_mnemonics={})
        with patch('win95lx.control_panel.check_box.draw_unfocused_check_box')as draw:
            DateTimeWindow.draw_content(window,Paint())
        self.assertNotIn('d',window.command_mnemonics)
        self.assertNotIn(('daylight',),[call.args[1]for call in window.hit.call_args_list])
        self.assertIn('preference is retained',window.disabled[0][1])
        self.assertEqual(draw.call_args.kwargs,dict(checked=True,enabled=False))

    def test_checked_theme_base_is_redrawn_instead_of_reusing_stock_bitmap_patch(self):
        painter=self.draw(tab=1,focus=('daylight',),daylight=True)
        self.assertEqual(len(painter.checkbox_calls),1)
        self.assertEqual(painter.checkbox_calls[0].args[2],(21,277,363,16))
        self.assertEqual(painter.checkbox_calls[0].kwargs,dict(checked=True,enabled=True))
