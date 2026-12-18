"""Three further bounded filesystem/navigation recovery regressions."""
import errno
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from win95lx.explorer.file_operations import FileClipboard,copy_entry
from win95lx.explorer.presentation import DriveView
from win95lx.explorer.tree_model import FolderTree,Entry,LoadRequest,LoadResult

class MoreExplorerSmallWins(unittest.TestCase):
 def test_stale_same_folder_cut_is_failure_instead_of_clearing_clipboard(self):
  with TemporaryDirectory()as temporary:
   root=Path(temporary);source=root/'gone.txt';source.write_text('selected');clipboard=FileClipboard((Path('gone.txt'),),True);source.unlink()
   remaining,errors=clipboard.transfer(DriveView(root),'.')
   self.assertEqual(remaining,clipboard);self.assertEqual(len(errors),1);self.assertFalse(source.exists())
 def test_copy_close_failure_removes_owned_target(self):
  with TemporaryDirectory()as temporary:
   root=Path(temporary);source=root/'source';target=root/'target';source.write_bytes(b'original bytes');original_open=Path.open
   class FailsAtClose:
    def __enter__(self):self.stream=original_open(target,'xb');return self.stream
    def __exit__(self,*_):
     self.stream.close()
     raise OSError(errno.ENOSPC,'Delayed buffered write failure')
   def open_path(path,mode='r',*args,**kwargs):
    return FailsAtClose()if path==target and mode=='xb'else original_open(path,mode,*args,**kwargs)
   with patch('pathlib.Path.open',open_path):
    with self.assertRaises(OSError)as caught:copy_entry(source,target)
   self.assertEqual(caught.exception.errno,errno.ENOSPC);self.assertFalse(target.exists());self.assertEqual(source.read_bytes(),b'original bytes')
 def test_failed_exclusive_open_preserves_preexisting_target(self):
  with TemporaryDirectory()as temporary:
   root=Path(temporary);source=root/'source';target=root/'target';source.write_text('source');target.write_text('preserve target')
   with self.assertRaises(FileExistsError):copy_entry(source,target)
   self.assertEqual(target.read_text(),'preserve target');self.assertEqual(source.read_text(),'source')
 def test_same_folder_cut_accepts_existing_broken_symlink(self):
  with TemporaryDirectory()as temporary:
   root=Path(temporary);link=root/'broken';link.symlink_to('missing')
   remaining,errors=FileClipboard((Path('broken'),),True).transfer(DriveView(root),'.')
   self.assertFalse(errors);self.assertFalse(remaining.sources);self.assertTrue(link.is_symlink());self.assertEqual(link.readlink(),Path('missing'))
 def test_right_arrow_retries_an_expanded_failed_initial_tree_load(self):
  tree=FolderTree();request=tree.key('Right');tree.apply(LoadResult(request,error='access-denied'))
  retry=tree.key('Right');self.assertIsInstance(retry,LoadRequest);self.assertGreater(retry.generation,request.generation)
  self.assertFalse(tree.apply(LoadResult(request,(Entry('stale'),))));self.assertTrue(tree.apply(LoadResult(retry,(Entry('recovered'),))))
  tree.key('Right');self.assertEqual(tree.selected,('recovered',))

if __name__=='__main__':unittest.main()
