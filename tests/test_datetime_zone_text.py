"""Applied names and window preview clocks; actual native/guest evidence is separate."""
from pathlib import Path
from types import SimpleNamespace as NS
from datetime import datetime,timezone
from dataclasses import replace,asdict
from unittest.mock import Mock,patch
import tempfile,json,unittest
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
from win95lx.apps.datetime import DateTimeWindow
from win95lx.control_panel.datetime_settings import DateTimePreferences,DateTimeController,current_zone_text

NAMES={'America/Los_Angeles':('Pacific Standard Time','Pacific Daylight Time'),
       'Asia/Kolkata':('India Standard Time','India Daylight Time')}
WINTER=datetime(1997,11,21,19,30,tzinfo=timezone.utc).timestamp()
SUMMER=datetime(1997,7,21,18,30,tzinfo=timezone.utc).timestamp()

class Backend:
    def __init__(self,prefs=None):self.prefs=prefs or DateTimePreferences();self.fail=False
    def preferences(self):return self.prefs
    def snapshot(self):return self.prefs
    def restore(self,old):self.prefs=old
    def apply(self,prefs,edited):
        self.prefs=prefs
        if self.fail:raise OSError('Permission denied')

class ZoneTextTests(unittest.TestCase):
    def test_original_standard_daylight_names_and_exact_prefix(self):
        prefs=DateTimePreferences()
        self.assertEqual(current_zone_text(prefs,NAMES,WINTER),'Current time zone:  Pacific Standard Time')
        self.assertEqual(current_zone_text(prefs,NAMES,SUMMER),'Current time zone:  Pacific Daylight Time')
        self.assertEqual(current_zone_text(replace(prefs,daylight=False),NAMES,SUMMER),'Current time zone:  Pacific Standard Time')
        self.assertEqual(current_zone_text(DateTimePreferences('Asia/Kolkata'),NAMES,SUMMER),'Current time zone:  India Standard Time')
    def test_unknown_linux_zone_has_explicit_existing_abbreviation_fallback(self):
        self.assertEqual(current_zone_text(DateTimePreferences('Etc/UTC'),NAMES,WINTER),'Current time zone:  UTC')
    def test_pending_zone_does_not_convert_unedited_clock_before_apply(self):
        w=NS(controller=NS(applied=DateTimePreferences(),pending=DateTimePreferences('Asia/Kolkata'),edited=None),clock=lambda:WINTER)
        self.assertEqual(DateTimeWindow.value(w),datetime(1997,11,21,11,30))
        w.controller.edited=datetime(1997,7,21,12)
        w.controller.time_pending=True
        w.clock=Mock(side_effect=AssertionError('explicit edit should not sample clock'))
        self.assertEqual(DateTimeWindow.value(w),w.controller.edited)
    def test_saved_zone_cannot_override_a_different_observed_system_zone(self):
        with tempfile.TemporaryDirectory()as d:
            path=Path(d)/'prefs';path.write_text(json.dumps(asdict(DateTimePreferences())))
            backend=Backend(DateTimePreferences('Asia/Kolkata'))
            c=DateTimeController(path,backend)
            self.assertEqual(c.applied,backend.prefs);self.assertEqual(c.pending,backend.prefs)
            self.assertEqual(json.loads(path.read_text())['zone'],'America/Los_Angeles')
    def test_saved_regional_identity_is_retained_when_fixed_system_zone_matches(self):
        with tempfile.TemporaryDirectory()as d:
            path=Path(d)/'prefs';saved=DateTimePreferences('Europe/Berlin',False)
            path.write_text(json.dumps(asdict(saved)))
            c=DateTimeController(path,Backend(DateTimePreferences('Europe/Paris',False)))
            self.assertEqual(c.applied,saved);self.assertEqual(c.pending,saved)
    def test_apply_revision_changes_only_after_success_not_pending_cancel_or_failure(self):
        with tempfile.TemporaryDirectory()as d:
            backend=Backend();c=DateTimeController(Path(d)/'prefs',backend)
            c.pending=DateTimePreferences('Asia/Kolkata');self.assertEqual(c.apply_revision,0)
            backend.fail=True
            with self.assertRaises(OSError):c.apply()
            self.assertEqual(c.apply_revision,0);self.assertEqual(c.applied,DateTimePreferences())
            backend.fail=False
            with patch('win95lx.control_panel.preferences.save_preferences',side_effect=OSError('Full disk')):
                with self.assertRaises(OSError):c.apply()
            self.assertEqual(c.apply_revision,0);self.assertEqual(backend.prefs,DateTimePreferences())
            self.assertFalse(c.path.exists())
            c.apply();self.assertEqual(c.apply_revision,1)
            c.pending=DateTimePreferences();c.cancel();self.assertEqual(c.apply_revision,1)
            reopened=DateTimeController(c.path,backend);self.assertEqual(reopened.apply_revision,0)
