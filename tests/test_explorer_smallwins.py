"""Filesystem/tree regressions found in the bounded December17audit."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from win95lx.explorer.file_operations import copy_entry
from win95lx.explorer.tree_model import Entry,FolderTree,LoadRequest,LoadResult

class ExplorerSmallWins(unittest.TestCase):
 def test_directory_copy_rejects_symlink_alias_into_its_source(self):
  with TemporaryDirectory()as temporary:
   root=Path(temporary);source=root/'source';source.mkdir();(source/'data.txt').write_text('keep')
   alias=root/'alias';alias.symlink_to(source,target_is_directory=True);target=alias/'nested-copy'
   # Reaching recursive copying here is already unsafe; avoid a runaway test.
   with patch('win95lx.explorer.file_operations.shutil.copytree',side_effect=AssertionError('Unsafe recursive copy reached'))as copy:
    with self.assertRaisesRegex(ValueError,'into itself'):copy_entry(source,target)
   copy.assert_not_called();self.assertFalse(target.exists());self.assertEqual((source/'data.txt').read_text(),'keep')
 def test_replaced_expanded_tree_node_collapses_and_can_load_with_right(self):
  tree=FolderTree();root_request=tree.request_expand(());tree.apply(LoadResult(root_request,(Entry('folder'),)))
  old_request=tree.request_expand(('folder',));tree.apply(LoadResult(old_request,(Entry('old child'),)))
  tree.select(('folder',));refresh=tree.request_expand((),refresh=True);tree.apply(LoadResult(refresh,(Entry('folder',link=True),)))
  self.assertNotIn(('folder',),tree.expanded);self.assertNotIn(('folder','old child'),tree.nodes)
  request=tree.key('Right');self.assertIsInstance(request,LoadRequest);self.assertEqual(request.key,('folder',))
  self.assertFalse(tree.apply(LoadResult(old_request,(Entry('stale'),))));self.assertTrue(tree.apply(LoadResult(request,(Entry('new child'),))))
  self.assertEqual(tree.nodes[('folder',)].children,(('folder','new child'),))

if __name__=='__main__':unittest.main()
