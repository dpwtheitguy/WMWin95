"""Actual applet command/focus contracts, separate from native pixel/input QA."""
import unittest
from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace as NS
from unittest.mock import Mock
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
from win95lx.apps.datetime import DateTimeWindow
from win95lx.control_panel.datetime_settings import DateTimePreferences

class DaylightTests(unittest.TestCase):
    def window(self,zone,checked):
        pending=DateTimePreferences(zone,checked)
        w=NS(controller=NS(pending=pending,applied=pending,edited=None),tab=1,area=Mock(),
             daylight_catalog={'America/Los_Angeles':True,'Asia/Kolkata':False},
             zones=(('Pacific','America/Los_Angeles',-480),('India','Asia/Kolkata',330)),
             value=lambda:datetime(2026,7,1),segment=0)
        w.daylight_enabled=lambda:DateTimeWindow.daylight_enabled(w)
        return w
    def test_disabled_command_cannot_change_checked_or_unchecked_preference(self):
        for checked in (False,True):
            w=self.window('Asia/Kolkata',checked);before=w.controller.pending
            DateTimeWindow.action(w,('daylight',));self.assertEqual(w.controller.pending,before)
    def test_enabled_command_toggles_both_ways_without_changing_zone(self):
        w=self.window('America/Los_Angeles',True)
        DateTimeWindow.action(w,('daylight',));self.assertEqual(w.controller.pending,DateTimePreferences('America/Los_Angeles',False))
        DateTimeWindow.action(w,('daylight',));self.assertEqual(w.controller.pending,w.controller.applied)
    def test_crossing_zones_preserves_each_preference_and_skips_disabled_tab(self):
        for checked in (False,True):
            w=self.window('America/Los_Angeles',checked)
            self.assertIn(('daylight',),DateTimeWindow.focus_order(w))
            DateTimeWindow.select_zone(w,1)
            self.assertEqual(w.controller.pending.daylight,checked)
            self.assertEqual(DateTimeWindow.focus_order(w)[:2],[('zone',),('ok',)])
            DateTimeWindow.select_zone(w,0)
            self.assertEqual(w.controller.pending.daylight,checked)
            self.assertIn(('daylight',),DateTimeWindow.focus_order(w))
    def test_non_native_linux_zone_keeps_prior_enabled_behavior(self):
        self.assertTrue(self.window('Europe/Paris',True).daylight_enabled())

    def test_disabled_alt_d_ignores_stale_enabled_command_before_repaint(self):
        from gi.repository import Gdk
        for checked in (False,True):
            w=self.window('Asia/Kolkata',checked);w.focus_action=('zone',)
            w.command_mnemonics={'d':('daylight',)};w.action=Mock()
            before=w.controller.pending
            self.assertTrue(DateTimeWindow.key(w,None,NS(keyval=Gdk.KEY_d,state=Gdk.ModifierType.MOD1_MASK)))
            self.assertEqual(w.focus_action,('zone',));self.assertEqual(w.controller.pending,before)
            w.action.assert_not_called()
    def test_enabled_alt_d_works_before_any_command_table_repaint(self):
        from gi.repository import Gdk
        w=self.window('America/Los_Angeles',True);w.focus_action=('zone',);w.command_mnemonics={}
        w.action=lambda action:DateTimeWindow.action(w,action)
        self.assertTrue(DateTimeWindow.key(w,None,NS(keyval=Gdk.KEY_d,state=Gdk.ModifierType.MOD1_MASK)))
        self.assertEqual(w.focus_action,('daylight',));self.assertFalse(w.controller.pending.daylight)
    def test_date_group_alt_d_focuses_month_without_toggling_hidden_checkbox(self):
        from gi.repository import Gdk
        w=self.window('America/Los_Angeles',True);w.tab=0;w.focus_action=('year',)
        w.command_mnemonics={'d':('daylight',)};w.action=Mock();before=w.controller.pending
        self.assertTrue(DateTimeWindow.key(w,None,NS(keyval=Gdk.KEY_d,state=Gdk.ModifierType.MOD1_MASK)))
        self.assertEqual(w.focus_action,('month',));self.assertEqual(w.controller.pending,before)
        w.action.assert_not_called()
    def test_tab_transition_clears_stale_daylight_mapping_before_repaint(self):
        w=self.window('America/Los_Angeles',True);w.tab=0
        w.command_mnemonics={'d':('daylight',),'a':('apply',)}
        DateTimeWindow.tab_changed(w)
        self.assertEqual(w.focus_action,('month',));self.assertEqual(w.command_mnemonics,{'a':('apply',)})
