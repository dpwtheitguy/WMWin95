"""Installer publication/integrity checks with disposable synthetic inputs."""
import sys,tempfile,json,hashlib,zlib,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage_explorer_roles as staging

class StageExplorerRolesTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.packet=self.root/staging.PACKET;self.packet.mkdir(parents=True);self.output=self.root/'private/output';self.output.mkdir()
        self.png=self.output/'explorer-toolbar-grip.png';self.png.write_bytes(b'disposable source identity')
        self.plane=self.packet/'grip.zlib';self.plane.write_bytes(zlib.compress(bytes((15,254))))
        self.index={'schema':1,'parts':{'toolbar-grip':{'source_png':self.png.name,'source_png_sha256':self.sha(self.png),'cells':self.plane.name,'cells_sha256':self.sha(self.plane),'dimensions':[2,1]}}};self.save()
    def sha(self,p):return hashlib.sha256(p.read_bytes()).hexdigest()
    def save(self):
        p=self.packet/staging.INDEX;p.write_text(json.dumps(self.index));self.digest=self.sha(p)
    def stage(self):
        with patch.object(staging,'INDEX_SHA',self.digest):return staging.stage(self.output,root=self.root)
    def test_stages_verified_planes_and_publishes_index_last(self):
        original=self.png.read_bytes();records=self.stage();self.assertEqual([r['output']for r in records],['grip.zlib',staging.INDEX]);self.assertEqual(self.png.read_bytes(),original)
        self.assertEqual((self.output/self.plane.name).read_bytes(),self.plane.read_bytes());self.assertEqual((self.output/staging.INDEX).stat().st_mode&511,0o644)
    def test_tampered_source_does_not_replace_existing_index(self):
        p=self.output/staging.INDEX;p.write_bytes(b'old index');self.png.write_bytes(b'changed')
        with self.assertRaises(ValueError):self.stage()
        self.assertEqual(p.read_bytes(),b'old index');self.assertFalse((self.output/self.plane.name).exists())
    def test_plane_hash_and_coordinates_are_both_checked(self):
        for payload,fix_hash in [(b'changed',False),(zlib.compress(bytes((15,255))),True),(zlib.compress(bytes((15,254)))+b'trailing',True)]:
            with self.subTest(payload=payload):
                self.plane.write_bytes(payload)
                if fix_hash:self.index['parts']['toolbar-grip']['cells_sha256']=self.sha(self.plane);self.save()
                with self.assertRaises(ValueError):self.stage()
                self.assertFalse((self.output/staging.INDEX).exists())
    def test_linked_output_is_rejected_without_touching_target(self):
        target=self.root/'keep';target.write_bytes(b'unchanged');(self.output/staging.INDEX).symlink_to(target)
        with self.assertRaises(ValueError):self.stage()
        self.assertEqual(target.read_bytes(),b'unchanged')
    def test_packet_overlap_and_public_output_are_rejected(self):
        for out in (self.packet,self.root/'public'):
            with self.assertRaises(ValueError):staging.stage(out,root=self.root)
    def test_changed_pinned_index_is_rejected(self):
        (self.packet/staging.INDEX).write_bytes(b'changed')
        with self.assertRaises(ValueError):self.stage()

if __name__=='__main__':unittest.main()
