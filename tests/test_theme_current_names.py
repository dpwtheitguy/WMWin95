"""Current metadata requires actual selected rows and original resource identity."""
import hashlib,json,tempfile,unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage_theme_current_names as stage

def fixture(root):
    inputs={};capture=Path('private/native');library={'themes':{},'icon_provenance':[],'appearance_provenance':[]};scenes=[];colors={f'color.{i}':str(i)for i in range(25)};conditions={'width':'800','height':'600','bpp':'8','dpi':'96','locale':'1033'}
    def put(name,data):
        path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data);inputs[str(name)]=hashlib.sha256(data).hexdigest()
    def text(name,data):put(name,('\n'.join(k+'='+str(v)for k,v in data.items())+'\n').encode())
    put(capture/'restored.json',json.dumps({'different_pixels':0,'media_equal':True,'final_status':{'running':True}}).encode())
    for i in range(13):
        name='Windows Default'if i==0 else f'Theme {i}';scene={'index':i,'name':name,'roles':{}};library['themes'][name]={'icons':{}};definition=f'private/original/theme-{i}.thm';put(definition,f'original definition {i}'.encode());samples={}
        text(capture/f'SCN{i}.TXT',{**conditions,**colors,'scene_index':i,'applied_theme':name,'applied_icons_only':'1','initial_after_reopen':'0','preview':'120,76,464,476,Preview Current Windows settings'})
        for role,row in stage.ROLE_ROWS.items():
            data=b'default dll'if i==0 else f'original {i} {role}'.encode();source=f'private/original/dll0.dll'if i==0 else f'private/original/{i}-{role}.ico';copy=f'private/copy/dll0.dll'if i==0 else f'private/copy/{i}-{role}.ico';put(source,data);put(copy,data);pair={'large':f'{i}-{role}-32.png','small':f'{i}-{role}-16.png'};library['themes'][name]['icons'][role]=pair
            digest=hashlib.sha256(data).hexdigest();idx={'computer':16,'network':17,'recycle-full':21,'recycle-empty':20}[role]if i==0 else 0
            binding={'row':row,'factory_pair':pair,'source':source,'source_sha256':digest,'definition':definition,'copied_source':copy,'resource_index':idx};scene['roles'][role]=binding
            library['icon_provenance'].append({'role':role,'output':pair['large'],'source':source,'source_sha256':digest,'definition':definition,'definition_sha256':inputs[definition]})
            src='C:\\WINDOWS\\SYSTEM\\Cool.dll'if i==0 else f'C:\\PROGRAM FILES\\PLUS!\\THEMES\\Theme {i} {role}.ico';display=src+','+str(idx)if i==0 or role.startswith('recycle')else src[:-4];samples[row]={'filename':display,'source_file':src}
        for row in range(6):text(capture/f'FS{i*6+row}.TXT',{**colors,'scene_index':i,'applied_theme':name,'list_selection':row,'list_count':'6','focus_id':'614','list_focus':'1','foreground_is_preview':'1','pointer':'798,598',**samples.get(row,{'filename':''})})
        scenes.append(scene)
    return {'schema':1,'profile':'unit native-input guards','capture_root':str(capture),'conditions':conditions,'colors':colors,'inputs':inputs,'scenes':scenes},library

def replace(root,catalog,name,old,new):
    path=root/name;raw=path.read_bytes().replace(old,new);path.write_bytes(raw);catalog['inputs'][str(name)]=hashlib.sha256(raw).hexdigest()

class CurrentMetadata(unittest.TestCase):
    def test_all52_origins_keep_raw_name_and_native_display_distinct(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c,lib=fixture(root);names=stage.prepare(root,c,lib);self.assertEqual(sum(len(v)for v in names.values()),52);self.assertTrue(names['Theme 1']['computer']['filename'].endswith('.ico'));self.assertFalse(names['Theme 1']['computer']['field'].endswith('.ico'));self.assertTrue(names['Theme 1']['recycle-full']['field'].endswith('.ico,0'))
    def test_input_digest_change_is_rejected(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c,lib=fixture(root);(root/'private/native/FS1.TXT').write_bytes(b'changed')
            with self.assertRaises(ValueError):stage.prepare(root,c,lib)
    def test_wrong_selected_row_is_rejected_even_with_updated_digest(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c,lib=fixture(root);replace(root,c,'private/native/FS1.TXT',b'list_selection=1',b'list_selection=2')
            with self.assertRaises(ValueError):stage.prepare(root,c,lib)
    def test_wrong_original_resource_bytes_are_rejected(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c,lib=fixture(root);name='private/copy/1-computer.ico';replace(root,c,name,b'original',b'not-original')
            with self.assertRaises(ValueError):stage.prepare(root,c,lib)
    def test_changed_factory_pair_does_not_inherit_qualified_name(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c,lib=fixture(root);lib['themes']['Theme 1']['icons']['computer']=dict(lib['themes']['Theme 1']['icons']['computer'],large='unqualified.png')
            with self.assertRaises(ValueError):stage.prepare(root,c,lib)
    def test_conflicting_names_for_shared_pair_are_not_averaged(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c,lib=fixture(root);source=c['scenes'][1]['roles']['computer'];c['scenes'][2]['roles']['computer']=dict(source);lib['themes']['Theme 2']['icons']['computer']=dict(source['factory_pair'])
            with self.assertRaisesRegex(ValueError,'Ambiguous'):stage.prepare(root,c,lib)
    def test_stage_preserves_existing_named_metadata(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c,lib=fixture(root);profile=root/'profile.json';profile.write_text(json.dumps(c));out=root/'assets';out.mkdir();(out/'themes-library.json').write_text(json.dumps(lib));before={'art':{'tick':[1]},'names':{'Default':'named-canary'}};(out/'theme-previews.json').write_text(json.dumps(before));stage.stage(out,root=root,catalog_path=profile);actual=json.loads((out/'theme-previews.json').read_text());self.assertEqual(actual['art'],before['art']);self.assertEqual(actual['names'],before['names']);self.assertEqual(len(actual['current_names']),13)
    def test_invalid_input_leaves_existing_metadata_unchanged(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);c,lib=fixture(root);profile=root/'profile.json';profile.write_text(json.dumps(c));out=root/'assets';out.mkdir();(out/'themes-library.json').write_text(json.dumps(lib));dest=out/'theme-previews.json';dest.write_bytes(b'{"names":{"canary":"unchanged"}}');before=dest.read_bytes();(root/'private/native/SCN0.TXT').write_bytes(b'bad')
            with self.assertRaises(ValueError):stage.stage(out,root=root,catalog_path=profile)
            self.assertEqual(dest.read_bytes(),before)

if __name__=='__main__':unittest.main()
