#!/usr/bin/env python3
"""Build the bounded152x112 Win32 parent used by isolated saver preview QA.

Author-owned source only. Never executes Wine or a saver. The fixed20-second
watchdog/marker protocol is a test fixture, not the product preview controller.
"""
import argparse,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from stage_command_button_assets import build_harness

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--output',type=Path,required=True)
 a=p.parse_args()
 if not a.output.resolve().is_relative_to((ROOT/'private').resolve()):
  p.error('Keep compiled Win32 probe outputs under private/.')
 build_harness(a.output,(ROOT/'tools/native/saver_preview_qa_host.c').read_text())
