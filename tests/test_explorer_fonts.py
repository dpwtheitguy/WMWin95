import copy,sys,unittest
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.theme_appearance import DEFAULTS
from win95lx.shell.explorer_fonts import prepare
from win95lx.shell.window_caption import CaptionMetrics

class Font:
    height=13
    def __init__(self,record=None):self.record=record;self.warmed=[]
    def glyph(self,char):self.warmed.append(char);return 3,((0,0),)
    def width(self,text):return len(text)*3

class ExplorerFontsTests(unittest.TestCase):
    def runtime(self):return NS(values=copy.deepcopy(DEFAULTS),font_resolver=lambda r,f:Font(dict(r)))
    def test_defaults_share_fallback_and_prepare_printable_ascii(self):
        runtime=self.runtime();fallback=Font();before=copy.deepcopy(runtime.values)
        fonts=prepare(runtime,fallback)
        self.assertIs(fonts.header,fallback);self.assertIs(fonts.menu,fallback)
        self.assertEqual(set(fallback.warmed),set(map(chr,range(32,127))))
        self.assertEqual(runtime.values,before)
    def test_header_normalizes_only_weight_and_preserves_caption_style(self):
        runtime=self.runtime();runtime.values['fonts']['caption'].update(family='Test',height=-16,weight=700,italic=True,underline=True)
        fonts=prepare(runtime,Font());record=fonts.header.record
        self.assertEqual(record['weight'],400);self.assertTrue(record['italic']);self.assertTrue(record['underline']);self.assertEqual(record['height'],-16)
        self.assertEqual(runtime.values['fonts']['caption']['weight'],700)
    def test_menu_toolbar_entry_and_status_have_distinct_owners(self):
        runtime=self.runtime()
        for role,name in [('menu','Menu face'),('icon','Icon face'),('status','Status face')]:runtime.values['fonts'][role]['family']=name
        fonts=prepare(runtime,Font())
        self.assertEqual(fonts.menu.record['family'],'Menu face');self.assertEqual(fonts.status.record['family'],'Status face')
        self.assertEqual(fonts.toolbar.record['family'],'Icon face');self.assertIs(fonts.toolbar,fonts.address)
    def test_failed_resolution_leaves_existing_set_and_settings_untouched(self):
        runtime=self.runtime();old=prepare(runtime,Font());runtime.values['fonts']['icon']['family']='Missing'
        before=copy.deepcopy(runtime.values)
        def resolve(record,fallback):raise ValueError('missing')
        runtime.font_resolver=resolve
        with self.assertRaises(ValueError):prepare(runtime,Font())
        self.assertEqual(runtime.values,before);self.assertEqual(old.toolbar.height,13)
    def test_records_cannot_be_mutated_after_preparation(self):
        fonts=prepare(self.runtime(),Font())
        with self.assertRaises(TypeError):fonts.records['menu']['height']=-30
        with self.assertRaises(TypeError):fonts.records['other']={}
    def test_stock_and_large_font_toolbar_plans(self):
        fonts=prepare(self.runtime(),Font())
        for height,longest,expected in [(13,47,(54,40)),(14,49,(56,41)),(17,51,(58,44))]:
            fonts.toolbar.height=height
            fonts.toolbar.width=lambda text:longest if text=='Properties' else len(text)*3
            self.assertEqual(fonts.toolbar_size(),expected)

    def test_sports_wrap_shrinks_button_to_longest_complete_line(self):
        fonts=prepare(self.runtime(),Font());fonts.toolbar.height=12
        fonts.toolbar.width=lambda text:len(text)*7
        self.assertEqual(fonts.toolbar_size(),(70,51))
        self.assertNotEqual(fonts.toolbar_size(),(76,51))

    def test_nature_proportional_wrap_reaches_sixty_nine_pixel_boundary(self):
        fonts=prepare(self.runtime(),Font());fonts.toolbar.height=14
        advances={'P':9,'r':8,'o':10,'p':8,'e':8,'t':7,'i':3,'s':8}
        fonts.toolbar.width=lambda text:sum(advances.get(c,7)for c in text)
        self.assertEqual(fonts.toolbar_size(),(76,55))

    def test_unqualified_more_than_two_rows_is_explicit(self):
        fonts=prepare(self.runtime(),Font());fonts.toolbar.width=lambda text:len(text)*60
        with self.assertRaisesRegex(ValueError,'qualified wrapping range'):fonts.toolbar_size()

    def test_layout_uses_prepared_cells_and_explicit_button_geometry(self):
        fonts=prepare(self.runtime(),Font());metrics=fonts.metrics(CaptionMetrics(),toolbar_button_height=55)
        self.assertEqual(metrics.toolbar_button_height,55)
        with self.assertRaises(TypeError):fonts.metrics(CaptionMetrics())

if __name__=='__main__':unittest.main()
