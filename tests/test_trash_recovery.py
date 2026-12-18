"""Recycle Bin survives damaged metadata and refuses self-recycling."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from win95lx.explorer.trash import TrashStore


class TrashRecovery(unittest.TestCase):
    def test_corrupt_metadata_does_not_hide_other_entries(self):
        for bad in (b'not an ini file', b'\xff', b'[Trash Info]\nPath=/one\nPath=/two\n',
                    b'[Trash Info]\nPath=/bad%00name\n'):
            with self.subTest(bad=bad), TemporaryDirectory() as folder:
                root = Path(folder); store = TrashStore(root/'Trash')
                source = root/'good.txt'; source.write_text('keep')
                name = store.put(source)
                (store.files/'bad').write_text('untouched')
                (store.info/'bad.trashinfo').write_bytes(bad)
                self.assertEqual([e[0] for e in store.entries()], [name])
                self.assertEqual((store.files/'bad').read_text(), 'untouched')

    def test_inaccessible_stored_item_does_not_break_listing(self):
        with TemporaryDirectory() as folder:
            root=Path(folder); store=TrashStore(root/'Trash')
            a=root/'A.txt'; b=root/'B.txt'; a.write_text('a');b.write_text('b')
            good=store.put(a); blocked=store.put(b)
            original=Path.exists
            def exists(path):
                if path==store.files/blocked: raise PermissionError('denied')
                return original(path)
            with patch.object(Path,'exists',exists):
                self.assertEqual([entry[0] for entry in store.entries()], [good])
            self.assertEqual(len(store.entries()),2)

    def test_default_store_respects_xdg_data_home(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, {'XDG_DATA_HOME': folder}):
            self.assertEqual(TrashStore().root, Path(folder)/'Trash')

    def test_relative_xdg_data_home_is_ignored(self):
        with patch.dict(os.environ, {'XDG_DATA_HOME': 'relative'}):
            self.assertEqual(TrashStore().root, Path.home()/'.local/share/Trash')

    def test_stale_restore_is_a_file_error(self):
        with TemporaryDirectory() as folder:
            store = TrashStore(Path(folder)/'Trash')
            with self.assertRaises(FileNotFoundError):
                store.restore('already-removed')

    def test_trash_and_its_ancestor_cannot_be_recycled(self):
        for which in ('root', 'ancestor'):
            with self.subTest(which=which), TemporaryDirectory() as folder:
                root = Path(folder); store = TrashStore(root/'Trash')
                store.files.mkdir(parents=True); store.info.mkdir()
                (store.files/'keep').write_text('safe')
                source = store.root if which == 'root' else root
                with self.assertRaises(OSError) as error: store.put(source)
                self.assertIn('cannot be recycled', str(error.exception))
                self.assertEqual((store.files/'keep').read_text(), 'safe')
                self.assertEqual(list(store.info.iterdir()), [])

    def test_symlink_to_trash_remains_an_ordinary_link(self):
        with TemporaryDirectory() as folder:
            root=Path(folder); store=TrashStore(root/'Trash')
            store.files.mkdir(parents=True); store.info.mkdir()
            link=root/'link'; link.symlink_to(store.root, target_is_directory=True)
            name=store.put(link); store.restore(name)
            self.assertTrue(link.is_symlink()); self.assertTrue(store.root.is_dir())
