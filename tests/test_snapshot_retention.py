"""Deletion-plan safeguards; real QEMU smoke/content checks are separate."""
import copy
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from prune_vm_snapshots import retained_ids,apply


class RetentionSafety(unittest.TestCase):
    def setUp(self):
        self.before={'snapshots':[{'id':str(i),'name':'checkpoint-'+str(i)}for i in range(5)]}

    def test_only_explicit_nonretained_ids_are_selected_without_mutating_inventory(self):
        original=copy.deepcopy(self.before)
        self.assertEqual([s['id']for s in retained_ids(self.before,['1','3','4'])],['0','2'])
        self.assertEqual(self.before,original)

    def test_empty_keep_list_cannot_delete_all_history(self):
        with self.assertRaises(ValueError):retained_ids(self.before,[])

    def test_unknown_duplicate_and_over_budget_retention_are_rejected(self):
        for keep in (['missing'],['1','1'],['0','1','2','3']):
            with self.subTest(keep=keep),self.assertRaises(ValueError):retained_ids(self.before,keep)

    def test_ambiguous_snapshot_ids_are_rejected(self):
        self.before['snapshots'].append({'id':'1','name':'other-name'})
        with self.assertRaises(ValueError):retained_ids(self.before,['1'])


class OfflineImageGuards(unittest.TestCase):
    def test_redirected_image_is_rejected_before_qemu_is_called(self):
        with TemporaryDirectory() as folder:
            root=Path(folder).resolve();target=root/'actual.qcow2';target.write_bytes(b'fixture');link=root/'link.qcow2';link.symlink_to(target)
            with patch('prune_vm_snapshots.info') as inspect, self.assertRaises(ValueError):
                apply({'path':str(link)},root/'evidence')
            inspect.assert_not_called()

    def test_changed_inventory_and_backing_chain_never_reach_mutation(self):
        with TemporaryDirectory() as folder:
            root=Path(folder).resolve();image=root/'image.qcow2';image.write_bytes(b'fixture')
            base={'format':'qcow2','snapshots':[{'id':'1'}]}
            for actual,planned in ((dict(base,changed=True),base),
                                   (dict(base,**{'backing-filename':'base.qcow2'}),dict(base,**{'backing-filename':'base.qcow2'}))):
                with self.subTest(actual=actual),patch('prune_vm_snapshots.info',return_value=actual),patch('prune_vm_snapshots.command')as mutate,self.assertRaises(ValueError):
                    apply({'path':str(image),'before':planned,'keep_ids':['1']},root/'evidence')
                mutate.assert_not_called()
