"""Exercise the actual shared association without requiring an X11 session."""
import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class DebIconTests(unittest.TestCase):
    def setUp(self):
        tree = ast.parse((ROOT/'src/win95lx/shell/app.py').read_text())
        shell = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'Shell')
        method = next(node for node in shell.body if isinstance(node, ast.FunctionDef) and node.name == 'drive_file_icon')
        method.decorator_list = []
        scope = {'Path': Path}
        exec(compile(ast.Module(body=[method], type_ignores=[]), '<actual icon association>', 'exec'), scope)
        self.icon = scope['drive_file_icon']
    def test_packages_use_setup_art(self):
        for name in ('Vim-Tiny.deb','PACKAGE.DEB','a b;$(literal).DeB'):
            self.assertEqual(self.icon(name), 'setup-package')
    def test_other_associations_preserved(self):
        for name, expected in [('note.txt',152),('document.rtf','wordpad'),('settings.ini',151),('not-a.deb.txt',152),('file.bin',1)]:
            self.assertEqual(self.icon(name), expected)
    def test_desktop_and_explorer_use_shared_association(self):
        source=(ROOT/'src/win95lx/shell/app.py').read_text()
        self.assertIn('self.drive_file_icon(label)', source)
        self.assertIn('self.drive_file_icon(original.name)', source)
