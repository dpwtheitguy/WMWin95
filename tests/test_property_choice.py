"""Read-only selection effects,failures and Date/Time popup contracts.

Actual GTK input/grab ownership and native pixels have independent guest gates.
"""
import sys
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.apps.property_choice import ReadOnlySelection,PropertyChoicePopup
from win95lx.apps.datetime import DateTimeWindow


class SelectionTests(unittest.TestCase):
    def test_keyboard_commit_notifies_once_and_redundant_commit_is_silent(self):
        callback=Mock();model=ReadOnlySelection(('A','B','C'),0,callback)
        self.assertFalse(model.get_has_entry());self.assertEqual(model.get_model(),(('A',),('B',),('C',)))
        model.set_active(1);model.set_active(1)
        callback.assert_called_once_with(1);self.assertEqual(model.get_active(),1)

    def test_callback_failure_restores_last_selection(self):
        model=ReadOnlySelection(('A','B'),0,Mock(side_effect=RuntimeError('failed')))
        with self.assertRaises(RuntimeError):model.set_active(1)
        self.assertEqual(model.get_active(),0)

    def test_detached_callback_cannot_reach_destroyed_owner(self):
        callback=Mock();model=ReadOnlySelection(('A','B'),0,callback)
        model.callback=None;model.set_active(1);callback.assert_not_called()

    def test_rejects_invalid_labels_and_indices_before_use(self):
        for choices,value in (((),0),(('A',),True),(('A',),-1),(('A',),1),(('A\nB',),0),((None,),0)):
            with self.assertRaises(ValueError):ReadOnlySelection(choices,value,Mock())
        model=ReadOnlySelection(('A','B'),0,Mock())
        for value in (True,-1,2):
            with self.assertRaises(ValueError):model.set_active(value)
        self.assertEqual(model.get_active(),0)

    def test_datetime_uses_native_field_rectangles_and_row_counts(self):
        window=NS(value=lambda:datetime(1997,11,21),edit=Mock(),area=Mock(),
                  zones=(('Pacific','America/Los_Angeles',-480),),
                  controller=NS(pending=NS(zone='America/Los_Angeles')),select_zone=Mock())
        with patch('win95lx.apps.property_choice.PropertyChoicePopup')as popup:
            DateTimeWindow.action(window,('month',))
            self.assertEqual(popup.call_args.args[1],(30,79,75,21))
            self.assertEqual(popup.call_args.kwargs,dict(max_rows=12))
            popup.call_args.args[4](0);window.edit.assert_called_once_with(month=1)
            DateTimeWindow.action(window,('zone',))
            self.assertEqual(popup.call_args.args[1],(21,58,362,21))
            self.assertEqual(popup.call_args.kwargs,dict(max_rows=15))
            popup.call_args.args[4](0);window.select_zone.assert_called_once_with(0)

    def test_reopening_field_closes_existing_owned_popup(self):
        current=Mock(finished=False);window=NS(win95_combo_popup=current)
        with patch('win95lx.apps.property_choice.PropertyChoicePopup')as popup:
            DateTimeWindow.action(window,('month',));popup.assert_not_called()
        current.finish.assert_called_once_with(None)
    def test_native_field_opens_on_press_without_arming_a_second_release_action(self):
        window=NS(hits=[((30,79,75,21),('month',))],contains=DateTimeWindow.contains,
                  pressed=('month',),action=Mock(),area=Mock())
        window.finish_year=lambda:DateTimeWindow.finish_year(window)
        result=DateTimeWindow.press(window,None,NS(button=1,x=100,y=90))
        self.assertTrue(result);self.assertIsNone(window.pressed)
        self.assertEqual(window.focus_action,('month',));window.action.assert_called_once_with(('month',))
    def test_late_key_after_teardown_cannot_use_detached_owner(self):
        from gi.repository import Gdk
        state=NS(finished=True,owner=None,list=NS(model=NS(value=0)),finish=Mock())
        self.assertTrue(PropertyChoicePopup.key(state,None,NS(keyval=Gdk.KEY_Tab,state=0)))
        state.finish.assert_not_called()
    def test_alt_arrows_close_readonly_list_without_moving_selection(self):
        from gi.repository import Gdk
        state=NS(finished=False,list=NS(model=NS(value=4)),finish=Mock(return_value=True))
        for key in (Gdk.KEY_Up,Gdk.KEY_Down):
            state.finish.reset_mock()
            self.assertTrue(PropertyChoicePopup.key(state,None,NS(keyval=key,state=Gdk.ModifierType.MOD1_MASK)))
            state.finish.assert_called_once_with(4)
    def test_plain_space_on_closed_field_does_not_open_or_select(self):
        from gi.repository import Gdk
        for kind in ('month','zone'):
            state=NS(focus_action=(kind,),value=lambda:datetime(1997,11,21),action=Mock())
            self.assertTrue(DateTimeWindow.key(state,None,NS(keyval=Gdk.KEY_space,state=0)))
            state.action.assert_not_called()


if __name__=='__main__':unittest.main()
