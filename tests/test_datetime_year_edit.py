"""Native year input rules;original and GUI pixel/effect evidence are separate."""
import unittest
from win95lx.control_panel.year_edit import YearEdit

class YearEditTests(unittest.TestCase):
    def year(self):return YearEdit('1997')
    def test_replacing_all_with_2000_is_rejected_digit_by_digit(self):
        e=self.year();e.select_all()
        for digit in '2000':e.key(digit,digit)
        self.assertEqual(e.text,'1997');self.assertEqual(e.selection,[0,4]);self.assertFalse(e.sheet_modified)
    def test_replacing_last_digit_is_pending_without_sheet_modified(self):
        e=self.year();e.cursor=4;e.anchor=3;e.key('8','8')
        self.assertEqual((e.text,e.cursor,e.anchor),('1998',4,4));self.assertFalse(e.sheet_modified)
    def test_classic_tab_selection_left_advances_from_active_endpoint(self):
        e=self.year();e.select_all();e.key('Left');self.assertEqual((e.cursor,e.anchor),(3,3))
    def test_paste_validates_whole_candidate_and_does_not_mark_apply(self):
        for value in ('2000','00002000','2000\r\n1997'):
            with self.subTest(value=value):
                e=self.year();e.select_all();self.assertTrue(e.paste(value));self.assertEqual(e.number(),2000);self.assertFalse(e.sheet_modified)
    def test_invalid_paste_preserves_text_and_selection(self):
        for value in ('2','3000','abc','+2000',' 2000','2000x','۲۰۰۰'):
            with self.subTest(value=value):
                e=self.year();e.select_all();self.assertFalse(e.paste(value));self.assertEqual((e.text,e.selection),('1997',[0,4]))
    def test_partial_delete_is_rejected_but_its_selection_is_retained(self):
        e=self.year();e.cursor=e.anchor=4;e.key('BackSpace');self.assertEqual(e.text,'1997');self.assertEqual(e.selection,[3,4])
    def test_clear_is_permitted_and_normalizes_to_native_maximum(self):
        e=self.year();e.select_all();e.key('BackSpace');self.assertEqual(e.text,'');self.assertEqual(e.normalize(),2099);self.assertEqual(e.text,'2099')
    def test_spin_wraps_both_ends_and_marks_modified(self):
        e=YearEdit('2099');self.assertEqual(e.spin(1),1980);self.assertEqual(e.spin(-1),2099);self.assertEqual((e.cursor,e.anchor),(0,0));self.assertTrue(e.sheet_modified)
    def test_spin_uses_pasted_year_and_normalizes_leading_zeros(self):
        e=self.year();e.select_all();e.paste('00002000');self.assertEqual(e.spin(1),2001)
    def test_large_leading_zero_paste_is_bounded_without_global_int_policy_changes(self):
        e=self.year();e.select_all();self.assertTrue(e.paste('0'*6000+'2000'));self.assertEqual(e.number(),2000)
        e.select_all();before=e.text;self.assertFalse(e.paste('9'*30001));self.assertEqual(e.text,before)
    def test_accept_clears_only_the_control_modified_flag(self):
        e=self.year();e.spin(1);e.accept(2000);self.assertEqual(e.text,'2000');self.assertFalse(e.sheet_modified)
