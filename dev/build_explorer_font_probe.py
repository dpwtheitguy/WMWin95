#!/usr/bin/env python3
"""Build the authored read-only Win95 control font API probe; never control a VM here.

Capturing still requires owned prepared references, a recovery checkpoint and
finally-restored media/framebuffer evidence. Output binaries remain private.
"""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--italic-header',action='store_true');parser.add_argument('--output',type=Path,required=True);parser.add_argument('--tool-root',type=Path,default=ROOT);a=parser.parse_args()
    a.output=a.output.resolve();a.tool_root=a.tool_root.resolve()
    if a.output.exists()or not any(a.output.is_relative_to(r/'private')for r in(ROOT,a.tool_root)):parser.error('Use a fresh private build directory.')
    sys.path.insert(0,str(ROOT/'tools'));import stage_command_button_assets as build
    build.ROOT=a.tool_root
    source=ROOT/'tools/native'/('explorer_italic_header_probe.c'if a.italic_header else'explorer_font_probe.c');raw=source.read_bytes();build.build_harness(a.output,raw.decode())
    compiled=a.output/'command-buttons.c';binary=a.output/'W95BTNS.EXE'
    assert compiled.read_bytes()==raw
    def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
    (a.output/'build-receipt.json').write_text(json.dumps({'source':str(source),'source_sha256':sha(source),'compiled_source_sha256':sha(compiled),'binary_sha256':sha(binary),'builder_sha256':sha(Path(__file__)),'cpu':'i386','no_implicit_vm_capture':True},indent=2)+'\n')

if __name__=='__main__':main()
