"""Pure contracts for the physical drag check's path and byte assertions."""
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from dev.check_file_drag import expected_move, imports, inventory


class FileDragCheckTests(unittest.TestCase):
    def test_equal_basenames_are_different_sources(self):
        files = {'A/X': 'parent', 'A/Sub/X': 'held', 'A/Sub/Y': 'sibling'}
        moved = expected_move(files, ['A/Sub/X'], Path('B'), False)
        self.assertEqual(moved, {'A/X': 'parent', 'B/X': 'held', 'A/Sub/Y': 'sibling'})
        self.assertEqual(files['A/Sub/X'], 'held')

    def test_copy_leaves_each_source_intact(self):
        files = {'A/X': 'first', 'A/Y': 'second'}
        copied = expected_move(files, list(files), Path('B'), True)
        self.assertEqual(copied, {**files, 'B/X': 'first', 'B/Y': 'second'})

    def test_fixture_does_not_silently_overwrite(self):
        with self.assertRaises(ValueError):
            expected_move({'A/X': 'held', 'B/X': 'existing'}, ['A/X'], Path('B'), False)

    def test_rejects_outside_imports_and_changed_source(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder).resolve() / 'src'
            pkg = source / 'win95lx'
            pkg.mkdir(parents=True)
            code = pkg / 'module.py'
            code.write_text('original')
            pin = inventory(source)
            modules = {'win95lx': SimpleNamespace(__path__=[pkg]),
                       'win95lx.module': SimpleNamespace(__file__=code)}
            self.assertEqual(imports(source, pin, modules)['win95lx.module'], 'win95lx/module.py')
            modules['win95lx'].__path__.append(source.parent)
            with self.assertRaises(ValueError):
                imports(source, pin, modules)
            modules['win95lx'].__path__.pop()
            code.write_text('modified')
            with self.assertRaises(ValueError):
                imports(source, pin, modules)
            modules['win95lx.module'].__file__ = source.parent / 'module.py'
            with self.assertRaises(ValueError):
                imports(source, pin, modules)
