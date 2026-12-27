import sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.shell.namespace_state import set_auto,refresh
from win95lx.shell.desktop_icons import ShortcutIcons
from win95lx.shell.model import Window
from win95lx.shell.namespace_details import prepare
from win95lx.explorer.namespace_layout import arrange,reveal
from win95lx.display_modes import DISPLAY_MODES
class ViewCommands(unittest.TestCase):
 def test_turning_auto_off_retains_newly_arranged_positions(self):
  with tempfile.TemporaryDirectory()as d:
   store=ShortcutIcons(Path(d)/'positions.json');win=Window('control','CPL');win.namespace_positions=((5,1),(80,1));items=(('a','A','a'),('b','B','b'))
   store.move('namespace:control:large','A',(180,130));set_auto(win,items,store,False)
   self.assertEqual(store.position('namespace:control:large','A',(0,0)),(5,1));self.assertFalse(win.namespace_auto)
 def test_failed_arrangement_save_preserves_runtime_state(self):
  with tempfile.TemporaryDirectory()as d:
   store=ShortcutIcons(Path(d)/'positions.json');win=Window('control','CPL')
   with patch('win95lx.shell.namespace_state.write_positions',side_effect=OSError('read only')):
    with self.assertRaises(OSError):set_auto(win,(),store,False)
   self.assertTrue(win.namespace_auto);self.assertEqual(store.positions,{})
 def test_refresh_filters_disabled_themes_and_preserves_valid_selection(self):
  win=Window('control','CPL');win.focus_item='System';shell=SimpleNamespace(enhancements=SimpleNamespace(plus=False),item_selection=(win,'System'))
  shell.control_panel_entries=lambda:shell._cpl_entries
  with patch('win95lx.control_panel.catalog.entries',return_value=(('a','Desktop Themes','themes'),('b','System','system'))):refresh(shell,win)
  self.assertEqual(shell.item_selection,(win,'System'));self.assertEqual(shell._cpl_entries,(('b','System','system'),));self.assertIsNone(win.namespace_layout)
 def test_computer_details_uses_drive_columns_and_real_capacity(self):
  win=Window('computer','My Computer');shell=SimpleNamespace(_drive=SimpleNamespace(view=SimpleNamespace(root='/')))
  with patch('win95lx.shell.namespace_details.os.statvfs',return_value=SimpleNamespace(f_blocks=2000,f_frsize=1024,f_bavail=1000)):prepare(shell,win)
  self.assertEqual([c[0]for c in win.namespace_columns],['Name','Type','Total Size','Free Space']);self.assertEqual(win.namespace_details['(C:)'][0],'Local Disk');self.assertTrue(win.namespace_details['(C:)'][1])
 def test_all_advertised_resolutions_all_views_reach_last_item(self):
  for size in DISPLAY_MODES:
   for mode in ('large','small','list','details'):
    for count in (0,1,18,200):
     with self.subTest(size=size,mode=mode,count=count):
      layout=arrange(count,max(80,size[0]-340),max(60,size[1]-160),mode)
      self.assertEqual(len(layout.positions),count)
      if count:
       sx,sy=reveal(layout,count-1);x,y=layout.positions[-1];self.assertLess(x-sx,layout.viewport[0]);self.assertLess(y-sy,layout.viewport[1]);self.assertGreaterEqual(y-sy,layout.header)
 def test_details_header_starts_at_client_origin_and_rows_below_it(self):
  d=arrange(5,500,300,'details');self.assertEqual(d.header,17);self.assertEqual(d.positions[0],(2,17));self.assertEqual(d.extent[0],504)

 def test_details_scroll_is_whole_rows_at_page_end(self):
  a=arrange(72,688,432,'details');sx,sy=reveal(a,71);b=arrange(72,688,432,'details',(sx,sy));self.assertEqual(b.scroll[1]%b.cell[1],0);self.assertEqual(b.scroll[1],sy)
