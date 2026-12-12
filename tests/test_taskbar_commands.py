import unittest
from win95lx.shell.taskbar_commands import arrange,context_rows,participates
class Commands(unittest.TestCase):
 def test_empty(self):self.assertEqual(arrange(0,(0,0,800,572),'cascade'),[])
 def test_horizontal(self):self.assertEqual(arrange(2,(0,0,801,573),'horizontal'),[(0,0,801,286),(0,286,801,286)])
 def test_vertical(self):self.assertEqual(arrange(2,(0,0,801,573),'vertical'),[(0,0,400,573),(400,0,400,573)])
 def test_bounds(self):
  for mode in ('cascade','horizontal','vertical'):
   for count in (1,2,3,7,9):
    boxes=arrange(count,(0,0,800,572),mode);self.assertEqual(len(boxes),count)
    for x,y,w,h in boxes:self.assertTrue(x>=0 and y>=0 and w>0 and h>0 and x+w<=800 and y+h<=572)
 def test_no_windows_disabled(self):self.assertTrue(all(row is None or row[1] is None for row in context_rows(False)[:-1]))
 def test_undo(self):self.assertIn(('&Undo Tile',('taskbar-undo',)),context_rows(True,'Tile'))
 def test_property_sheet_excluded(self):
  class Sheet:
   def get_skip_taskbar_hint(self):return True
  self.assertFalse(participates(Sheet()));self.assertTrue(participates(object()))

class NativeMeasured(unittest.TestCase):
 def test_original_api_rectangles(self):
  import json
  from pathlib import Path
  path=Path(__file__).resolve().parents[1]/'config/taskbar-arrangement-reference.json'
  data=json.loads(path.read_text());modes=('cascade','horizontal','vertical')
  for profile,measurement in data['profiles'].items():
   for case in measurement['cases']:
    with self.subTest(profile=profile,count=case['count'],mode=case['mode']):self.assertEqual(arrange(case['count'],measurement['work_area'],modes[case['mode']]),[tuple(b)for b in case['bounds']])

class UndoContext(unittest.TestCase):
 def test_no_undo_minimize_after_manual_restore(self):
  from win95lx.shell.taskbar_commands import needs_undo
  self.assertFalse(needs_undo('Minimize All',(0,0,300,200),False,(40,40,300,200),False))
 def test_only_newly_minimized_windows_qualify(self):
  from win95lx.shell.taskbar_commands import needs_undo
  self.assertTrue(needs_undo('Minimize All',(0,0,300,200),False,(0,0,300,200),True))
  self.assertFalse(needs_undo('Minimize All',(0,0,300,200),True,(0,0,300,200),True))
