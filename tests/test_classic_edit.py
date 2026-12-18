"""Single-line Regional edits. Native expectations are independent of the implementation."""
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.shell.text_entry import TextEntry,ClassicEdit

class ClassicTests(unittest.TestCase):
    def test_default_entry_unaffected(self):
        edit=TextEntry('hh mm ss',8,8)
        self.assertTrue(edit.key('a',ctrl=True));self.assertEqual(edit.selection,[0,8])
        edit.key('Left');self.assertEqual(edit.selection,[0,0])

    def test_native_direction_and_control_a(self):
        # Native Regional Time style in all three OSR2.5 reference profiles.
        entry=ClassicEdit('hh mm ss')
        steps=[('End',8,8,8),('Ctrl+a',8,8,8),('Home',0,0,0),
               ('Shift+End',0,8,8),('Left',7,7,7),('Shift+Home',0,7,0),
               ('Right',1,1,1),('End',8,8,8),('Shift+Home',0,8,0),
               ('Left',0,0,0),('Shift+Right',0,1,1),('Shift+Right',0,2,2),
               ('Shift+Right',0,3,3),('Shift+Left',0,2,2),('Ctrl+a',0,2,2),
               ('End',8,8,8),('Ctrl+Left',6,6,6),('Ctrl+Right',8,8,8),
               ('Home',0,0,0),('Ctrl+Shift+Right',0,3,3)]
        for keys,left,right,caret in steps:
            entry.key(keys.split('+')[-1],ctrl='Ctrl+'in keys,shift='Shift+'in keys)
            self.assertEqual((entry.selection,entry.cursor),([left,right],caret),keys)

    def test_time_format_word_and_anchor(self):
        edit=ClassicEdit('hh:mm:ss tt',11,11)
        edit.key('Left',ctrl=True,shift=True);self.assertEqual(edit.selection,[9,11])
        edit.key('Left',ctrl=True,shift=True);self.assertEqual(edit.selection,[0,11])
        edit.key('Right',ctrl=True);self.assertEqual(edit.selection,[9,9])

    def test_whitespace_and_empty_boundary(self):
        for text,start,expected in [('',0,0),('a  b',0,3),('a  b',1,3),('a  b',4,4)]:
            edit=ClassicEdit(text,start,start);edit.key('Right',ctrl=True)
            self.assertEqual(edit.selection,[expected,expected])
        edit=ClassicEdit('a  b',3,3);edit.key('Left',ctrl=True)
        self.assertEqual(edit.selection,[0,0])

    def test_measured_clipboard_chords(self):
        for key,ctrl,shift,kind in [('c',1,0,'copy'),('Insert',1,0,'copy'),
                                   ('X',1,0,'cut'),('Delete',0,1,'cut'),
                                   ('v',1,0,'paste'),('Insert',0,1,'paste')]:
            self.assertEqual(ClassicEdit.clipboard_command(key,ctrl,shift),kind)
        self.assertIsNone(ClassicEdit.clipboard_command('c',False,False))

    def test_clipboard_keeps_directional_ranges_and_cut_paste(self):
        edit=ClassicEdit('hh:mm:ss tt',9,11);copies=[]
        self.assertTrue(edit.copy(copies.append));self.assertEqual(copies,['tt'])
        self.assertEqual((edit.cursor,edit.anchor),(9,11))
        self.assertTrue(edit.copy(copies.append,cut=True));self.assertEqual(edit.text,'hh:mm:ss ')
        self.assertEqual(edit.selection,[9,9]);self.assertFalse(edit.copy(copies.append))
        self.assertTrue(edit.paste(copies[-1]));self.assertEqual(edit.text,'hh:mm:ss tt')
        self.assertEqual(edit.selection,[11,11])

    def test_copy_failure_never_deletes(self):
        edit=ClassicEdit('abc',1,3)
        self.assertFalse(edit.copy(lambda _:False,cut=True))
        def fail(_):raise OSError('clipboard unavailable')
        with self.assertRaises(OSError):edit.copy(fail,cut=True)
        self.assertEqual((edit.text,edit.cursor,edit.anchor),('abc',1,3))

    def test_invalid_paste_and_limit_preserve_selection(self):
        entry=ClassicEdit('hello',1,4,limit=5)
        for value in ('world','a\nb','\t','\x00'):
            with self.assertRaises(ValueError):entry.paste(value)
            self.assertEqual((entry.text,entry.cursor,entry.anchor),('hello',1,4))
        self.assertFalse(entry.paste(None));self.assertFalse(entry.paste(''))
        self.assertTrue(entry.paste('elp'));self.assertEqual(entry.text,'helpo')
        entry.key('a','a');self.assertEqual(entry.text,'helpo')
        entry.key('BackSpace');entry.key('x','x');self.assertEqual(entry.text,'helxo')

    def test_nonbreaking_space_survives_localized_clipboard(self):
        edit=ClassicEdit(limit=3);self.assertTrue(edit.paste('\xa0'))
        self.assertEqual(edit.text,'\xa0')
        with self.assertRaises(ValueError):edit.paste('\u2028')
        self.assertFalse(edit.key(None,ctrl=True))

    def test_read_only_ignores_mutations_without_losing_selection(self):
        edit=ClassicEdit('hello',1,4,read_only=True);out=[]
        for action in ('Delete','BackSpace','x'):
            edit.key(action,'x' if action=='x' else '')
        edit.replace('other');self.assertFalse(edit.paste('other'))
        self.assertFalse(edit.copy(out.append,cut=True));self.assertFalse(out)
        self.assertEqual((edit.text,edit.cursor,edit.anchor),('hello',1,4))
        self.assertTrue(edit.copy(out.append));self.assertEqual(out,['ell'])
        edit.key('Right');self.assertEqual(edit.selection,[2,2])

if __name__=='__main__':unittest.main()
