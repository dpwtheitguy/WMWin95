"""Current preview labels follow an identified original asset pair, not a theme name."""
import ast,tempfile,unittest
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace as NS
ROOT=Path(__file__).resolve().parents[1]
ROLES={'computer':'computer','network':'network-neighborhood','recycle-empty':32,'recycle-full':33}

def model(assets,values,factories,current_names,*,pending=None,named_names=None):
    tree=ast.parse((ROOT/'src/win95lx/apps/theme_previews.py').read_text());names={'build_previews','current_icon_resource_name'}
    nodes=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='Row' or isinstance(n,ast.FunctionDef)and n.name in names or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in('POINTERS','SOUNDS','VISUALS')for t in n.targets)]
    data={'pointers':{},'sounds':{},'icons':values,'wallpaper':{},'screensaver':{}}
    def load(path):return {'names':named_names or {},'current_names':current_names,'art':{}}if path.name=='theme-previews.json'else{'themes':factories}
    env=dict(dataclass=dataclass,Path=Path,load_json=load,ROLES=ROLES,BUILTINS={})
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'<actual-preview-resource-model>','exec'),env)
    providers={k:NS(export_current=lambda v=v:v)for k,v in data.items()};controller=NS(pending=NS(name=pending)if pending else None,themes={pending:data}if pending else{},providers=providers)
    shell=NS(pointer_library=NS(names=[]),images={'computer':'cached-stock'})
    return env['build_previews'](NS(controller=controller,shell=shell,assets=assets,display_name=lambda v:v))[1][2]

class CurrentResourceOrigin(unittest.TestCase):
    def fixture(self,root):
        assets=root/'assets';assets.mkdir();pair={'large':'computer32.png','small':'computer16.png'}
        for name in pair.values():(assets/name).write_bytes(b'unit model does not decode pixels')
        values={key:str(assets/value)for key,value in pair.items()};factories={'Windows Default':{'icons':{'computer':pair}}};aliases={'Windows Default':{'computer':{'filename':'C:\\WINDOWS\\SYSTEM\\Cool.dll,16','field':'C:\\WINDOWS\\SYSTEM\\Cool.dll,16'}}};return assets,pair,values,factories,aliases
    def test_current_after_factory_apply_keeps_original_resource_name(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));self.assertEqual(model(a,{'computer':v},f,n)[1].filename,n['Windows Default']['computer']['filename'])
    def test_current_after_restart_does_not_need_pending_theme_identity(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));rows=model(a,{'computer':dict(v)},dict(f),dict(n));self.assertEqual(rows[1].field,n['Windows Default']['computer']['filename']);self.assertEqual(rows[1].path,Path(v['large']))
    def test_same_filename_outside_active_asset_library_is_not_relabelled(self):
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);a,p,v,f,n=self.fixture(root);external=root/'custom';external.mkdir();custom={}
            for size,name in p.items():(external/name).write_bytes(b'user icon');custom[size]=str(external/name)
            self.assertEqual(model(a,{'computer':custom},f,n)[1].filename,custom['large'])
    def test_mixed_size_origins_are_not_claimed_as_one_original_resource(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));(a/'other16.png').write_bytes(b'other');v['small']=str(a/'other16.png');self.assertEqual(model(a,{'computer':v},f,n)[1].filename,v['large'])
    def test_two_conflicting_origin_labels_do_not_choose_arbitrarily(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));f['Other']={'icons':{'computer':dict(p)}};n['Other']={'computer':{'filename':'C:\\OTHER.DLL,1','field':'C:\\OTHER.DLL,1'}};self.assertEqual(model(a,{'computer':v},f,n)[1].filename,v['large'])
    def test_duplicate_factory_labels_for_one_origin_are_unambiguous(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));f['Other']={'icons':{'computer':dict(p)}};n['Other']=dict(n['Windows Default']);self.assertEqual(model(a,{'computer':v},f,n)[1].filename,n['Windows Default']['computer']['filename'])
    def test_origin_follows_resource_when_assigned_to_another_desktop_role(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));self.assertEqual(model(a,{'network':v},f,n)[2].filename,n['Windows Default']['computer']['filename'])
    def test_unassigned_cached_icon_does_not_invent_a_source_filename(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));row=model(a,{},f,n)[1];self.assertEqual(row.filename,'');self.assertEqual(row.icon,'cached-stock')
    def test_unqualified_current_alias_falls_back_to_actual_file(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));self.assertEqual(model(a,{'computer':v},f,{})[1].filename,v['large'])
    def test_display_field_is_not_treated_as_an_executable_or_source_path(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));n['Windows Default']['computer']={'filename':'C:\\THEMES\\Example.ico','field':'C:\\THEMES\\Example'};row=model(a,{'computer':v},f,n)[1];self.assertEqual(row.filename,'C:\\THEMES\\Example.ico');self.assertEqual(row.field,'C:\\THEMES\\Example');self.assertEqual(row.path,Path(v['large']))
    def test_explicit_native_field_is_not_extension_stripped_twice(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));n['Windows Default']['computer']={'filename':'C:\\THEMES\\Example.ico','field':'C:\\THEMES\\Example.ico'};self.assertEqual(model(a,{'computer':v},f,n)[1].field,'C:\\THEMES\\Example.ico')
    def test_incomplete_display_descriptor_does_not_relabel_a_resource(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));n['Windows Default']['computer']={'filename':'invented','field':None};self.assertEqual(model(a,{'computer':v},f,n)[1].filename,v['large'])
    def test_named_pending_inventory_retains_existing_named_alias(self):
        with tempfile.TemporaryDirectory()as td:
            a,p,v,f,n=self.fixture(Path(td));self.assertEqual(model(a,{'computer':v},f,{},pending='Windows Default',named_names={'Windows Default':{'computer':n['Windows Default']['computer']['filename']}})[1].filename,n['Windows Default']['computer']['filename'])

if __name__=='__main__':unittest.main()
