"""Safe file listing, copy and registration, including failed and stale operations."""
import os,sys,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.font_catalog import FontCatalog,FontFace,MAX_FONT_BYTES
from win95lx.control_panel.font_sources import scan,Drive,install_source

class Scanner:
    def __init__(self):self.listed=()
    def inventory(self):return self.listed
    def query(self,path):
        if not path.read_bytes().startswith(b'good'):raise ValueError('Not a font')
        return (FontFace(path,0,'Example','Regular','TrueType'),)
    def visible(self,path):return any(face.path==path for face in self.listed)

class SourceTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.home=Path(temp.name)
        self.base=self.home/'media';self.folder=self.base/'fonts';self.folder.mkdir(parents=True)
        self.drive=Drive('e',self.base)
        self.path=self.folder/'sample.TTF';self.path.write_bytes(b'good-font')
        self.scanner=Scanner();self.catalog=FontCatalog(home=self.home,scanner=self.scanner,cache=self.update)
        self.dest=self.catalog.root/self.path.name
    def update(self):
        self.scanner.listed=tuple(self.scanner.query(p)[0] for p in self.catalog.root.glob('*.TTF') if p.is_file())
    def listing(self):return scan(self.drive,self.folder,self.scanner)
    def link(self):
        install_source(self.catalog,self.drive,self.listing().sources[0],False)
        self.assertTrue(self.dest.is_symlink())
    def test_order_bounded_folder_level_and_ordinary_files_only(self):
        (self.folder/'B').mkdir();(self.folder/'a').mkdir()
        (self.folder/'B'/'nested.ttf').write_bytes(b'good')
        (self.folder/'.hidden.ttf').write_bytes(b'good')
        (self.folder/'external.ttf').symlink_to(self.path)
        (self.folder/'escape').symlink_to(self.home)
        (self.folder/'broken.ttf').write_bytes(b'damaged')
        with (self.folder/'too-large.ttf').open('wb') as f:f.truncate(MAX_FONT_BYTES+1)
        listing=self.listing()
        self.assertEqual(listing.path_label,'e:\\fonts')
        self.assertEqual([f.label for f in listing.folders],['e:\\','fonts','a','B'])
        self.assertEqual([f.kind for f in listing.folders],['open','current','closed','closed'])
        self.assertEqual([f.path for f in listing.sources],[self.path]);self.assertEqual(len(listing.errors),2)
    def test_cancel_and_escape(self):
        self.assertIsNone(scan(self.drive,self.folder,self.scanner,lambda:True))
        with self.assertRaises(PermissionError):scan(self.drive,self.home,self.scanner)
        symlink=self.base/'other';symlink.symlink_to(self.home)
        with self.assertRaises(PermissionError):scan(self.drive,symlink,self.scanner)
    def test_duplicate_face_names_have_distinct_filenames(self):
        other=self.folder/'another.TTF';other.write_bytes(b'good')
        labels=[item.label for item in self.listing().sources]
        self.assertEqual(len(set(labels)),2)
        for name in ('another.TTF','sample.TTF'):self.assertTrue(any(name in item for item in labels))
    def test_changed_file_and_ancestor_rejected(self):
        item=self.listing().sources[0];self.path.write_bytes(b'good-altered')
        with self.assertRaisesRegex(ValueError,'changed'):install_source(self.catalog,self.drive,item,False)
        other=self.folder.rename(self.home/'moved');self.folder.symlink_to(other)
        with self.assertRaises(PermissionError):install_source(self.catalog,self.drive,item,True)
        self.assertFalse(self.catalog.manifest.exists())
    def test_link_is_removable_across_sessions_and_keeps_source(self):
        self.link();other=FontCatalog(home=self.home,scanner=self.scanner,cache=self.update)
        self.assertIsNone(other.removal_reason(self.dest));other.remove(self.dest)
        self.assertFalse(self.dest.is_symlink());self.assertEqual(self.path.read_bytes(),b'good-font')
    def test_dangling_link_stays_reachable(self):
        self.link();self.path.unlink()
        self.assertEqual(self.catalog.inventory()[0].format,'Unavailable')
        self.catalog.remove(self.dest);self.assertFalse(self.dest.is_symlink())
    def test_replaced_link_cannot_be_removed(self):
        self.link()
        target=self.folder/'another.TTF';target.write_bytes(b'good2')
        changed=self.folder/'replacement';changed.symlink_to(target);os.replace(changed,self.dest)
        with self.assertRaises(PermissionError):self.catalog.remove(self.dest)
        self.assertEqual(target.read_bytes(),b'good2');self.assertTrue(self.dest.is_symlink())
    def test_link_collision_with_unmanaged_broken_symlink(self):
        self.dest.parent.mkdir(parents=True);self.dest.symlink_to(self.home/'absent')
        with self.assertRaises(FileExistsError):self.catalog.install(self.path,copy=False)
        self.assertEqual(self.dest.readlink(),self.home/'absent')
    def test_source_already_visible_does_not_prove_registration(self):
        self.scanner.listed=self.scanner.query(self.path);self.catalog.cache=lambda:None
        with self.assertRaisesRegex(ValueError,'not enabled'):self.catalog.install(self.path,copy=False)
        self.assertFalse(self.dest.is_symlink());self.assertFalse(self.catalog.manifest.exists())
    def test_install_ledger_failure_keeps_source(self):
        with patch.object(self.catalog,'save_ledger',side_effect=OSError('Disk full')):
            with self.assertRaises(OSError):self.link()
        self.assertFalse(self.dest.is_symlink());self.assertFalse(self.catalog.manifest.exists())
        self.assertEqual(self.path.read_bytes(),b'good-font')
    def test_register_cache_failure_keeps_source(self):
        self.catalog.cache=lambda:(_ for _ in ()).throw(RuntimeError('offline'))
        with self.assertRaises(RuntimeError):self.link()
        self.assertFalse(self.dest.is_symlink());self.assertFalse(self.catalog.manifest.exists())
        self.assertEqual(self.path.read_bytes(),b'good-font')
    def test_removal_cache_failure_restores_same_link_and_record(self):
        self.link();identity=self.dest.lstat().st_ino;ledger=self.catalog.ledger()
        self.catalog.cache=lambda:(_ for _ in ()).throw(RuntimeError('offline'))
        with self.assertRaises(RuntimeError):self.catalog.remove(self.dest)
        self.assertTrue(self.dest.is_symlink());self.assertEqual(self.dest.lstat().st_ino,identity)
        self.assertEqual(self.catalog.ledger(),ledger);self.assertIsNone(self.catalog.removal_reason(self.dest))
    def test_external_copied_file_links_are_not_registrations(self):
        self.catalog.install(self.path);self.dest.unlink();self.dest.symlink_to(self.path)
        with self.assertRaises(PermissionError):self.catalog.remove(self.dest)
        self.assertTrue(self.dest.is_symlink())
if __name__=='__main__':unittest.main()
