"""Native Edit102 paste vectors; strict symbol-field behavior remains separate."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.shell.text_entry import SingleLineEdit,ClassicEdit

class SingleLineTests(unittest.TestCase):
    def test_paste_uses_only_first_crlf_line(self):
        entry=SingleLineEdit(limit=30000)
        self.assertTrue(entry.paste('ab\r\ncd'))
        self.assertEqual((entry.text,entry.selection),('ab',[2,2]))

    def test_only_cr_terminates_other_measured_controls_remain_literal(self):
        for value,expected in (('ab\ncd','ab\ncd'),('ab\rcd','ab'),
                               ('ab\x01cd','ab\x01cd'),('ab\x7fcd','ab\x7fcd')):
            with self.subTest(value=value):
                entry=SingleLineEdit(limit=30000)
                self.assertTrue(entry.paste(value))
                self.assertEqual((entry.text,entry.selection),(expected,[len(expected)]*2))

    def test_tab_is_literal_in_plain_edit(self):
        entry=SingleLineEdit(limit=30000)
        self.assertTrue(entry.paste('ab\tcd'))
        self.assertEqual((entry.text,entry.selection),('ab\tcd',[5,5]))

    def test_full_native_limit_refuses_additional_characters(self):
        entry=SingleLineEdit('a'*30000,30000,30000,limit=30000)
        self.assertFalse(entry.paste('XYZ'))
        self.assertEqual((len(entry.text),entry.selection),(30000,[30000,30000]))
        self.assertTrue(entry.text.endswith('aaa'))

    def test_paste_replaces_only_available_capacity(self):
        entry=SingleLineEdit('a'*30000,30000,29999,limit=30000)
        self.assertTrue(entry.paste('XYZ'))
        self.assertEqual((len(entry.text),entry.selection),(30000,[30000,30000]))
        self.assertTrue(entry.text.endswith('aaX'))

    def test_reversed_selected_range_has_same_capacity(self):
        entry=SingleLineEdit('a'*30000,29999,30000,limit=30000)
        self.assertTrue(entry.paste('XYZ'))
        self.assertEqual(entry.text[-3:],'aaX')
        self.assertEqual(entry.selection,[30000,30000])

    def test_readonly_and_empty_clipboard_preserve_selection(self):
        for readonly,value in ((True,'new'),(False,None),(False,'')):
            with self.subTest(readonly=readonly,value=value):
                entry=SingleLineEdit('original',0,8,read_only=readonly,limit=30000)
                self.assertFalse(entry.paste(value))
                self.assertEqual((entry.text,entry.selection),('original',[0,8]))

    def test_plain_paste_does_not_relax_strict_symbol_fields(self):
        entry=ClassicEdit('before',6,6,limit=80)
        for text in ('ab\tcd','ab\r\ncd','x'*81):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):entry.paste(text)
                self.assertEqual((entry.text,entry.selection),('before',[6,6]))

if __name__=='__main__':unittest.main()
