"""Reject ambiguous references and preserve cached outputs on failed staging."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('property_stage',ROOT/'tools/stage_property_sheet_roles.py')
stage=importlib.util.module_from_spec(spec);spec.loader.exec_module(stage)

class PropertyRoleStage(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name);self.out=self.root/'assets';self.out.mkdir()
  self.source=self.out/'frame.png';self.source.write_bytes(b'bound source')
  self.metadata=dict(width='800',height='600',bpp='8',dpi='96',locale='1033',tab='0',rect='0,0,3,1')
  self.colors=[(i,i+1,i+2,255)for i in range(25)]
  self.vectors=[self.colors,[(i+30,i+31,i+32,255)for i in range(25)],[(i+60,i+61,i+62,255)for i in range(25)]]
  entry=dict(asset='frame.png',source_sha256=hashlib.sha256(self.source.read_bytes()).hexdigest(),tab=0,profile='test')
  self.images={self.source:(3,1,[self.colors[i]for i in (2,9,15)])}
  self.metas={}
  for index,label in enumerate(('stock','first','second')):
   image=self.root/(label+'.png');image.write_bytes(label.encode())
   meta=self.root/(label+'.txt');meta.write_text(label)
   entry[label]=dict(image=image.name,image_sha256=stage.digest(image),metadata=meta.name,metadata_sha256=stage.digest(meta))
   pixels=[(0,0,0,255)]*(800*600);pixels[:3]=[self.vectors[index][i]for i in (2,9,15)]
   self.images[image]=(800,600,pixels);self.metas[meta]=dict(self.metadata,index=index)
  self.reference=self.root/'reference.json';self.document=dict(schema=1,pins={},scope='synthetic guard test',frames=[entry]);self.save()
 def save(self):self.reference.write_text(json.dumps(self.document))
 def run_stage(self):
  with patch.object(stage,'read',side_effect=lambda p:self.images[p]),patch.object(stage,'fields',side_effect=lambda p:self.metas[p]),patch.object(stage,'colors',side_effect=lambda d:self.vectors[d['index']]):
   return stage.stage(self.out,project_root=self.root,reference=self.reference)
 def test_ambiguous_vectors_leave_existing_outputs_untouched(self):
  old=self.out/'frame.roles.zlib';old.write_bytes(b'previous');self.vectors[2]=self.vectors[1]
  with self.assertRaisesRegex(ValueError,'Ambiguous'):self.run_stage()
  self.assertEqual(old.read_bytes(),b'previous');self.assertFalse((self.out/'property-sheet-roles.json').exists())
 def test_source_identity_rejected_before_publication(self):
  self.source.write_bytes(b'changed')
  with self.assertRaisesRegex(ValueError,'source asset'):self.run_stage()
  self.assertFalse((self.out/'property-sheet-roles.json').exists())
 def test_native_dimensions_must_match_metadata(self):
  key=self.root/'first.png';self.images[key]=(799,600,self.images[key][2])
  with self.assertRaisesRegex(ValueError,'metadata'):self.run_stage()
 def test_replacement_preserves_inherited_hardlink(self):
  import os
  old=self.out/'frame.roles.zlib';old.write_bytes(b'prior cache');inherited=self.root/'inherited';os.link(old,inherited)
  self.run_stage()
  self.assertEqual(inherited.read_bytes(),b'prior cache');self.assertNotEqual(old.read_bytes(),b'prior cache')
  self.assertEqual(old.stat().st_mode&0o777,0o644)
 def test_dynamic_cells_are_fixed_and_reported_without_inheriting_roles(self):
  entry=self.document['frames'][0];entry.update(required_roles=[2,9],dynamic_regions=dict(rectangles=[[2,0,1,1]]),dynamic_scope='Live field repaints this rectangle.',max_source_mismatch=0,max_changed_unclassified=0);self.save();self.run_stage()
  result=json.loads((self.out/'property-sheet-roles.json').read_text())['frames']['frame.png']
  self.assertEqual(result['dynamic_excluded_pixels'],1)
  import zlib
  self.assertEqual(zlib.decompress((self.out/'frame.roles.zlib').read_bytes()),bytes([2,9,254]))
 def test_exclusion_bounds_and_scope_are_strict(self):
  for regions in (dict(rectangles=[[0,0,4,1]]),dict(rectangles=[[True,0,1,1]]),dict(circles=[[1,0,1]]),dict(unknown=[])):
   with self.assertRaises(ValueError):stage.dynamic_mask(dict(dynamic_regions=regions,dynamic_scope='test'),3,1)
  with self.assertRaises(ValueError):stage.dynamic_mask(dict(dynamic_regions=dict(rectangles=[])),3,1)
 def test_dynamic_circle_uses_pixel_centers_and_is_deterministic(self):
  entry=dict(dynamic_regions=dict(circles=[[2,2,2]]),dynamic_scope='Live clock hands.')
  mask=stage.dynamic_mask(entry,4,4);self.assertEqual(sum(mask),12)
  self.assertEqual(mask,stage.dynamic_mask(entry,4,4));self.assertEqual(mask[0],0)
 def test_discrepancy_gate_preserves_previous_outputs(self):
  entry=self.document['frames'][0];entry.update(required_roles=[2,9],max_changed_unclassified=0)
  self.images[self.root/'first.png'][2][2]=(255,0,255,255);self.save()
  old=self.out/'frame.roles.zlib';old.write_bytes(b'previous')
  with self.assertRaisesRegex(ValueError,'discrepancy gate'):self.run_stage()
  self.assertEqual(old.read_bytes(),b'previous');self.assertFalse((self.out/'property-sheet-roles.json').exists())
 def test_json_native_metadata_preserves_actual_conditions(self):
  path=self.root/'native.json';data=dict(probe='datetime-theme1',os=[4,0,1111],screen=[800,600],window=[110,110,404,341],colors=list(range(25)),bpp=8,dpi=96,lcid=1033,tab=1)
  path.write_text(json.dumps(data));fields=stage.native_fields(path,'datetime-theme1')
  self.assertEqual(fields['rect'],'110,110,404,341');self.assertEqual(fields['color24'],'24');self.assertEqual(fields['locale'],'1033')
  for key,value in (('os',[4,0,950]),('colors',[True]*25),('window',[110,110,404]),('dpi',True)):
   path.write_text(json.dumps(dict(data,**{key:value})))
   with self.assertRaises(ValueError):stage.native_fields(path,'datetime-theme1')
 def test_runtime_overpaint_and_every_native_input_invalidate_setup_cache(self):
  reference=json.loads((ROOT/'config/property-sheet-role-reference.json').read_text())
  declarations=json.loads((ROOT/'config/asset-stage-dependencies.json').read_text())
  declared=declarations.get('stages',declarations)['stage_property_sheet_roles']
  self.assertIn('src/win95lx/apps/datetime.py',declared['conservative_code_closure'])
  self.assertTrue(set(reference['pins'])<=set(declared['private_inputs']))
  for entry in reference['frames']:
   self.assertIn(entry['asset'],declared['upstream_outputs'])
   for label in ('stock','first','second'):
    for field in ('image','metadata'):self.assertIn(entry[label][field],declared['private_inputs'])

if __name__=='__main__':unittest.main()
