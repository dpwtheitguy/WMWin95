"""Classic shell geometry measured from shell32 4.0.1111, separate from IE4."""
from pathlib import Path
from types import SimpleNamespace
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.shell.menu_layout import classic_explorer_menubar
from win95lx.shell.explorer_chrome import pane_y
from win95lx.shell.explorer_layout import IE4Metrics

class Font:
    widths={'File':16,'Edit':18,'View':23,'Help':22}
    def width(self,text):return self.widths[text]

class ClassicExplorerLayout(unittest.TestCase):
    def test_native_label_origins_and_contiguous_hit_rectangles(self):
        rows=list(classic_explorer_menubar(Font()))
        self.assertEqual([r[1]for r in rows],[10,38,68,103])
        self.assertEqual([r[2:]for r in rows],[(4,28),(32,30),(62,35),(97,34)])
        for row,next_row in zip(rows,rows[1:]):self.assertEqual(row[2]+row[3],next_row[2])
    def test_themed_font_advances_drive_labels_and_hit_targets_together(self):
        class Wide(Font):
            def width(self,text):return super().width(text)*2
        rows=list(classic_explorer_menubar(Wide()))
        self.assertEqual([r[1]for r in rows],[10,54,102,160])
        self.assertEqual(rows[1][2],rows[0][2]+rows[0][3])
    def test_classic_content_band_does_not_keep_ie4_padding(self):
        self.assertEqual(pane_y(SimpleNamespace(ie4=False)),44)
        self.assertEqual(pane_y(SimpleNamespace(ie4=True)),54)
    def test_namespace_classic_menu_matches_folder_band(self):
        bands=IE4Metrics().layout(88,88,340,294,toolbar=False,address_bar=False,classic=True)
        self.assertEqual(bands.menu,(92,110,332,20))
        self.assertEqual(bands.interior[:2],(94,132))
    def test_ie4_band_remains_separate(self):
        bands=IE4Metrics().layout(88,88,340,294,toolbar=False,address_bar=False)
        self.assertEqual(bands.menu,(92,110,332,24))
        self.assertEqual(bands.interior[:2],(94,136))
