import importlib.util
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('band_probe_builder',ROOT/'dev/build_explorer_band_probe.py')
builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)

class NativeProbeTests(unittest.TestCase):
    def test_authored_probe_uses_safe_queries(self):
        builder.validate_source((ROOT/'tools/native/explorer_band_probe.c').read_bytes())

    def test_rejected_crashing_native_query_is_caught_before_build(self):
        with self.assertRaisesRegex(ValueError,'remote control pointer'):
            builder.validate_source(b'SendMessageA(w,RB_GETBANDINFOA,i,(LPARAM)&band);')

    def test_other_unmarshalled_pointer_queries_are_rejected(self):
        for message in (b'RB_GETRECT',b'RB_GETBANDBORDERS',b'TB_GETITEMRECT',b'TB_GETBUTTONINFOA',b'TB_GETBUTTONINFOW',b'RB_GETBANDINFOW'):
            with self.subTest(message=message),self.assertRaises(ValueError):
                builder.validate_source(b'SendMessageA(w,'+message+b',i,(LPARAM)&r);')

    def test_scalar_and_system_font_queries_remain_supported(self):
        builder.validate_source(b'SendMessageA(w,RB_GETBARHEIGHT,0,0);SendMessageA(w,TB_GETBUTTONSIZE,0,0);SendMessageA(w,WM_GETFONT,0,0);')

if __name__=='__main__':unittest.main()
