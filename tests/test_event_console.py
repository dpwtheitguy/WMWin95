"""Read-only candidate regressions, including data the viewer cannot itself produce."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
try:
    import gi
    gi.require_version('Gtk','3.0')
    gi.require_version('Gdk','3.0')
    gi.require_foreign('cairo')
except (ImportError, ValueError) as error:
    raise unittest.SkipTest('Event console tests require the GTK/Pycairo UI test runtime.') from error
from win95lx.apps.event_viewer import EventIndex, format_time, matching, export_snapshot, kind, general, SOURCE_NAMES
from win95lx.logging.events import event
from win95lx.logging.sources import SOURCES,PlatformLogs
from win95lx.logging.service import LogReader

NOW=1800000000000
HOUR=3600000
class FilterTests(unittest.TestCase):
    def setUp(self):
        rows=[]
        for n in range(6):
            row=event(('Straße [ok].*','Printer jam','Error during login','Audit created','shutting down','timeout')[n],
                      source=('Service','Spooler','Service','Audit','Kernel','System')[n],
                      channel=('Application','System','Security')[n%3],severity=n+1,
                      code=str(100+n),correlation='match-me' if n==1 else None)
            row['time']=(NOW,NOW-HOUR,NOW-HOUR*24,NOW-7*24*HOUR,NOW-30*24*HOUR,0)[n]
            rows.append(row)
        self.index=EventIndex.build(rows)

    def run_query(self,q='',channel=None,field=0,level=0,period=0,now=NOW):
        return list(matching(self.index,q,channel,field,level,period,now))

    def test_casefold_whitespace_literal(self):
        self.assertEqual(self.run_query('  STRASSE [ok].*  ',field=1),[0])
        self.assertEqual(self.run_query('.*'),[0])
    def test_all_fields_include_correlation(self):
        self.assertEqual(self.run_query('MATCH-me'),[1])
        self.assertEqual(self.run_query('match-me',field=1),[])
    def test_field_isolation(self):
        for f in (1,3,4):
            self.assertFalse(self.run_query('service',field=f))
        self.assertEqual(self.run_query('Service',field=2),[0,2])
    def test_code_and_log_names(self):
        self.assertEqual(self.run_query('102',field=3),[2])
        self.assertEqual(self.run_query('security',field=4),[2,5])
    def test_severity_classes(self):
        self.assertEqual([self.run_query(level=n) for n in range(5)],
                         [list(range(6)),[1,2,3,4,5],[3,4,5],[1,2],[0]])
        self.assertEqual([kind(r) for r in self.index.events],['Information','Warning','Warning','Error','Error','Error'])
    def test_compound(self):
        self.assertEqual(self.run_query('service','Security',2,3,2),[2])
        self.assertEqual(self.run_query('service','Security',2,3,1),[])
    def test_inclusive_boundaries_and_unknown(self):
        self.assertEqual([self.run_query(period=n) for n in range(6)],
                         [list(range(6)),[0,1],[0,1,2],[0,1,2,3],[0,1,2,3,4],[5]])
    def test_future_and_just_expired(self):
        self.assertEqual(self.run_query(period=1,now=NOW-1),[1])
        self.assertEqual(self.run_query(period=1,now=NOW+1),[0])
    def test_unknown_timestamp_does_not_break_detail(self):
        for stamp in (0,10**150):
            row=dict(self.index.events[0],time=stamp)
            self.assertEqual(format_time(stamp),('Unknown',''))
            self.assertIn('Unknown',general(row))
    def test_immutable_snapshot_order(self):
        for _ in range(3):
            self.run_query('Service',field=2,level=3)
        self.assertEqual(self.run_query(),list(range(6)))
    def test_log_inventory(self):
        self.assertEqual(set(SOURCE_NAMES),{s.id for s in SOURCES})
        self.assertEqual(len(set(SOURCE_NAMES.values())),len(SOURCES))
    def test_fixed_file_source_adapters(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            for source in SOURCES:
                if source.path:
                    log=root/source.path.lstrip('/')
                    log.parent.mkdir(parents=True,exist_ok=True)
                    log.write_text('2026-12-17T09:32:22Z hello '+source.id+'\n')
            reader=LogReader(PlatformLogs(root))
            for source in SOURCES:
                if not source.path:continue
                result=reader.operation(dict(op='read',source=source.id,limit=100))
                self.assertFalse(result['error'])
                self.assertEqual(len(result['events']),1)
                self.assertIn(source.id,result['events'][0]['message'])

class ExportTests(unittest.TestCase):
    def setUp(self):
        self.dir=tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path=Path(self.dir.name)/'events.jsonl'
        self.rows=[event('雪\n\tfalse,*',source='Source'),event('second',source='Second')]
    def test_roundtrip(self):
        export_snapshot(self.path,self.rows)
        self.assertEqual([json.loads(row) for row in self.path.read_text().splitlines()],self.rows)
        self.assertEqual(self.path.stat().st_mode&0o777,0o600)
    def test_symlink_rejected_even_if_broken(self):
        target=self.path.with_name('other')
        self.path.symlink_to(target)
        for exists in (False,True):
            if exists:target.write_text('preserved')
            with self.assertRaises(ValueError):export_snapshot(self.path,self.rows)
            self.assertEqual(target.exists(),exists)
        self.assertEqual(target.read_text(),'preserved')
    def test_missing_folder_readonly_failure(self):
        with self.assertRaises(OSError):export_snapshot(self.path/'missing.jsonl',self.rows)
        self.assertFalse(self.path.exists())
    def test_directory_rejected(self):
        with self.assertRaises(ValueError):export_snapshot(self.path.parent,self.rows)
    def test_failed_write_before_replace_preserves_original(self):
        self.path.write_text('old')
        with patch('os.fsync',side_effect=OSError('write error')):
            with self.assertRaises(OSError):export_snapshot(self.path,self.rows)
        self.assertEqual(self.path.read_text(),'old')
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])
    def test_existing_regular_after_chooser_confirmation(self):
        self.path.write_text('old')
        export_snapshot(self.path,self.rows)
        self.assertEqual(json.loads(self.path.read_text().splitlines()[0]),self.rows[0])
