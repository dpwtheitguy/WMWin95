"""Portable parser, qualification, cache and startup regressions; no original art.

The synthetic one-pixel alphabet below tests invariants, not Windows fidelity.
Native glyph and whole-string acceptance lives in the separate private reports.
"""
import gc,hashlib,json,struct,sys,tempfile,unittest,weakref
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.assets import qualified_fonts as native
from win95lx.control_panel.theme_appearance import FONT_DEFAULT,Appearance,load_session

def synthetic_atlas():
    integer=lambda value:struct.pack('<i',value)
    font=bytearray(60);struct.pack_into('<i',font,0,-11);struct.pack_into('<i',font,16,400);font[28:33]=b'Test\0'
    metrics=bytearray(56);struct.pack_into('<4i',metrics,0,13,11,2,0)
    raw=b'W95GFA1\0'+b''.join(map(integer,(0,8,96,4,60)))+font+integer(56)+metrics+integer(4)+b'Test'+integer(95)
    for code in range(32,127):raw+=struct.pack('<7i',code,1,0,0,1,1,1)+(b'\0'if code==32 else b'\x80')
    return raw+integer(1)+integer(2)+b'AB'+integer(2)+integer(13)

class Fallback:
    def glyph(self,char):return 2,((1,1),)

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        raw=synthetic_atlas();(self.root/'F000.BIN').write_bytes(raw);self.record=dict(FONT_DEFAULT,family='Test')
        self.catalog={'schema':1,'fonts':[{'font':self.record,'file':'F000.BIN','sha256':hashlib.sha256(raw).hexdigest(),'generic_positioning_qualified':True}]}
        self.catalog_bytes=(json.dumps(self.catalog,sort_keys=True)+'\n').encode();(self.root/'catalog.json').write_bytes(self.catalog_bytes)
        self.pin=patch.object(native,'QUALIFIED_CATALOGS',frozenset((hashlib.sha256(self.catalog_bytes).hexdigest(),)));self.pin.start();self.addCleanup(self.pin.stop)
        self.fallback=Fallback();self.fonts=native.QualifiedFonts(self.root,lambda record,owner:self.fallback)
    def test_generic_native_glyphs_and_existing_unicode_fallback(self):
        font=self.fonts(self.record,self.fallback);self.assertEqual(font.glyph('A'),(1,((0,0),)));self.assertEqual(font.width('AB'),2);self.assertEqual(font.glyph('é'),self.fallback.glyph('é'));self.assertEqual(font.width('Aé'),3)
    def test_text_cache_does_not_read_files(self):
        font=self.fonts(self.record,self.fallback)
        with patch.object(Path,'open',side_effect=AssertionError('text-time file I/O')):
            self.assertIs(font,self.fonts(self.record,self.fallback));font.glyph('Z');font.width('A new arbitrary title')
    def test_native_catalog_cannot_relabel_a_font_and_self_qualify(self):
        self.catalog['fonts'][0]['font']['height']=-30;(self.root/'catalog.json').write_text(json.dumps(self.catalog))
        with self.assertRaisesRegex(ValueError,'Unqualified'):native.QualifiedFonts(self.root,lambda *args:self.fallback)
    def test_changed_binary_is_rejected_under_valid_catalog(self):
        path=self.root/'F000.BIN';path.write_bytes(path.read_bytes()[:-1]+b'X')
        with self.assertRaisesRegex(ValueError,'hash mismatch'):native.QualifiedFonts(self.root,lambda *args:self.fallback)
    def test_array_boolean_schema_and_empty_catalog_are_validation_errors(self):
        for value in ([],{'schema':True,'fonts':[{}]},{'schema':1,'fonts':[]}):
            with self.subTest(value=value):
                raw=json.dumps(value).encode();(self.root/'catalog.json').write_bytes(raw)
                # Exercise schema validation even if a bad package pin were added.
                with patch.object(native,'QUALIFIED_CATALOGS',{hashlib.sha256(raw).hexdigest()}):
                    with self.assertRaisesRegex(ValueError,'Invalid font catalog'):native.QualifiedFonts(self.root,lambda *args:self.fallback)
    def test_unknown_deeply_nested_catalog_does_not_reach_parser(self):
        (self.root/'catalog.json').write_text('['*20000+'0'+']'*20000)
        with patch.object(native.json,'loads',side_effect=AssertionError('Unqualified bytes reached JSON parser')):
            with self.assertRaisesRegex(ValueError,'Unqualified'):native.QualifiedFonts(self.root,lambda *args:self.fallback)
    def test_oversized_catalog_is_rejected_before_json_parse(self):
        (self.root/'catalog.json').write_bytes(b' '*(native.MAX_CATALOG_BYTES+1))
        with self.assertRaisesRegex(ValueError,'Oversized native font catalog'):native.QualifiedFonts(self.root,lambda *args:self.fallback)
    def test_oversized_binary_is_rejected_before_hashing(self):
        (self.root/'F000.BIN').write_bytes(b'X'*(native.MAX_ATLAS_BYTES+1))
        with self.assertRaisesRegex(ValueError,'Oversized native glyph atlas'):native.QualifiedFonts(self.root,lambda *args:self.fallback)
    def test_fallback_owner_cache_is_bounded_and_recent_entry_retained(self):
        class Owner:pass
        refs=[]
        for _ in range(native.CACHE_LIMIT+20):
            owner=Owner();refs.append(weakref.ref(owner));self.fonts(self.record,owner)
        del owner;gc.collect();self.assertEqual(len(self.fonts.cache),native.CACHE_LIMIT);self.assertEqual(sum(ref()is not None for ref in refs),native.CACHE_LIMIT)
        owner=refs[-1]();self.assertIs(self.fonts(self.record,owner),self.fonts(self.record,owner))
    def test_validation_only_font_has_clear_error_for_unmeasured_glyph(self):
        font=native.NativeASCII(next(iter(self.fonts.fonts.values())),None)
        with self.assertRaisesRegex(ValueError,'requires a live fallback'):font.glyph('é')
    def test_bad_catalog_is_reported_without_aborting_session_startup(self):
        fonts=self.root/'font-library';fonts.mkdir();(fonts/'inventory.json').write_text('[]');atlas=self.root/'theme-font-atlas';atlas.mkdir();(atlas/'catalog.json').write_text('[]');runtime=Appearance()
        self.assertEqual(load_session(self.root/'config',fonts,runtime),[('font-library','Unqualified native font catalog.')]);self.assertIsNone(runtime.font_resolver)
if __name__=='__main__':unittest.main()
