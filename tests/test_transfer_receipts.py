import errno
from dataclasses import FrozenInstanceError
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import win95lx.explorer.file_operations as ops
from win95lx.explorer.presentation import DriveView

class TransferReceipts(unittest.TestCase):
 def setUp(self):
  self.temp=TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.dest=self.root/'dest';self.dest.mkdir();self.view=DriveView(self.root)
 def file(self,name='a',payload=b'original'):
  path=self.root/name;path.write_bytes(payload);return path
 def detailed(self,*names,move=False,folder='dest'):
  return ops.FileClipboard(tuple(Path(n)for n in names),move).transfer_detailed(self.view,folder)
 def test_regular_copy_has_real_paths_and_before_after_identity(self):
  source=self.file();r=self.detailed('a');item=r.receipts[0]
  self.assertEqual((item.status,item.verb,item.kind),('committed','copy','file'));self.assertEqual((item.source,item.target),(source,self.dest/'a'))
  self.assertEqual(item.before_source.identity,item.after_source.identity);self.assertEqual(item.before_target.state,'absent');self.assertEqual(item.after_target.identity.size,8)
  self.assertEqual((self.dest/'a').read_bytes(),b'original');self.assertNotEqual(item.before_source.identity.inode,item.after_target.identity.inode);self.assertEqual(r.failures,());self.assertEqual(r.clipboard.sources,(Path('a'),))
 def test_same_folder_copy_records_actual_casefold_collision_name(self):
  self.file('a');self.file('COPY OF A',b'preserve');self.file('Copy (2) of a',b'other')
  r=self.detailed('a',folder='.');item=r.receipts[0];self.assertEqual(item.target,self.root/'Copy (3) of a');self.assertEqual(item.target.read_bytes(),b'original');self.assertEqual(item.status,'committed');self.assertEqual((self.root/'COPY OF A').read_bytes(),b'preserve')
 def test_move_receipt_preserves_entry_identity_and_clears_clipboard(self):
  self.file();r=self.detailed('a',move=True);item=r.receipts[0]
  self.assertEqual(item.status,'committed');self.assertEqual(item.verb,'move');self.assertEqual(item.after_source.state,'absent');self.assertEqual(item.before_source.identity.inode,item.after_target.identity.inode);self.assertEqual(r.clipboard.sources,())
 def test_mixed_partial_batch_keeps_success_and_failure_receipts_in_order(self):
  self.file('a');self.file('b');(self.dest/'b').write_bytes(b'preexisting');self.file('c')
  r=self.detailed('a','b','c',move=True)
  self.assertEqual([x.status for x in r.receipts],['committed','failed','committed']);self.assertEqual(r.clipboard.sources,(Path('b'),));self.assertEqual(len(r.failures),1)
  self.assertFalse((self.root/'a').exists());self.assertTrue((self.root/'b').exists());self.assertEqual((self.dest/'b').read_bytes(),b'preexisting');self.assertEqual(r.receipts[1].before_target.identity,r.receipts[1].after_target.identity)
 def test_directory_copy_preserves_nested_bytes_and_symlink(self):
  folder=self.root/'folder';folder.mkdir();(folder/'child').write_bytes(b'data');(folder/'link').symlink_to('../outside')
  r=self.detailed('folder');item=r.receipts[0];self.assertEqual((item.status,item.kind),('committed','directory'));self.assertEqual((self.dest/'folder/child').read_bytes(),b'data');self.assertTrue((self.dest/'folder/link').is_symlink());self.assertEqual((self.dest/'folder/link').readlink(),Path('../outside'))
 def test_symlink_copy_and_move_do_not_dereference_leaf(self):
  link=self.root/'link';link.symlink_to('/definitely/not/present')
  r=self.detailed('link');item=r.receipts[0];self.assertEqual((item.status,item.kind),('committed','symlink'));self.assertEqual(item.before_source.identity.link_target,'/definitely/not/present');self.assertEqual(item.after_target.identity.link_target,item.before_source.identity.link_target)
  (self.dest/'link').unlink();r=self.detailed('link',move=True);self.assertEqual(r.receipts[0].status,'committed');self.assertFalse(link.is_symlink());self.assertTrue((self.dest/'link').is_symlink())
 def test_same_folder_move_is_noop_not_mutation(self):
  self.file();r=self.detailed('a',move=True,folder='.');item=r.receipts[0];self.assertEqual(item.status,'noop');self.assertFalse(item.mutation_attempted);self.assertEqual(item.before_source.identity,item.after_target.identity);self.assertEqual(r.clipboard.sources,())
 def test_missing_same_folder_cut_is_failed_and_retained(self):
  r=self.detailed('missing',move=True,folder='.');item=r.receipts[0];self.assertEqual(item.status,'failed');self.assertFalse(item.mutation_attempted);self.assertEqual(item.before_source.state,'absent');self.assertEqual(r.clipboard.sources,(Path('missing'),));self.assertTrue(r.failures)
 def test_directory_into_itself_rejected_without_output(self):
  folder=self.root/'folder';(folder/'child').mkdir(parents=True);r=self.detailed('folder',folder='folder/child');item=r.receipts[0];self.assertEqual(item.status,'failed');self.assertFalse((folder/'child/folder').exists())
 def test_copy_failure_with_completed_cleanup_is_failed_not_committed(self):
  self.file()
  def broken(original,copied):copied.write(b'partial');raise OSError(errno.ENOSPC,'copy failed')
  with patch.object(ops.shutil,'copyfileobj',broken):r=self.detailed('a')
  item=r.receipts[0];self.assertEqual(item.status,'failed');self.assertEqual(item.after_target.state,'absent');self.assertTrue((self.root/'a').exists());self.assertFalse((self.dest/'a').exists())
 def test_failed_regular_copy_cleanup_is_indeterminate_with_exact_residue(self):
  self.file();real_unlink=Path.unlink
  def broken(original,copied):copied.write(b'partial');raise OSError(errno.ENOSPC,'copy failed')
  def no_cleanup(path,*args,**kwargs):
   if path==self.dest/'a':raise PermissionError(errno.EACCES,'cleanup failed')
   return real_unlink(path,*args,**kwargs)
  with patch.object(ops.shutil,'copyfileobj',broken),patch.object(Path,'unlink',no_cleanup):r=self.detailed('a')
  item=r.receipts[0];self.assertEqual(item.status,'indeterminate');self.assertEqual(item.target,self.dest/'a');self.assertEqual(item.after_target.state,'present');self.assertEqual((self.dest/'a').read_bytes(),b'partial');self.assertTrue(any('copy failed'in x for x in item.error_chain));self.assertTrue(any('cleanup failed'in x for x in item.error_chain));self.assertTrue(r.failures)
 def test_failed_directory_cleanup_is_indeterminate(self):
  folder=self.root/'folder';folder.mkdir();(folder/'a').write_bytes(b'data');real_tree=ops.shutil.copytree
  def broken(source,target,**kwargs):(target/'partial').write_bytes(b'partial');raise OSError(errno.ENOSPC,'tree copy failed')
  with patch.object(ops.shutil,'copytree',broken),patch.object(ops.shutil,'rmtree',side_effect=PermissionError(errno.EACCES,'tree cleanup failed')):r=self.detailed('folder')
  self.assertEqual(r.receipts[0].status,'indeterminate');self.assertEqual((self.dest/'folder/partial').read_bytes(),b'partial');self.assertEqual((folder/'a').read_bytes(),b'data')
 def test_move_raises_after_actual_rename_is_indeterminate_never_retried(self):
  source=self.file();real=ops.move_entry;calls=[]
  def lost(src,dst):calls.append((src,dst));real(src,dst);raise RuntimeError('acknowledgement lost')
  with patch.object(ops,'move_entry',lost):r=self.detailed('a',move=True)
  item=r.receipts[0];self.assertEqual(item.status,'indeterminate');self.assertEqual(item.after_source.state,'absent');self.assertEqual(item.before_source.identity.inode,item.after_target.identity.inode);self.assertEqual(len(calls),1);self.assertEqual(r.clipboard.sources,(Path('a'),));self.assertEqual((self.dest/'a').read_bytes(),b'original')
 def test_success_return_without_expected_output_is_indeterminate(self):
  self.file()
  with patch.object(ops,'copy_entry',lambda *_:None):r=self.detailed('a')
  self.assertEqual(r.receipts[0].status,'indeterminate');self.assertEqual(r.receipts[0].after_target.state,'absent');self.assertTrue(r.failures)
 def test_source_change_during_copy_is_not_claimed_unchanged(self):
  source=self.file();real=ops.copy_entry
  def changes(src,dst):real(src,dst);src.write_bytes(b'new content')
  with patch.object(ops,'copy_entry',changes):r=self.detailed('a')
  self.assertEqual(r.receipts[0].status,'indeterminate');self.assertNotEqual(r.receipts[0].before_source.identity,r.receipts[0].after_source.identity);self.assertEqual((self.dest/'a').read_bytes(),b'original')
 def test_unsupported_fifo_copy_is_failed_without_touching_source(self):
  import os
  os.mkfifo(self.root/'fifo');r=self.detailed('fifo');self.assertEqual((r.receipts[0].status,r.receipts[0].kind),('failed','other'));self.assertFalse((self.dest/'fifo').exists())
 def test_directory_move_preserves_entire_owned_tree(self):
  folder=self.root/'folder';folder.mkdir();(folder/'child').write_bytes(b'data')
  r=self.detailed('folder',move=True);item=r.receipts[0];self.assertEqual((item.status,item.kind),('committed','directory'));self.assertEqual(item.before_source.identity.inode,item.after_target.identity.inode);self.assertFalse(folder.exists());self.assertEqual((self.dest/'folder/child').read_bytes(),b'data')
 def test_missing_source_failure_does_not_prevent_other_copy_receipt(self):
  self.file();r=self.detailed('missing','a');self.assertEqual([x.status for x in r.receipts],['failed','committed']);self.assertEqual(r.receipts[0].error_errno,errno.ENOENT);self.assertEqual((self.dest/'a').read_bytes(),b'original')
 def test_missing_source_parent_fails_with_no_observed_output(self):
  r=self.detailed('absent-parent/a');item=r.receipts[0];self.assertEqual(item.status,'failed');self.assertTrue(item.mutation_attempted);self.assertEqual(item.before_source.state,'absent');self.assertEqual(item.after_target.state,'absent')
 def test_source_outside_root_fails_before_primitive_invocation(self):
  r=self.detailed('../escape/a');item=r.receipts[0];self.assertEqual(item.status,'failed');self.assertFalse(item.mutation_attempted);self.assertIsNone(item.source);self.assertIsNone(item.target)
 def test_metadata_readback_failure_is_indeterminate_not_success(self):
  self.file();real=ops._observe
  def unreadable(path):
   if path==self.dest/'a'and path.exists():return ops.PathObservation('unavailable',error='readback denied',error_errno=errno.EACCES)
   return real(path)
  with patch.object(ops,'_observe',unreadable):r=self.detailed('a')
  self.assertEqual(r.receipts[0].status,'indeterminate');self.assertEqual(r.receipts[0].after_target.error_errno,errno.EACCES);self.assertEqual((self.dest/'a').read_bytes(),b'original')
 def test_name_allocation_failure_does_not_invent_final_target(self):
  self.file();real=Path.iterdir
  def denied(path):
   if path==self.root:raise PermissionError(errno.EACCES,'cannot list destination')
   return real(path)
  with patch.object(Path,'iterdir',denied):r=self.detailed('a',folder='.')
  item=r.receipts[0];self.assertEqual(item.status,'failed');self.assertIsNone(item.target);self.assertFalse(item.mutation_attempted);self.assertEqual(item.after_target.state,'not-observed');self.assertEqual((self.root/'a').read_bytes(),b'original')
 def test_uncertain_EEXIST_after_partial_copy_never_allocates_another_name(self):
  self.file();calls=[]
  def ambiguous(src,dst):calls.append(dst);dst.write_bytes(b'partial');raise FileExistsError(errno.EEXIST,'ambiguous cleanup collision')
  with patch.object(ops,'copy_entry',ambiguous):r=self.detailed('a',folder='.')
  item=r.receipts[0];self.assertEqual(item.status,'indeterminate');self.assertEqual(item.target,self.root/'Copy of a');self.assertEqual(len(calls),1);self.assertFalse((self.root/'Copy (2) of a').exists());self.assertEqual(item.target.read_bytes(),b'partial')
 def test_certain_existing_candidate_race_retries_and_records_final_name(self):
  self.file();real=ops._observe;created=[]
  def race(path):
   if path==self.root/'Copy of a'and not created:path.write_bytes(b'racer');created.append(path)
   return real(path)
  with patch.object(ops,'_observe',race):r=self.detailed('a',folder='.')
  self.assertEqual(len(r.receipts),1);self.assertEqual(r.receipts[0].status,'committed');self.assertEqual(r.receipts[0].target,self.root/'Copy (2) of a');self.assertEqual((self.root/'Copy of a').read_bytes(),b'racer')
 def test_frozen_result_and_receipt_are_immutable(self):
  self.file();r=self.detailed('a')
  with self.assertRaises(FrozenInstanceError):r.receipts=()
  with self.assertRaises(FrozenInstanceError):r.receipts[0].status='failed'
 def test_invalid_destination_raises_before_mutation_as_legacy_api(self):
  self.file()
  with self.assertRaises((OSError,ValueError)):self.detailed('a',folder='../escape')
  self.assertTrue((self.root/'a').exists());self.assertFalse((self.dest/'a').exists())
 def test_legacy_api_shape_and_effects_remain_unchanged(self):
  self.file();clip=ops.FileClipboard((Path('a'),));result,errors=clip.transfer(self.view,'dest');self.assertIs(result,clip);self.assertIsInstance(errors,list);self.assertEqual(errors,[]);self.assertEqual((self.dest/'a').read_bytes(),b'original')

if __name__=='__main__':unittest.main()
