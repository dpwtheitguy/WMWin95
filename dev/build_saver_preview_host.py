#!/usr/bin/env python3
"""Build authored Wine preview parent; never execute a saver or install anything."""
import argparse,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from stage_command_button_assets import build_harness
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if not a.output.resolve().is_relative_to((ROOT/'private').resolve()):p.error('Keep Win32 build outputs under private/.')
 build_harness(a.output,(ROOT/'tools/native/saver_preview_host.c').read_text())
