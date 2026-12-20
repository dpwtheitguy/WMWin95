"""Source binding, palette refresh and no-I/O warm rendering contracts."""
import hashlib,json,sys,tempfile,unittest,zlib
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import cairo
from win95lx.control_panel.property_frames import load,PreparedFrames,prepare_all
from win95lx.apps.theme_frame import SYSTEM_COLORS

class PropertyFrames(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.surface=cairo.ImageSurface(cairo.FORMAT_RGB24,3,2);cr=cairo.Context(self.surface);cr.set_source_rgb(.2,.3,.4);cr.paint();self.surface.write_to_png(str(self.root/'frame.png'))
  packed=zlib.compress(bytes((2,9,15,254,8,5)));(self.root/'roles.zlib').write_bytes(packed)
  self.entry=dict(roles='roles.zlib',source_sha256=self.sha('frame.png'),roles_sha256=self.sha('roles.zlib'),size=[3,2])
  self.document=dict(schema=1,frames={'frame.png':self.entry});self.write()
  self.palette={name:(10,20,30)for name in SYSTEM_COLORS}
 def sha(self,name):return hashlib.sha256((self.root/name).read_bytes()).hexdigest()
 def write(self):
  (self.root/'property-sheet-roles.json').write_text(json.dumps(self.document))
 def loaded(self):return load(self.root,['frame.png'],[self.surface])
 def test_warm_draw_does_not_load_or_prepare(self):
  value=self.loaded();value.prepare(self.palette);calls=[];p=NS(cr=None,image=lambda *a:calls.append(a))
  with patch.object(Path,'read_bytes',side_effect=AssertionError('paint file read')),patch.object(value.renderers[0],'surface',side_effect=AssertionError('paint preparation')):
   for unused in range(20):value.draw(p,0)
  self.assertEqual(len(calls),20);self.assertIs(calls[0][0],calls[-1][0])
 def test_palette_refresh_replaces_surface_and_preserves_fixed_pixel(self):
  value=self.loaded();value.prepare(self.palette);old=value.current[0].surface;old.flush();fixed=bytes(old.get_data()[12:16])
  updated=dict(self.palette,ButtonFace=(200,1,2));value.prepare(updated);new=value.current[0].surface;new.flush()
  self.assertIsNot(old,new);self.assertEqual(bytes(new.get_data()[12:16]),fixed)
  self.assertNotEqual(bytes(old.get_data()[8:12]),bytes(new.get_data()[8:12]))
 def test_failed_refresh_keeps_published_set(self):
  value=self.loaded();value.prepare(self.palette);old=value.current
  value.renderers=(*value.renderers,NS(surface=lambda *a,**k:(_ for _ in()).throw(ValueError('failed'))))
  with self.assertRaises(ValueError):value.prepare(dict(self.palette,ButtonFace=(1,2,3)))
  self.assertIs(value.current,old)
 def test_source_or_roles_replacement_is_rejected(self):
  (self.root/'frame.png').write_bytes(b'wrong')
  with self.assertRaisesRegex(ValueError,'source identity'):self.loaded()
 def test_wrong_dimensions_or_trailing_data_rejected(self):
  self.entry['size']=[4,2];self.write()
  with self.assertRaises(ValueError):self.loaded()
  self.entry['size']=[3,2];(self.root/'roles.zlib').write_bytes(zlib.compress(bytes((2,9,15,254,8,5)))+b'extra');self.entry['roles_sha256']=self.sha('roles.zlib');self.write()
  with self.assertRaisesRegex(ValueError,'role data'):self.loaded()
 def test_unregistered_consumer_is_not_claimed_themed(self):
  self.assertIsNone(load(self.root,['other.png'],[self.surface]))
 def test_partially_registered_set_rejected(self):
  with self.assertRaisesRegex(ValueError,'Incomplete'):load(self.root,['frame.png','other.png'],[self.surface,self.surface])
 def test_palette_identical_refresh_reuses_cached_surface(self):
  value=self.loaded();value.prepare(self.palette);old=value.current[0].surface;value.prepare(dict(self.palette));self.assertIs(old,value.current[0].surface)
 def test_control_roles_are_explicit_and_default_caption_guard_stays_strict(self):
  packed=zlib.compress(bytes((15,15,15,254,8,5)));(self.root/'roles.zlib').write_bytes(packed);self.entry['roles_sha256']=self.sha('roles.zlib');self.write()
  with self.assertRaisesRegex(ValueError,'color roles'):self.loaded()
  self.entry['required_roles']=[15];self.write();self.loaded().prepare(self.palette)
  for invalid in ([],[False],[25]):
   self.entry['required_roles']=invalid;self.write()
   with self.assertRaisesRegex(ValueError,'color roles'):self.loaded()
 def test_named_catalogue_stays_inside_bundle(self):
  with self.assertRaisesRegex(ValueError,'catalogue'):load(self.root,['frame.png'],[self.surface],catalogue='../outside.json')

class PropertyFrameGroups(unittest.TestCase):
 setUp=PropertyFrames.setUp
 sha=PropertyFrames.sha
 write=PropertyFrames.write
 loaded=PropertyFrames.loaded
 def test_scoped_control_key_uses_bound_source(self):
  entry=dict(self.entry,source='frame.png')
  self.document['frames']={'scoped-check':entry}
  entry['roles_sha256']=self.sha('roles.zlib');self.write()
  model=load(self.root,['scoped-check'],[self.surface]);model.prepare(self.palette)
  self.assertEqual(len(model.current),1)
 def test_group_failure_keeps_all_published_surfaces(self):
  first=self.loaded();second=self.loaded();prepare_all((first,second),self.palette)
  before=(first.current,second.current)
  with patch.object(second,'build',side_effect=ValueError('fault')):
   with self.assertRaises(ValueError):prepare_all((first,second),dict(self.palette,ButtonFace=(1,2,3)))
  self.assertIs(first.current,before[0]);self.assertIs(second.current,before[1])
 def test_destroy_releases_masks_and_ignores_late_draw(self):
  model=self.loaded();model.prepare(self.palette);model.close()
  self.assertEqual(model.current,());self.assertEqual(model.renderers,())
  model.draw(NS(image=lambda *a:self.fail('late paint')),0)
  with self.assertRaises(RuntimeError):model.prepare(self.palette)

if __name__=='__main__':unittest.main()
