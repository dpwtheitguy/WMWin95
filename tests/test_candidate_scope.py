import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from candidate_scope import inventory,compare


class CandidateScopeTests(unittest.TestCase):
    def test_uninspected_shell_change_cannot_hide_behind_matching_applet(self):
        before={'mouse.py':{'sha256':'same'},'shell.py':{'sha256':'old'}}
        after={'mouse.py':{'sha256':'same'},'shell.py':{'sha256':'new'}}
        result=compare(before,after,['mouse.py'])
        self.assertEqual(result['status'],'fail');self.assertEqual(result['unexpected'],['shell.py'])

    def test_additions_removals_and_exact_allowed_changes(self):
        result=compare({'old':1,'same':2},{'new':3,'same':2},['old','new'])
        self.assertEqual(result['status'],'pass');self.assertEqual(result['changed'],['new','old'])
        self.assertEqual(compare({'old':1},{'new':2},['new'])['unexpected'],['old'])

    def test_source_modes_and_bytes_count_but_python_caches_do_not(self):
        with TemporaryDirectory()as folder:
            root=Path(folder);p=root/'app.py';p.write_text('a');before=inventory(root)
            (root/'__pycache__').mkdir();(root/'__pycache__/app.pyc').write_bytes(b'cache')
            self.assertEqual(inventory(root),before)
            p.chmod(0o755);self.assertNotEqual(inventory(root),before)
            p.write_text('b');self.assertNotEqual(inventory(root)['app.py']['sha256'],before['app.py']['sha256'])

    def test_symlinks_are_not_silently_followed(self):
        with TemporaryDirectory()as folder:
            root=Path(folder);(root/'link').symlink_to('/etc/hosts')
            with self.assertRaises(ValueError):inventory(root)

    def test_allowlist_is_exact_relative_paths(self):
        for path in ('../shell.py','/shell.py','./shell.py','','a//b'):
            with self.subTest(path=path),self.assertRaises(ValueError):compare({}, {}, [path])
