"""Preview variant selection must not rewrite the applied desktop icon origin."""
import ast
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
import unittest

ROOT=Path(__file__).resolve().parents[1]


def refresh_icon(assets,path,palette,*,cached=None):
    tree=ast.parse((ROOT/'src/win95lx/apps/theme_previews.py').read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='ThemePreviews')
    method=next(n for n in cls.body if isinstance(n,ast.FunctionDef)and n.name=='refresh')
    loaded=[]
    class DecodeFailure(Exception):pass
    def load(value):
        loaded.append(Path(value))
        return 'decoded preview'
    env={'cairo':NS(ImageSurface=NS(create_from_png=load),Error=DecodeFailure),
         'GLib':NS(Error=DecodeFailure),
         'ClassicEdit':lambda *a,**kw:NS(select_all=lambda:None)}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[method],type_ignores=[])),
                 '<actual-visuals-refresh>','exec'),env)
    row=NS(path=path,icon=cached,reason='',field='native display text',role='computer',
           label='My Computer icon',filename='original resource')
    accessible=NS(set_name=lambda v:None,set_description=lambda v:None)
    subject=NS(stop=lambda:None,row=row,assets=assets,tab=2,
               shell=NS(display_preferences=NS(palette=palette)),play_reason='',
               area=NS(get_accessible=lambda:accessible,queue_draw=lambda:None))
    env['refresh'](subject)
    return subject,loaded


class VisualIconVariants(unittest.TestCase):
    def fixture(self,root):
        assets=root/'assets';assets.mkdir()
        rich=assets/'theme-icon-nature-32-8.png';basic=assets/'theme-icon-nature-32-4.png'
        rich.write_bytes(b'rich fixture');basic.write_bytes(b'basic fixture')
        return assets,rich,basic

    def test_256_color_preview_uses_original_16_color_variant(self):
        with TemporaryDirectory()as td:
            assets,rich,basic=self.fixture(Path(td))
            subject,loaded=refresh_icon(assets,rich,1)
            self.assertEqual(loaded,[basic]);self.assertEqual(subject.image,'decoded preview')

    def test_preview_preserves_backing_resource_and_display_text(self):
        with TemporaryDirectory()as td:
            assets,rich,basic=self.fixture(Path(td));subject,_=refresh_icon(assets,rich,1)
            self.assertEqual(subject.row.path,rich)
            self.assertEqual(subject.row.field,'native display text')
            self.assertEqual(subject.row.filename,'original resource')

    def test_other_palette_modes_keep_assigned_variant(self):
        with TemporaryDirectory()as td:
            assets,rich,basic=self.fixture(Path(td))
            for palette in (0,2,3):
                with self.subTest(palette=palette):self.assertEqual(refresh_icon(assets,rich,palette)[1],[rich])

    def test_custom_external_icon_does_not_pick_a_similarly_named_sibling(self):
        with TemporaryDirectory()as td:
            root=Path(td);assets,rich,basic=self.fixture(root);custom=root/rich.name
            custom.write_bytes(b'custom');custom.with_name(basic.name).write_bytes(b'custom sibling')
            self.assertEqual(refresh_icon(assets,custom,1)[1],[custom])

    def test_missing_basic_variant_keeps_available_assigned_file(self):
        with TemporaryDirectory()as td:
            assets,rich,basic=self.fixture(Path(td));basic.unlink()
            self.assertEqual(refresh_icon(assets,rich,1)[1],[rich])

    def test_assigned_basic_variant_is_not_replaced(self):
        with TemporaryDirectory()as td:
            assets,rich,basic=self.fixture(Path(td))
            self.assertEqual(refresh_icon(assets,basic,1)[1],[basic])

    def test_cached_stock_icon_does_not_read_a_resource_file(self):
        with TemporaryDirectory()as td:
            assets,rich,basic=self.fixture(Path(td));icon=object()
            subject,loaded=refresh_icon(assets,None,1,cached=icon)
            self.assertEqual(loaded,[]);self.assertIs(subject.image,icon)


if __name__=='__main__':unittest.main()
