"""Default.THM's DLL indices and two-size icon bindings survive preparation."""
import json,struct,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage_theme_icons as stage
import stage_theme_appearance as appearance_stage
from pixels import read

INDICES={'computer':16,'network':17,'recycle-empty':20,'recycle-full':21}
def definition():
    return '\n'.join('[CLSID\\{'+clsid+'}\\DefaultIcon]\n'+key+'=%WinDir%SYSTEM\\COOL.DLL,'+str(INDICES[role]) for role,(clsid,key)in stage.ROLES.items()).encode('cp1252')
def dib(size):
    stride=((size*4+31)//32)*4;mask=((size+31)//32)*4
    return struct.pack('<IiiHHIIiiII',40,size,size*2,1,4,0,stride*size,0,0,16,0)+bytes(64)+bytes(stride*size)+bytes(mask*size)
def resources():
    rows=[]
    for index in range(22):
        ids=[200+index*2,201+index*2]
        group=struct.pack('<HHH',0,1,2)+b''.join(struct.pack('<BBBBHHIH',size,size,16,0,1,4,len(dib(size)),image)for size,image in zip((16,32),ids))
        rows.append((14,index+1,1033,group,'PE'))
        rows.extend((3,image,1033,dib(size),'PE')for size,image in zip((16,32),ids))
    return rows

class OriginalDefaultIcons(unittest.TestCase):
    def test_original_associations_keep_distinct_zero_based_indices(self):
        self.assertEqual(stage.default_associations(definition()),INDICES)
    def test_unrecognized_library_is_rejected(self):
        with self.assertRaises(ValueError):stage.default_associations(definition().replace(b'COOL.DLL',b'OTHER.DLL'))
    def test_negative_index_is_rejected(self):
        with self.assertRaises(ValueError):stage.default_associations(definition().replace(b',16',b',-1'))
    def prepare(self,root):
        source=root/'private/cabsets/plus95';source.mkdir(parents=True);(source/'DEFAULT.THM').write_bytes(definition());(source/'COOL.DLL').write_bytes(b'unit PE input; extractor independently exercised by native asset gate');out=root/'assets';out.mkdir();return out
    def test_every_role_has_original_large_and_small_binding_and_provenance(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);out=self.prepare(root)
            with patch.object(stage,'ROOT',root),patch.object(stage,'extract',return_value=resources()):icons,records=stage.stage_default(out)
            self.assertEqual(len(records),8);self.assertEqual(set(icons),set(INDICES))
            for role,pair in icons.items():
                self.assertEqual(set(pair),{'large','small'})
                for kind,size in [('large',32),('small',16)]:self.assertEqual(read(out/pair[kind])[:2],(size,size))
            for r in records:
                self.assertEqual(r['extract_index'],INDICES[r['role']]);self.assertEqual(r['group_id'],INDICES[r['role']]+1);self.assertEqual(r['bpp'],4);self.assertEqual(len(r['image_sha256']),64)
    def test_appearance_stage_keeps_real_default_icon_bindings(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);out=self.prepare(root);media=root/'private/reference/media/plus';media.mkdir(parents=True);(media/'PLUS.INF').write_text('');(out/'themes-library.json').write_text(json.dumps({'provenance':[],'themes':{}}))
            bindings={'computer':{'large':'qualified-32.png','small':'qualified-16.png'}};record={'type':'DEFAULT_THEME_ICON','output':'qualified-32.png'}
            with patch.object(appearance_stage,'ROOT',root),patch.object(appearance_stage,'read_legacy_appearance',return_value={'colors':{},'fonts':{},'metrics':{}}),patch.object(appearance_stage,'stage_default',return_value=(bindings,[record])):
                records=appearance_stage.stage(out)
            catalog=json.loads((out/'themes-library.json').read_text())
            self.assertEqual(catalog['themes']['Windows Default']['icons'],bindings)
            self.assertIn(record,records)

    def test_missing_late_role_does_not_publish_partial_assets(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);out=self.prepare(root);incomplete=[r for r in resources()if not(r[0]==14 and r[1]==22)]
            with patch.object(stage,'ROOT',root),patch.object(stage,'extract',return_value=incomplete),self.assertRaises(ValueError):stage.stage_default(out)
            self.assertEqual(list(out.iterdir()),[])

if __name__=='__main__':unittest.main()
