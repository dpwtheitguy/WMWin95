"""Build-only package contract: reproducibility and separation from core/assets."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('calculator_package_build', ROOT / 'dev/build_calculator_deb.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class CalculatorPackageTests(unittest.TestCase):
    def test_reproducible_package_owns_only_optional_payload_and_capability(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first = builder.build(ROOT / 'src', root / 'first')
            second = builder.build(ROOT / 'src', root / 'second')
            self.assertEqual(Path(first['path']).read_bytes(), Path(second['path']).read_bytes())
            stage = root / 'first/stage'
            files = {str(path.relative_to(stage)) for path in stage.rglob('*') if path.is_file()}
            self.assertEqual(files, {
                'DEBIAN/control',
                'usr/lib/python3/dist-packages/win95lx_optional/calculator.py',
                'usr/share/win95lx/components/calculator.json',
            })
            self.assertEqual(first['capability'], json.loads((stage / 'usr/share/win95lx/components/calculator.json').read_text()))
            self.assertEqual(first['architecture'], 'all')
            self.assertFalse(first['host_install_performed'])
            self.assertFalse(first['original_assets_included'])
            self.assertEqual(first['maintainer_scripts'], [])
            package = subprocess.check_output(['dpkg-deb', '-f', first['path'], 'Package'], text=True).strip()
            self.assertEqual(package, 'win95lx-calculator')

    def test_invalid_version_cannot_create_a_package(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'output'
            for version in ('../escape', '1\nDepends: bad', '', 'version'):
                with self.subTest(version=version), self.assertRaises(ValueError):
                    builder.build(ROOT / 'src', output, version)
                self.assertFalse(output.exists())

    def test_missing_reviewed_factory_is_rejected_before_output_creation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'source/win95lx/apps'
            source.mkdir(parents=True)
            (source / 'calculator.py').write_text('def other_factory(): pass\n')
            with self.assertRaisesRegex(ValueError, 'factory missing'):
                builder.build(root / 'source', root / 'output')
            self.assertFalse((root / 'output').exists())
