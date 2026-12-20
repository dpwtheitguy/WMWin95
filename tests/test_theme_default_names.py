"""Native filename identity and state guards for default-theme setup labels."""
import hashlib,json,tempfile,unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage_theme_default_names as stage
from stage_theme_icons import ROLES

INDICES={'computer':16,'network':17,'recycle-empty':20,'recycle-full':21}
def fixture(root):
    texts={'definition':'\n'.join('[CLSID\\{'+clsid+'}\\DefaultIcon]\n'+key+'=%WinDir%SYSTEM\\COOL.DLL,'+str(INDICES[role])for role,(clsid,key)in ROLES.items()).encode(), 'native2-plus/COOL.DLL':b'original dll', 'native2-plus/NINFO.TXT':b'width=800\nheight=600\nbpp=8\ndpi=96\nlocale=1033\n','native-preview/VINFO.TXT':b'theme=Windows Default\npreview=120,76,464,476,Preview Windows Default\n'}
    roles={'computer':1,'network':2,'recycle-full':3,'recycle-empty':4}
    for role,row in roles.items():texts['native-preview/FS'+str(row)+'.TXT']=('foreground_is_preview=1\nfocus_class=ListBox\nfocus_id=614\nlist_selection='+str(row)+'\nlist_count=6\nfilename=C:\\WINDOWS\\SYSTEM\\Cool.dll,'+str(INDICES[role])+'\n').encode()
    for name in ['native-preview','native2-plus']:texts[name+'/restored.json']=json.dumps({'different_pixels':0,'media_equal':True,'final_status':{'running':True}}).encode()
    inputs={}
    for name,data in texts.items():
        p=root/'private'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);inputs[name]={'path':str(p.relative_to(root)),'sha256':hashlib.sha256(data).hexdigest()}
    return {'schema':1,'roles':roles,'inputs':inputs,'source_dll_sha256':hashlib.sha256(b'original dll').hexdigest(),'profile':'unit native-input identity guard'}
def replace(root,catalog,name,data):
    p=root/catalog['inputs'][name]['path'];p.write_bytes(data);catalog['inputs'][name]['sha256']=hashlib.sha256(data).hexdigest()

class NativeDefaultLabels(unittest.TestCase):
    def test_observed_filename_case_is_preserved(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c=fixture(root);names=stage.prepare_names(root,c);self.assertEqual(names['network'],'C:\\WINDOWS\\SYSTEM\\Cool.dll,17')
    def test_changed_input_bytes_are_rejected(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c=fixture(root);(root/c['inputs']['definition']['path']).write_bytes(b'changed')
            with self.assertRaises(ValueError):stage.prepare_names(root,c)
    def test_stale_selection_diagnostic_is_rejected(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c=fixture(root);replace(root,c,'native-preview/VINFO.TXT',b'theme=Current Windows settings\npreview=120,76,464,476,Preview Windows Default\n')
            with self.assertRaises(ValueError):stage.prepare_names(root,c)
    def test_wrong_selected_row_is_rejected(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c=fixture(root);key='native-preview/FS2.TXT';raw=(root/c['inputs'][key]['path']).read_bytes();replace(root,c,key,raw.replace(b'list_selection=2',b'list_selection=1'))
            with self.assertRaises(ValueError):stage.prepare_names(root,c)
    def test_different_installed_dll_is_rejected(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c=fixture(root);replace(root,c,'native2-plus/COOL.DLL',b'different')
            with self.assertRaises(ValueError):stage.prepare_names(root,c)
    def test_incomplete_restoration_is_rejected(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c=fixture(root);replace(root,c,'native-preview/restored.json',b'{"different_pixels":1,"media_equal":true,"final_status":{"running":true}}')
            with self.assertRaises(ValueError):stage.prepare_names(root,c)
    def test_only_verified_default_labels_change(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c=fixture(root);catalog=root/'profile.json';catalog.write_text(json.dumps(c));out=root/'assets';out.mkdir();names=stage.prepare_names(root,c);meta={'art':{'tick':[1]},'names':{'Windows Default':{**{k:v.upper()for k,v in names.items()},'sound:test':'preserve'},'Nature':{'computer':'unchanged'}}};dest=out/'theme-previews.json';dest.write_text(json.dumps(meta));stage.stage(out,root=root,catalog_path=catalog);actual=json.loads(dest.read_text());self.assertEqual(actual['art'],meta['art']);self.assertEqual(actual['names']['Nature'],meta['names']['Nature']);self.assertEqual(actual['names']['Windows Default']['sound:test'],'preserve');self.assertEqual(actual['names']['Windows Default']['network'],names['network'])

if __name__=='__main__':unittest.main()
