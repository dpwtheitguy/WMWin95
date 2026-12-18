"""Bad/stale history entries must not break opening a document or Start."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from win95lx.recent_documents import RecentDocuments, record_document

class RecentRecovery(unittest.TestCase):
    def test_invalid_path_in_history_does_not_break_documents_menu(self):
        with TemporaryDirectory() as folder:
            root=Path(folder); good=root/'Good.txt'; good.write_text('good')
            path=root/'history.json'; path.write_text(json.dumps(['/bad\0name', str(good)]))
            history=RecentDocuments(path)
            self.assertEqual(history.paths(), [good])
            self.assertEqual(history.entries(), [good])

    def test_inaccessible_entry_does_not_hide_other_documents(self):
        with TemporaryDirectory() as folder:
            root=Path(folder); good=root/'Good.txt'; good.write_text('good'); bad=root/'private.txt'
            path=root/'history.json'; path.write_text(json.dumps([str(bad), str(good)]))
            original=Path.is_file
            def probe(p):
                if p==bad: raise PermissionError('no access')
                return original(p)
            with patch.object(Path, 'is_file', probe):
                self.assertEqual(RecentDocuments(path).entries(), [good])

    def test_symlink_loop_is_not_recorded_or_propagated_to_caller(self):
        with TemporaryDirectory() as folder:
            root=Path(folder); loop=root/'loop'; loop.symlink_to(loop)
            history=RecentDocuments(root/'history.json')
            history.add(loop)
            self.assertEqual(history.paths(), [])
            with patch('win95lx.recent_documents.RecentDocuments', return_value=history):
                record_document(loop)
