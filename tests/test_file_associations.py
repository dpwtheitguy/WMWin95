import tempfile,unittest
from pathlib import Path
from win95lx.shell.file_associations import file_icon,path_icon,icon_paths
from win95lx.explorer.namespace import write_shortcut,Shortcut
class AssociationTests(unittest.TestCase):
 def test_deb_case_and_other_types(self):
  for name,icon in [('Hello.deb','setup-package'),('VIM.DEB','setup-package'),('a.txt',152),('a.rtf','wordpad'),('a.bin',1)]:self.assertEqual(file_icon(name),icon)
 def test_namespace_shortcut_uses_drive_and_arrow(self):
  with tempfile.TemporaryDirectory()as d:
   link=write_shortcut(d,'C',Shortcut('namespace','drive'));self.assertEqual(path_icon(link),(9,True))
 def test_package_shortcut_and_folder(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);package=root/'Hello.deb';package.touch();link=write_shortcut(root,'Hello',Shortcut('path',str(package)))
   self.assertEqual(path_icon(link),('setup-package',True));self.assertEqual(path_icon(root),(4,False))
 def test_invalid_shortcut_has_arrow_and_generic_document(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'bad.desktop';p.write_text('not a shortcut');self.assertEqual(path_icon(p),(1,True))
 def test_small_native_asset_preferred(self):
  self.assertEqual(icon_paths('/assets','setup-package')[0],Path('/assets/setup-package-16.png'))
