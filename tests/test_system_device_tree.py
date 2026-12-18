"""Device Manager category and stable identity checks, no display required."""
from pathlib import Path
import random
import sys
import unittest
from dataclasses import replace
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from win95lx.control_panel.system_info import Device, DeviceTree


class DeviceTreeTests(unittest.TestCase):
    def setUp(self):
        self.disk = Device('Twin', 'Disk drives', '/sys/class/block/a')
        self.twin = replace(self.disk, path='/sys/class/block/b')
        self.port = Device('Port', 'Ports', '/sys/class/tty/port')
        self.pci = Device('Bridge', 'System devices', '/sys/bus/pci/devices/a')
        self.model = DeviceTree()
        self.model.load_devices([self.disk, self.port, self.twin, self.pci])

    def selected(self):
        return self.model.rows()[self.model.selection]

    def select_twin(self):
        self.model.expand_category(self.disk.category, True)
        self.model.select_row(3)
        self.assertEqual(self.selected()[1], self.twin)

    def assert_visible(self):
        rows = self.model.rows()
        self.assertTrue(0 <= self.model.selection < len(rows))
        self.assertTrue(0 <= self.model.scroll <= max(0, len(rows) - 16))
        self.assertTrue(self.model.scroll <= self.model.selection < self.model.scroll + 16)

    def test_initial_grouping_and_problem_category(self):
        self.assertEqual(self.model.rows(), [('Computer', None), ('Disk drives', None),
            ('Ports', None), ('System devices', None), ('Bridge', self.pci)])
        self.model.load_devices([self.disk, replace(self.port, status='No driver bound')])
        self.assertEqual(self.model.expanded, {'Ports'})

    def test_empty_tree_bounded_for_all_navigation(self):
        self.model.load_devices([])
        for name in ('Right', 'Left', 'Home', 'End', 'Up', 'Down', 'Page_Down', 'Page_Up', 'KP_Add', 'KP_Subtract'):
            self.assertTrue(self.model.tree_key(name))
            self.assert_visible()
            self.assertEqual(self.selected(), ('Computer', None))
        self.assertFalse(self.model.tree_key('Tab'))

    def test_right_then_left_walks_parent_and_child(self):
        for key, expected in [('Right', 'Disk drives'), ('Right', 'Disk drives'),
                              ('Right', 'Twin'), ('Left', 'Disk drives'),
                              ('Left', 'Disk drives'), ('Left', 'Computer')]:
            self.model.tree_key(key)
            self.assertEqual(self.selected()[0], expected)
        self.assertNotIn('Disk drives', self.model.expanded)

    def test_selected_child_collapse_selects_parent(self):
        self.select_twin()
        self.model.expand_category('Disk drives', False)
        self.assertEqual(self.selected(), ('Disk drives', None))
        self.assert_visible()

    def test_unrelated_collapse_keeps_identity(self):
        self.model.tree_key('End')
        self.model.expand_category('Disk drives', True)
        self.assertEqual(self.selected()[1], self.pci)
        self.model.expand_category('Disk drives', False)
        self.assertEqual(self.selected()[1], self.pci)

    def test_keypad_and_main_keys_are_idempotent(self):
        self.model.tree_key('Down')
        for key, opened in (('KP_Add', True), ('plus', True), ('minus', False), ('KP_Subtract', False)):
            self.model.tree_key(key)
            self.assertEqual('Disk drives' in self.model.expanded, opened)
            self.assertEqual(self.selected(), ('Disk drives', None))

    def test_refresh_uses_sysfs_path_even_when_labels_match(self):
        self.select_twin()
        moved = replace(self.twin, name='Renamed')
        self.model.replace_devices([moved, self.disk, self.port, self.pci])
        self.assertEqual(self.selected(), ('Renamed', moved))

    def test_refresh_exposes_reclassified_path(self):
        self.select_twin()
        moved = replace(self.twin, category='Ports')
        self.model.replace_devices([self.port, moved, self.disk])
        self.assertIn('Ports', self.model.expanded)
        self.assertEqual(self.selected()[1], moved)

    def test_unplug_falls_back_to_parent_then_root(self):
        self.select_twin()
        self.model.replace_devices([self.disk, self.port])
        self.assertEqual(self.selected(), ('Disk drives', None))
        self.model.replace_devices([self.port])
        self.assertEqual(self.selected(), ('Computer', None))
        self.assertNotIn('Disk drives', self.model.expanded)

    def test_refresh_does_not_undo_explicit_collapse(self):
        self.model.expand_category('System devices', False)
        self.model.replace_devices([self.port, self.pci])
        self.assertNotIn('System devices', self.model.expanded)

    def test_category_discovery_does_not_create_phantom_rows(self):
        self.model.expand_category('Missing', True)
        self.assertNotIn('Missing', self.model.expanded)
        self.model.replace_devices([Device('New', 'USB controllers', '/new', status='No driver bound')])
        self.assertEqual(self.model.expanded, {'USB controllers'})

    def test_connection_mode_preserves_flat_view(self):
        self.model.by_connection = True
        self.assertEqual(len(self.model.rows()), 5)
        self.model.tree_key('End')
        self.model.tree_key('Left')
        self.assertEqual(self.model.selection, 0)
        self.model.expand_category('Ports', True)
        self.assertNotIn('Ports', self.model.expanded)

    def test_collapsing_long_inventory_clamps_scroll(self):
        self.model.load_devices([replace(self.pci, path=f'/pci/{i}') for i in range(1000)])
        self.model.tree_key('End')
        self.assertEqual((self.model.selection, self.model.scroll), (1001, 986))
        self.model.expand_category('System devices', False)
        self.assertEqual((self.model.selection, self.model.scroll), (1, 0))
        self.assert_visible()

    def test_repeated_input_and_churn_keeps_valid_selection(self):
        rng = random.Random(1218)
        devices = [Device(str(i % 4), f'Type {i % 9}', f'/test/{i}') for i in range(151)]
        self.model.load_devices(devices)
        for _ in range(1200):
            op = rng.randrange(10)
            if op < 2:
                self.model.replace_devices(rng.sample(devices, rng.randrange(152)))
            elif op < 4:
                self.model.expand_category(f'Type {rng.randrange(9)}', bool(rng.randrange(2)))
            else:
                self.model.tree_key(rng.choice(['Left', 'Right', 'KP_Add', 'KP_Subtract', 'Page_Up',
                                                'Page_Down', 'End', 'Home', 'Up', 'Down']))
            self.assert_visible()


if __name__ == '__main__':
    unittest.main()
