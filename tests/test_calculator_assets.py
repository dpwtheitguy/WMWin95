import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'src')]
from stage_calculator_assets import stage
from win95lx.assets.bitmap import BitmapFont


class CalculatorFontTests(unittest.TestCase):
    def test_private_font_boundary(self):
        with self.assertRaises(ValueError):stage('/tmp/win95lx-do-not-export-font')

    @unittest.skipUnless((ROOT/'private/cabsets/windows95/vgasys.fon').is_file(),
                         'Requires authorized private original System font')
    def test_original_key_glyphs_match_independent_native_ink_counts(self):
        # Counts measured from original Calculator key labels, rather than
        # copied from the font resource selection/conversion implementation.
        with TemporaryDirectory(dir=ROOT/'private')as directory:
            rows=stage(directory);font=BitmapFont((Path(directory)/rows[0]['output']).read_bytes())
            for text,count in (('Back',133),('MC',94),('sqrt',97),('7',24)):
                with self.subTest(text=text):
                    self.assertEqual(sum(len(font.glyph(char)[1])for char in text),count)
