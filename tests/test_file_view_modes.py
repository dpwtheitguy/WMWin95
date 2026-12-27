"""Shared filesystem view geometry and data effects without a running desktop."""
import tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
from win95lx.shell.file_view import metadata,switch,navigate_reset,select_key,wheel,store_drag,storage_key,folder_target_rect
from win95lx.explorer.drive_browser import DriveBrowser
from win95lx.explorer.namespace_layout import arrange,position_seed
from win95lx.shell.model import Window
class FileViewModes(unittest.TestCase):
    def test_small_seed_cannot_use_large_defaults(self):
        defaults=((75,0),(0,75))
        self.assertEqual(position_seed(2,400,200,'large',defaults=defaults),defaults)
        small=position_seed(2,400,200,'small',defaults=defaults,label_width=80)
        self.assertEqual(small,((0,0),(108,0)));self.assertNotEqual(small,defaults)
    def test_explicit_same_mode_positions_are_retained(self):
        positions=((31,21),(177,45))
        self.assertEqual(position_seed(2,400,200,'small',positions=positions,defaults=((75,0),(0,75))),positions)
    def test_view_is_radio_and_reselect_does_not_reset_scroll_or_positions(self):
        win=Window('drive','Test');win.namespace_view='details';win.namespace_scroll=(23,51);win.namespace_positions=((3,4),)
        self.assertFalse(switch(win,'details'));self.assertEqual(win.namespace_scroll,(23,51));self.assertEqual(win.namespace_positions,((3,4),))
        self.assertTrue(switch(win,'small'));self.assertEqual(win.namespace_scroll,(0,0));self.assertEqual(win.namespace_positions,())
        with self.assertRaises(ValueError):switch(win,'invalid')
    def test_navigation_invalidates_previous_folder_geometry(self):
        win=Window('drive','Test');win.namespace_key=('old','small');win.namespace_positions=((3,4),);win.namespace_scroll=(9,8)
        navigate_reset(win);self.assertIsNone(win.namespace_key);self.assertEqual(win.namespace_scroll,(0,0));self.assertEqual(win.namespace_positions,())
    def test_details_metadata_refreshes_same_filename_size_and_handles_missing_item(self):
        with tempfile.TemporaryDirectory()as folder:
            root=Path(folder);(root/'folder').mkdir();(root/'a.txt').write_bytes(b'a');browser=DriveBrowser(root);browser.navigate('.')
            first=metadata(browser);self.assertEqual(first['folder'][0],'');self.assertTrue(browser._details_stat['folder']['directory']);self.assertEqual(first['a.txt'][0],'1KB');self.assertEqual(first['a.txt'][1],'Text Document');self.assertIs(metadata(browser),first)
            (root/'a.txt').write_bytes(bytes(2049));browser.refresh();second=metadata(browser);self.assertEqual(second['a.txt'][0],'3KB');self.assertIsNot(first,second)
            (root/'a.txt').unlink();browser.generation+=1;self.assertEqual(metadata(browser)['a.txt'][0],'')
    def test_metadata_subset_stats_only_requested_files_and_reuses_raw_values(self):
        import stat
        with tempfile.TemporaryDirectory()as folder:
            root=Path(folder)
            for name in ('a.txt','b.txt','c.txt'):(root/name).write_text(name)
            browser=DriveBrowser(root);browser.navigate('.')
            real_stat=Path.stat;calls=[]
            def counting(path,*args,**kwargs):
                if path.parent==root:calls.append(path.name)
                return real_stat(path,*args,**kwargs)
            with patch.object(Path,'stat',counting):
                self.assertEqual(metadata(browser,()),{});self.assertEqual(calls,[])
                first=metadata(browser,('b.txt','b.txt','missing.txt'))
                self.assertEqual(set(first),{'b.txt'});self.assertEqual(calls,['b.txt'])
                raw=browser._details_stat['b.txt'];self.assertEqual(raw['size_bytes'],5);self.assertIsInstance(raw['mtime'],float)
                self.assertTrue(stat.S_ISREG(raw['mode']));self.assertFalse(raw['directory'])
                metadata(browser,('b.txt',));self.assertEqual(calls,['b.txt'])
                self.assertIs(metadata(browser,('c.txt',)),first);self.assertEqual(calls,['b.txt','c.txt'])
                self.assertEqual(set(metadata(browser)),{'a.txt','b.txt','c.txt'})
                self.assertEqual(calls,['b.txt','c.txt','a.txt'])
    def test_failed_selected_stat_is_cached_none_and_refresh_retries(self):
        with tempfile.TemporaryDirectory()as folder:
            root=Path(folder);path=root/'a.txt';path.write_text('before')
            browser=DriveBrowser(root);browser.navigate('.');path.unlink()
            self.assertEqual(metadata(browser,['a.txt'])['a.txt'][0],'');self.assertIsNone(browser._details_stat['a.txt'])
            path.write_text('after');self.assertEqual(metadata(browser,['a.txt'])['a.txt'][0],'')
            browser.refresh();self.assertEqual(metadata(browser,['a.txt'])['a.txt'][0],'1KB');self.assertEqual(browser._details_stat['a.txt']['size_bytes'],5)
    def test_empty_subset_after_navigation_discards_old_folder_raw_cache_without_io(self):
        with tempfile.TemporaryDirectory()as folder:
            root=Path(folder);(root/'a.txt').write_text('a');(root/'child').mkdir();(root/'child/b.txt').write_text('b')
            browser=DriveBrowser(root);browser.navigate('.');metadata(browser,['a.txt']);self.assertIn('a.txt',browser._details_stat)
            browser.navigate('child')
            with patch.object(browser.view,'resolve',side_effect=AssertionError('Empty selection must not resolve directory')):
                self.assertEqual(metadata(browser,()),{});self.assertEqual(browser._details_stat,{})
            self.assertEqual(set(metadata(browser)),{'b.txt'});self.assertNotIn('a.txt',browser._details_stat)
    def test_modes_reach_last_file_with_keyboard_and_keep_selection(self):
        for mode in ('large','small','list','details'):
            with self.subTest(mode=mode):
                win=Window('drive','Test');win.namespace_view=mode;win.namespace_layout=arrange(45,240,120,mode)
                browser=SimpleNamespace(entries=[(f'{i}.txt',False)for i in range(45)],selection=set(),anchor=None)
                self.assertTrue(select_key(win,browser,'End'));self.assertEqual(browser.selection,{'44.txt'});self.assertEqual(browser.anchor,'44.txt')
                x,y=win.namespace_layout.positions[44];sx,sy=win.namespace_scroll;self.assertLess(x-sx,win.namespace_layout.viewport[0]);self.assertLess(y-sy,win.namespace_layout.viewport[1])
    def test_wheel_uses_horizontal_list_or_vertical_overflow(self):
        for mode,axis in [('large',1),('small',1),('list',0),('details',1)]:
            win=Window('drive','Test');win.namespace_view=mode;win.namespace_layout=arrange(45,240,120,mode);self.assertEqual(wheel(win,1),axis);self.assertEqual(win.namespace_scroll[axis],51)
    def test_manual_drag_persists_per_folder_and_mode_without_file_transfer(self):
        with tempfile.TemporaryDirectory()as folder:
            browser=DriveBrowser(Path(folder));browser.navigate('.')
            win=Window('drive','Test',x=100,y=70);win.namespace_auto=False;win.namespace_view='small';win.namespace_layout=arrange(2,400,200,'small');win.namespace_viewport=(106,124,400,200)
            shell=SimpleNamespace(browser_for=lambda _:browser,shortcut_icons=Mock(),file_drag_initial_scroll=(0,0))
            self.assertTrue(store_drag(shell,win,'a.txt',(2,2),(110,130),(140,150)))
            shell.shortcut_icons.move.assert_called_once_with(storage_key(browser)+':small','a.txt',(32,22))
            shell.shortcut_icons.move.reset_mock();win.namespace_auto=True;self.assertFalse(store_drag(shell,win,'a.txt',(2,2),(110,130),(140,150)));shell.shortcut_icons.move.assert_not_called()
    def test_inline_folder_drop_uses_hit_rectangle(self):
        win=Window('drive','Test');win.namespace_view='small';hit=(100,100,140,17)
        self.assertEqual(folder_target_rect(win,('item',win,None,'folder',(0,0)),hit,None),hit)
if __name__=='__main__':unittest.main()
