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

if __name__=='__main__':unittest.main()
