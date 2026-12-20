"""Fast development PNG crop must preserve exact source RGBA pixels."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from pixels import write
spec=importlib.util.spec_from_file_location('resolution_check',ROOT/'dev/check_guest_resolutions.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
try:
    import gi
    gi.require_version('GdkPixbuf','2.0')
except (ImportError,ValueError):gi=None


@unittest.skipIf(gi is None,'Development GTK/GdkPixbuf namespace unavailable')
class ResolutionCapture(unittest.TestCase):
    def test_rgba_crop_matches_independent_lossless_decoder(self):
        pixels=[((i*17)%256,(i*31)%256,(i*59)%256,(i*23)%256)for i in range(35)]
        with tempfile.TemporaryDirectory()as td:
            path=Path(td)/'capture.png';write(path,7,5,pixels)
            for rect in ((0,0,7,5),(1,2,3,2),(6,4,1,1)):
                with self.subTest(rect=rect):
                    actual=module.capture_region(path,rect,'pixbuf')
                    self.assertEqual(actual,module.capture_region(path,rect,'python'))
                    x,y,w,h=rect;self.assertEqual(actual[2],tuple(pixels[(y+yy)*7+x+xx]for yy in range(h)for xx in range(w)))

    def test_out_of_frame_region_is_rejected_by_both_decoders(self):
        with tempfile.TemporaryDirectory()as td:
            path=Path(td)/'capture.png';write(path,3,2,[(1,2,3,255)]*6)
            for decoder in ('python','pixbuf'):
                for rect in ((-1,0,1,1),(0,-1,1,1),(2,0,2,1),(0,1,1,2)):
                    with self.subTest(decoder=decoder,rect=rect),self.assertRaises(ValueError):module.capture_region(path,rect,decoder)


if __name__=='__main__':unittest.main()
