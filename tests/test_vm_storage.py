"""Host reserved blocks must not masquerade as space available to QEMU."""
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('vm_storage',ROOT/'dev/check_vm_storage.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class VMStorage(unittest.TestCase):
    def inspect(self,path,available,required,*,reserved=1000):
        return module.inspect_storage(path,required,statvfs=lambda p:NS(f_bavail=available,f_frsize=4096,f_bfree=reserved))

    def test_reserved_root_blocks_do_not_accept_an_unprivileged_vm(self):
        with TemporaryDirectory()as td:
            report=self.inspect(td,0,1,reserved=1000000)
            self.assertFalse(report['passed']);self.assertEqual(report['available_bytes'],0)

    def test_exact_threshold_is_accepted(self):
        with TemporaryDirectory()as td:self.assertTrue(self.inspect(td,2,8192)['passed'])

    def test_one_byte_below_threshold_holds_work(self):
        with TemporaryDirectory()as td:self.assertFalse(self.inspect(td,2,8193)['passed'])

    def test_actual_fragment_size_is_used(self):
        with TemporaryDirectory()as td:self.assertEqual(self.inspect(td,3,1)['available_bytes'],12288)

    def test_invalid_requirements_do_not_reach_the_filesystem_probe(self):
        def forbidden(path):raise AssertionError('Unexpected filesystem probe')
        for value in (0,-1,True,1.5,'100'):
            with self.subTest(value=value),self.assertRaises(ValueError):
                module.inspect_storage(ROOT,value,statvfs=forbidden)

    def test_missing_path_is_not_created(self):
        with TemporaryDirectory()as td:
            path=Path(td)/'absent'
            with self.assertRaises(FileNotFoundError):self.inspect(path,10,1)
            self.assertFalse(path.exists())

    def test_existing_disk_is_inspected_without_modification(self):
        with TemporaryDirectory()as td:
            path=Path(td)/'disk.qcow2';path.write_bytes(b'fixture')
            report=self.inspect(path,10,1)
            self.assertEqual(report['path'],str(path.resolve()))
            self.assertEqual(path.read_bytes(),b'fixture')
            self.assertEqual(list(Path(td).iterdir()),[path])


if __name__=='__main__':unittest.main()
