from pathlib import Path
from threading import Event
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import subprocess
import unittest
from unittest.mock import patch

from win95lx.control_panel.diagnostic_inventory import CATEGORIES, bounded_text, collect, write_report
from win95lx.shell.run_dialog import resolve_command


class DiagnosticInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory(); self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.proc = self.root / 'proc'; self.proc.mkdir()
        self.sys = self.root / 'sys'; self.sys.mkdir()
        (self.root / 'etc').mkdir()
        (self.root / 'etc/os-release').write_text('PRETTY_NAME="Test Linux"\n')
        (self.proc / 'meminfo').write_text('MemTotal: 4096 kB\nMemAvailable: 1024 kB\nSwapTotal: 0 kB\nSwapFree: 0 kB\n')
        (self.proc / 'cpuinfo').write_text('model name : Test processor\n')
        (self.proc / 'modules').write_text('sample 4096 2 - Live 0x0\n')
        for pid, name in ((123, 'sample task'), (7, 'init')):
            folder = self.proc / str(pid); folder.mkdir(); (folder / 'comm').write_text(name + '\n')

    def collect(self, **kwargs):
        return collect(proc=self.proc, sys=self.sys, root=self.root, which=lambda _: None, **kwargs)

    def test_actual_fixture_facts_and_categories(self):
        snapshot = self.collect(display=(('Dimensions', '800 x 600 pixels'),))
        self.assertEqual(set(snapshot.categories), set(CATEGORIES))
        system = dict(snapshot.categories['System'])
        self.assertEqual(system['Operating system'], 'Test Linux')
        self.assertEqual(system['Physical memory'], '4,096 KB')
        self.assertEqual(system['Processor'], 'Test processor')
        self.assertEqual(snapshot.categories['Running Applications'], (('7', 'init'), ('123', 'sample task')))
        self.assertEqual(snapshot.categories['Display'], (('Dimensions', '800 x 600 pixels'),))
        self.assertIn('sample', snapshot.report())

    def test_optional_printing_missing_has_explanation(self):
        self.assertIn('cups-client', self.collect().categories['Printing'][0][1])

    def test_printing_timeout_and_failure_are_reported(self):
        for outcome in (subprocess.TimeoutExpired('lpstat', 4), OSError('CUPS unavailable')):
            with self.subTest(outcome=outcome), patch('win95lx.control_panel.diagnostic_inventory.shutil.which', return_value='/usr/bin/lpstat'):
                def command(*_args, **kwargs):
                    self.assertEqual(kwargs['timeout'], 4)
                    raise outcome
                snapshot = collect(proc=self.proc, sys=self.sys, root=self.root,
                                   which=lambda _: '/usr/bin/lpstat', command=command)
                self.assertTrue(snapshot.warnings)
                self.assertIn('Unavailable', snapshot.categories['Printing'][0][1])

    def test_printing_nonzero_preserves_diagnostic(self):
        calls = []
        def command(argv, **_kwargs):
            calls.append(argv); return SimpleNamespace(stdout='', stderr='scheduler not running', returncode=1)
        snapshot = collect(proc=self.proc, sys=self.sys, root=self.root,
                           which=lambda _: '/usr/bin/lpstat', command=command)
        self.assertEqual(calls, [['/usr/bin/lpstat', '-p', '-d']])
        self.assertIn('scheduler not running', snapshot.report())

    def test_process_exit_is_normal(self):
        (self.proc / '123/comm').unlink()
        self.assertEqual(self.collect().categories['Running Applications'], (('7', 'init'),))

    def test_missing_modules_is_explicit(self):
        (self.proc / 'modules').unlink()
        snapshot = self.collect()
        self.assertIn('No readable module inventory', snapshot.categories['Kernel Modules'][0][1])
        self.assertTrue(snapshot.warnings)

    def test_collection_cancels(self):
        cancelled = Event(); cancelled.set()
        with self.assertRaises(InterruptedError): self.collect(cancelled=cancelled)

    def test_bounded_reader_rejects_oversize(self):
        path = self.root / 'large'; path.write_bytes(b'x' * 17)
        with self.assertRaises(ValueError): bounded_text(path, 16)

    def test_save_report_actual_bytes_and_replace(self):
        path = self.root / 'Report with spaces.txt'; path.write_text('previous')
        snapshot = self.collect(); write_report(path, snapshot)
        self.assertEqual(path.read_text(), snapshot.report())
        self.assertFalse(list(self.root.glob('.Report with spaces.txt-*')))

    def test_failed_save_preserves_previous_report(self):
        path = self.root / 'report.txt'; path.write_text('previous')
        with patch('win95lx.control_panel.diagnostic_inventory.os.replace', side_effect=OSError('read-only')):
            with self.assertRaises(OSError): write_report(path, self.collect())
        self.assertEqual(path.read_text(), 'previous')
        self.assertFalse(list(self.root.glob('.report.txt-*')))

    def test_category_report_is_scoped(self):
        report = self.collect().report('Kernel Modules')
        self.assertIn('sample', report); self.assertNotIn('sample task', report)

    def test_aliases_and_case(self):
        for name in ('winver', 'msinfo32'):
            for command in (name, name + '.exe', name.upper(), name.upper() + '.EXE'):
                with self.subTest(command=command):
                    self.assertEqual(resolve_command(' ' + command + ' '), ('accessory', name))

    def test_no_argument_or_shell_execution(self):
        for command in ('winver; calc', 'winver.exe extra', 'msinfo32 /computer other', 'msinfo32.exe.txt'):
            self.assertIsNone(resolve_command(command))

    def test_existing_aliases_unchanged(self):
        for name, target in (('write', 'wordpad'), ('wordpad', 'wordpad'), ('notepad', 'notepad'), ('calc', 'calc')):
            self.assertEqual(resolve_command(name + '.exe'), ('accessory', target))


if __name__ == '__main__': unittest.main()
