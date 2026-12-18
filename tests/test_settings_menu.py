"""Native ordering of the Settings entries whose launchers are implemented."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from win95lx.shell.start_menu import SUBMENUS


class SettingsTests(unittest.TestCase):
    def test_implemented_settings_are_in_native_order(self):
        # Native IE4 ordering is recorded in TASKBAR_MENU_PROGRESS_2026-12-10.
        self.assertEqual([row[0] for row in SUBMENUS[3]],
                         ['Control Panel', 'Printers', 'Taskbar & Start Menu...'])

    def test_implemented_entries_have_their_working_routes(self):
        self.assertEqual({label: action for label, _, action in SUBMENUS[3]}, {
            'Control Panel': ('open', 'control'),
            'Printers': ('open', 'printers'),
            'Taskbar & Start Menu...': ('taskbar-properties',),
        })
        self.assertNotIn('Display Properties', [row[0] for row in SUBMENUS[3]])
