import hashlib,struct,tempfile,unittest,json
from pathlib import Path
from tools.stage_namespace_small_icons import stage_small_group_icon,stage
from tools.pixels import read

def dib(size=16):
    stride=((size*4+31)//32)*4;mask=((size+31)//32)*4
    palette=b''.join(bytes((0,0,255 if i==1 else 0,0))for i in range(16))
    return struct.pack('<IiiHHIIiiII',40,size,size*2,1,4,0,stride*size,0,0,16,0)+palette+bytes([0x11])*(stride*size)+bytes(mask*size)
def group(*entries):
    return struct.pack('<HHH',0,1,len(entries))+b''.join(struct.pack('<BBBBHHIH',size,size,16,0,1,4,length,ident)for size,length,ident in entries)

class SmallNamespaceArt(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.out=Path(self.tmp.name)
    def test_uses_native_small_resource_and_records_its_digest(self):
        small=dib();large=dib(32);record=stage_small_group_icon(group((32,len(large),40),(16,len(small),41)),{40:large,41:small},self.out,18)
        w,h,pixels=read(self.out/record['output']);self.assertEqual((w,h),(16,16));self.assertTrue(all(p==(255,0,0,255)for p in pixels))
        self.assertEqual(record['image_id'],41);self.assertEqual(record['sha256'],hashlib.sha256(small).hexdigest());self.assertEqual(record['output'],'shell32-small-18.png')
    def test_missing_small_variant_never_scales_large_art(self):
        large=dib(32);self.assertIsNone(stage_small_group_icon(group((32,len(large),40)),{40:large},self.out,18));self.assertEqual(list(self.out.iterdir()),[])
    def test_mismatched_group_dimensions_reject_before_writing(self):
        large=dib(32)
        with self.assertRaisesRegex(ValueError,'dimensions'):stage_small_group_icon(group((16,len(large),41)),{41:large},self.out,18)
        self.assertEqual(list(self.out.iterdir()),[])
    def test_missing_image_reference_cannot_fall_back_to_other_entry(self):
        with self.assertRaises(KeyError):stage_small_group_icon(group((16,100,41)),{40:dib()},self.out,18)
        self.assertEqual(list(self.out.iterdir()),[])


class ProfileStaging(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);profiles={}
        for name,version in [('classic','4.0.0.1111'),('ie4','4.72.2106.4'),('plus','4.72.2106.4')]:
            folder=self.root/name;folder.mkdir();image=bytearray(dib())
            if name=='classic':image[-4]=128
            values={'version':version,'width':'800','height':'600','dpi':'96','bpp':'8','locale':'1033','color.width':'16','color.height':'16','mask.width':'16','mask.height':'16','small.resource':'41'}
            parts={'info':('\n'.join(k+'='+v for k,v in values.items())).encode(),'restored':json.dumps(dict(different_pixels=0,media_equal=True,final_status=dict(running=True))).encode(),'capture':b'pinned-native-capture','group':group((16,len(image),41)),'icon':bytes(image)}
            row={'version':version}
            for key,data in parts.items():
                file=folder/key;file.write_bytes(data);row[key]=dict(path=str(file.relative_to(self.root)),sha256=hashlib.sha256(data).hexdigest())
            profiles[name]=row
        self.data=dict(schema=1,profiles=profiles);self.catalog=self.root/'catalog.json';self.save()
    def save(self):self.catalog.write_text(json.dumps(self.data))
    def test_profiles_retain_distinct_pixels_and_explicit_default(self):
        for selected,alpha in [('ie4',255),('classic',0),('plus',255)]:
            out=self.root/('out-'+selected);rows=stage(out,selected,root=self.root,catalog=self.catalog)
            self.assertEqual(read(out/'shell32-small-18.png')[2][0][3],alpha)
            self.assertEqual(read(out/'namespace-network-small-classic.png')[2][0][3],0)
            self.assertEqual(json.loads((out/'namespace-network-small.json').read_text())['selected'],selected);self.assertEqual(len(rows),5)
    def test_changed_original_input_rejects_before_publishing(self):
        (self.root/'ie4/icon').write_bytes(dib(32));out=self.root/'rejected'
        with self.assertRaisesRegex(ValueError,'input changed'):stage(out,root=self.root,catalog=self.catalog)
        self.assertFalse(out.exists())
    def test_wrong_native_mode_rejects_even_with_updated_file_pin(self):
        file=self.root/'plus/info';file.write_bytes(file.read_bytes().replace(b'dpi=96',b'dpi=120'));self.data['profiles']['plus']['info']['sha256']=hashlib.sha256(file.read_bytes()).hexdigest();self.save()
        with self.assertRaisesRegex(ValueError,'conditions'):stage(self.root/'rejected',root=self.root,catalog=self.catalog)
        self.assertFalse((self.root/'rejected').exists())
    def test_missing_profile_is_not_inherited(self):
        del self.data['profiles']['plus'];self.save()
        with self.assertRaisesRegex(ValueError,'inventory'):stage(self.root/'rejected',root=self.root,catalog=self.catalog)
    def test_unknown_selection_rejects(self):
        with self.assertRaisesRegex(ValueError,'Unknown'):stage(self.root/'rejected','rtm',root=self.root,catalog=self.catalog)
