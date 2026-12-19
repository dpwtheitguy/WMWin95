"""Prevent weakened provenance/format gates; synthetic files are not native proof."""
import hashlib,json,struct,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'dev'))
from icon_stretch_cases import verified,bitmap24,metadata

class InputTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
    def record(self,name,raw):
        p=self.root/name;p.write_bytes(raw);return {'path':name,'sha256':hashlib.sha256(raw).hexdigest()}
    def test_reference_hash_and_path_are_verified(self):
        r=self.record('input',b'valid');inputs={};self.assertEqual(verified(self.root,r,inputs),b'valid')
        self.assertEqual(len(inputs),1);(self.root/'input').write_bytes(b'changed')
        with self.assertRaises(ValueError):verified(self.root,r,{})
        for name in ('../input','/input'):
            with self.assertRaises(ValueError):verified(self.root,dict(r,path=name),{})
    def test_symlink_inputs_are_rejected(self):
        r=self.record('input',b'valid');(self.root/'link').symlink_to(self.root/'input')
        with self.assertRaises(ValueError):verified(self.root,dict(r,path='link'),{})
    def test_native_plane_dimensions_and_format_are_bounded(self):
        for size in(16,20):
            stride=(size*3+3)&~3;raw=bytearray(54+stride*size);raw[:2]=b'BM';struct.pack_into('<I',raw,10,54);struct.pack_into('<IiiHHI',raw,14,40,size,size,1,24,0)
            self.assertEqual(bitmap24(raw,size),[(0,0,0)]*(size*size))
            for offset,fmt,value in((18,'<i',32),(22,'<i',-size),(28,'<H',8),(30,'<I',1)):
                bad=bytearray(raw);struct.pack_into(fmt,bad,offset,value)
                with self.assertRaises(ValueError):bitmap24(bad,size)
            with self.assertRaises(ValueError):bitmap24(raw+b'x',size)
    def test_profile_and_icon_bitmap_conditions_cannot_be_inherited(self):
        base={'dpi':96,'bpp':8,'lcid':1033,'os':[4,0,1111],'window_icon':{'width':16,'height':16,'bits':8},'versions':[{'name':n,'available':1,'file_version':[4,0,0,950]}for n in('GDI32.DLL','USER32.DLL')]}
        case={'metadata':self.record('meta',json.dumps(base).encode())};self.assertEqual(metadata(case,self.root,{}),base)
        changes=[dict(base,bpp=32),dict(base,dpi=120),dict(base,os=[4,0,950]),dict(base,window_icon={'width':32,'height':32,'bits':8}),dict(base,versions=[{'name':n,'available':1,'file_version':[5,0,0,0]}for n in('GDI32.DLL','USER32.DLL')])]
        for value in changes:
            case={'metadata':self.record('meta',json.dumps(value).encode())}
            with self.assertRaises(ValueError):metadata(case,self.root,{})

if __name__=='__main__':unittest.main()
