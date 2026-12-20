"""Require evidence context without opening a host display or reading app text."""
from copy import deepcopy
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'dev'))
from gui_capture_context import validate_context
from win95lx.control_panel.theme_appearance import DEFAULTS

class CaptureContextTests(unittest.TestCase):
    def context(self):return dict(schema=1,window=dict(rect=[110,110,404,341],xid=12,visible=True,active=True,scale_factor=1),screen=dict(size=[800,600],depth=24,gdk_dpi=96.,gtk_xft_dpi=98304),appearance=deepcopy(DEFAULTS),input_focus=dict(xid=12),locale='en_US.UTF-8',environment={},display_preferences=None)
    def test_complete_context_is_not_required_to_have_owner_focus(self):
        c=self.context();c['input_focus']['xid']=17;self.assertIs(validate_context(c),c)
    def test_missing_conditions_hold_a_capture(self):
        for key in ('locale','appearance','input_focus','screen','display_preferences'):
            c=self.context();del c[key]
            with self.subTest(key=key),self.assertRaises(ValueError):validate_context(c)
    def test_invalid_or_missing_role_values_are_rejected(self):
        c=self.context();c['appearance']['colors']['ButtonFace']=[192,192,999]
        with self.assertRaises(ValueError):validate_context(c)
    def test_missing_actual_focus_cannot_be_replaced_with_gtk_activation(self):
        c=self.context();c['input_focus']={}
        with self.assertRaises(ValueError):validate_context(c)
    def test_empty_window_or_unknown_depth_is_not_a_pixel_condition(self):
        for field in ('window','depth'):
            c=self.context()
            if field=='window':c['window']['rect']=[0,0,0,0]
            else:c['screen']['depth']=0
            with self.subTest(field=field),self.assertRaises(ValueError):validate_context(c)
