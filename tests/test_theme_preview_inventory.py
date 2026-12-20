"""Resource inventory checks must reject drift without executing applet code."""
import hashlib
import importlib.util
from pathlib import Path
import struct
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('preview_inventory',ROOT/'dev/check_theme_preview_inventory.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


def block(values):
    return b''.join(struct.pack('<H',len(text.encode('utf-16le'))//2)+text.encode('utf-16le')for text in values+['']*(16-len(values)))


class ThemePreviewInventory(unittest.TestCase):
    def check(self,source="POINTERS=(('Alpha','arrow'),('Beta','help'))",*,resources=None,groups=None):
        records=resources if resources is not None else[(6,1,1033,block(['Alpha','Beta']),'PE')]
        with patch.object(module,'extract',return_value=iter(records)):
            return module.compare_inventory(b'original',hashlib.sha256(b'original').hexdigest(),source,groups or{'POINTERS':[0,1]})

    def test_equal_labels_and_counts_accept_without_claiming_order(self):
        result=self.check("POINTERS=(('Beta','help'),('Alpha','arrow'))")
        self.assertTrue(result['passed']);self.assertEqual(result['results'][0]['expected_count'],2)
        self.assertIn('no ordering',result['scope'])

    def test_missing_and_unexpected_labels_are_reported(self):
        result=self.check("POINTERS=(('Alpha','arrow'),('Typo','help'))")
        self.assertFalse(result['passed']);row=result['results'][0]
        self.assertEqual(row['missing'],['Beta']);self.assertEqual(row['unexpected'],['Typo'])

    def test_duplicate_implementation_label_does_not_hide_an_omission(self):
        result=self.check("POINTERS=(('Alpha','arrow'),('Alpha','help'))")
        self.assertFalse(result['passed']);self.assertEqual(result['results'][0]['unexpected'],['Alpha'])

    def test_changed_original_is_rejected_before_resource_parsing(self):
        with patch.object(module,'extract',side_effect=AssertionError('Must not parse changed source')):
            with self.assertRaisesRegex(ValueError,'identity changed'):
                module.compare_inventory(b'changed',hashlib.sha256(b'original').hexdigest(),'POINTERS=()',{'POINTERS':[0]})

    def test_other_language_cannot_satisfy_english_reference(self):
        with self.assertRaisesRegex(ValueError,'Missing original'):
            self.check(resources=[(6,1,1031,block(['Alpha','Beta']),'PE')])

    def test_duplicate_original_resource_is_rejected(self):
        record=(6,1,1033,block(['Alpha','Beta']),'PE')
        with self.assertRaisesRegex(ValueError,'Duplicate original'):self.check(resources=[record,record])

    def test_missing_implementation_inventory_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'Missing implementation'):self.check('OTHER=()')

    def test_computed_inventory_is_not_executed(self):
        with self.assertRaises(ValueError):self.check("POINTERS=__import__('os').getcwd()")

    def test_truncated_string_resources_fail_instead_of_accepting_subset(self):
        data=block(['Alpha','Beta'])
        for truncated in (b'',b'\x01',data[:-1],b'\xff\xff'):
            with self.subTest(size=len(truncated)),self.assertRaises(ValueError):module.string_block(truncated)

    def test_nonzero_trailing_data_is_rejected_but_padding_is_allowed(self):
        data=block(['Alpha','Beta']);self.assertEqual(module.string_block(data+b'\0\0')[:2],['Alpha','Beta'])
        with self.assertRaisesRegex(ValueError,'trailing'):module.string_block(data+b'\x01')

    def test_non_bmp_unicode_uses_utf16_lengths(self):
        self.assertEqual(module.string_block(block(['A\U0001f600']))[0],'A\U0001f600')


if __name__=='__main__':unittest.main()
