"""Win95 regional settings commit on leaving a changed page."""
from dataclasses import replace
from datetime import datetime
from pathlib import Path
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.regional_preferences import (
    RegionalController, RegionalPreferences, config_path, current, regional_preset,
)


class PageCommitTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home=patch.dict(os.environ,HOME=tmp.name)
        home.start()
        self.addCleanup(home.stop)
        self.path=config_path()
        self.sheet=RegionalController(self.path)

    def test_noop_does_not_create_or_rewrite_preferences(self):
        self.assertFalse(self.sheet.save_changes())
        self.assertFalse(self.path.exists())
        self.sheet.pending=replace(self.sheet.pending,digits=9)
        self.assertTrue(self.sheet.save_changes())
        with patch('win95lx.control_panel.preferences.save_preferences') as write:
            self.assertFalse(self.sheet.save_changes())
            write.assert_not_called()

    def test_partial_changes_survive_later_page_cancel_and_reopen(self):
        for changes in ({'digits':9,'group_size':9},{'currency_digits':3},
                        {'time_style':'hh:mm:ss tt'},{'short_date':'M/d/yyyy'}):
            p=replace(self.sheet.applied,**changes)
            self.sheet.pending=p
            self.assertTrue(self.sheet.save_changes())
            self.assertEqual(current(),p)
            self.sheet.pending=RegionalPreferences()
            self.sheet.cancel()
            self.assertEqual(self.sheet.pending,p)
            self.assertEqual(RegionalController(self.path).applied,p)
        when=datetime(2026,5,6,9,4,5)
        self.assertEqual(current().date(when),'5/6/2026')
        self.assertEqual(current().time(when),'09:04:05 AM')
        self.assertEqual(current().number('123456789.1'),'123456789.100000000')
        self.assertEqual(current().number('1.5',True),'$1.500')

    def test_region_selection_and_user_customization(self):
        british=regional_preset('English (United Kingdom)')
        self.assertEqual((british.short_date,british.time_style),('dd/MM/yy','HH:mm:ss'))
        self.assertEqual(regional_preset('English (Australia)').short_date,'dd/MM/yyyy')
        self.sheet.pending=british
        self.sheet.save_changes()
        self.sheet.pending=RegionalPreferences()
        self.sheet.cancel()
        self.assertEqual(current().date(datetime(2026,5,6)),'06/05/26')
        self.assertEqual(current().time(datetime(2026,5,6,13,2,1)),'13:02:01')
        self.assertEqual(current().number('100',True),'£100.00')

    def test_existing_explicit_uk_format_is_preserved(self):
        self.path.parent.mkdir(parents=True)
        old={'region':'English (United Kingdom)','short_date':'dd/MM/yyyy'}
        self.path.write_text(json.dumps(old))
        controller=RegionalController(self.path)
        self.assertEqual(controller.applied.short_date,'dd/MM/yyyy')
        self.assertFalse(controller.save_changes())
        self.assertEqual(json.loads(self.path.read_text()),old)

    def test_failed_validation_never_attempts_a_write(self):
        old=self.sheet.applied
        self.sheet.pending=replace(old,decimal=',')
        with patch('win95lx.control_panel.preferences.save_preferences')as write:
            with self.assertRaises(ValueError):self.sheet.save_changes()
            write.assert_not_called()
        self.assertEqual(self.sheet.applied,old)
        self.assertEqual(self.sheet.backend.preferences(),old)

    def test_atomic_failure_retains_committed_page_and_retry(self):
        first=replace(self.sheet.pending,currency_digits=3)
        self.sheet.pending=first
        self.sheet.save_changes()
        prior=self.path.read_bytes()
        next_page=replace(first,short_date='M/d/yyyy')
        self.sheet.pending=next_page
        with patch.object(Path,'replace',side_effect=PermissionError('Denied')):
            with self.assertRaises(PermissionError):self.sheet.save_changes()
        self.assertEqual(self.path.read_bytes(),prior)
        self.assertEqual(list(self.path.parent.glob('*.tmp')),[])
        self.assertEqual(self.sheet.applied,first)
        self.assertEqual(self.sheet.pending,next_page)
        self.assertEqual(self.sheet.backend.preferences(),first)
        self.assertEqual(current(),first)
        self.assertTrue(self.sheet.save_changes())
        self.assertEqual(current(),next_page)

    def test_same_size_and_timestamp_cache_refresh(self):
        self.sheet.pending=replace(self.sheet.applied,digits=3)
        self.sheet.save_changes()
        old=self.path.stat()
        self.assertEqual(current().digits,3)
        self.sheet.pending=replace(self.sheet.applied,digits=5)
        self.sheet.save_changes()
        os.utime(self.path,ns=(old.st_atime_ns,old.st_mtime_ns))
        self.assertEqual(self.path.stat().st_size,old.st_size)
        self.assertEqual(current().digits,5)


if __name__=='__main__':unittest.main()
