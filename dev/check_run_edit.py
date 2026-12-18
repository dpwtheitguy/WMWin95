#!/usr/bin/env python3
"""Owned XTest checks for existing Run caret semantics and cancellation."""
import argparse
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parent))
from owned_x11 import owns_display, run

ROOT = Path(__file__).resolve().parents[1]


def child(args):
    assert owns_display(os.environ.get('DISPLAY'), args.display_pid)
    sys.path.insert(0, str(args.source_root.resolve()))
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_foreign('cairo')
    from win95lx.shell.app import Shell, Gtk, Gdk
    from win95lx.shell import model
    from check_menu_seams import flush_draws
    assert Path(model.__file__).resolve().is_relative_to(args.source_root.resolve())
    shell = Shell(args.assets)
    for index in range(args.desktop_files):
        (shell.desktop_folder/f'Fixture {index}.txt').write_text('disposable')
    shell.refresh_desktop_files()
    shell.disconnect_by_func(Gtk.main_quit)
    shell.show_all()
    x = C.CDLL('libX11.so.6'); t = C.CDLL('libXtst.so.6')
    x.XOpenDisplay.argtypes = [C.c_char_p]; x.XOpenDisplay.restype = C.c_void_p
    d = x.XOpenDisplay(None); assert d
    x.XFlush.argtypes = [C.c_void_p]; x.XCloseDisplay.argtypes = [C.c_void_p]
    x.XKeysymToKeycode.argtypes = [C.c_void_p, C.c_ulong]
    t.XTestFakeKeyEvent.argtypes = [C.c_void_p, C.c_uint, C.c_int, C.c_ulong]
    t.XTestFakeMotionEvent.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_int, C.c_ulong]
    t.XTestFakeButtonEvent.argtypes = [C.c_void_p, C.c_uint, C.c_int, C.c_ulong]
    def settle():
        x.XFlush(d); flush_draws(Gtk); time.sleep(.05); flush_draws(Gtk)
    def capture(name):
        Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(), 0, 0,
            *shell.get_size()).savev(str(args.output / (name + '.png')), 'png', [], [])
    try:
        def click(action):
            hit=next(h for h in reversed(shell.hits) if h[-1]==action)
            xx,yy,w,h,_=hit
            t.XTestFakeMotionEvent(d,-1,int(xx+w/2),int(yy+min(h/2,12)),0)
            t.XTestFakeButtonEvent(d,1,True,0);t.XTestFakeButtonEvent(d,1,False,0)
            settle()
        def key(name,ctrl=False):
            control=x.XKeysymToKeycode(d,Gdk.KEY_Control_L)
            code=x.XKeysymToKeycode(d,Gdk.keyval_from_name(name))
            if ctrl:t.XTestFakeKeyEvent(d,control,True,0)
            t.XTestFakeKeyEvent(d,code,True,0);t.XTestFakeKeyEvent(d,code,False,0)
            if ctrl:t.XTestFakeKeyEvent(d,control,False,0)
            settle()
        checks=[]
        settle()
        for direction,expected in (('Left','notepaxd'),('Right','nxotepad')):
            click(('start',));click(('run',))
            assert shell.state.dialog=='run'
            for letter in 'notepad':key(letter)
            if direction=='Right':key('Home')
            key('a',ctrl=True);key(direction);key('x')
            assert shell.run_dialog.text==expected,(direction,shell.run_dialog.text)
            assert not shell.run_dialog.selected
            capture('run-selection-'+direction.lower())
            checks.append({'direction':direction,'text':shell.run_dialog.text})
            key('Escape');assert shell.state.dialog is None
        result={'viewport':args.size,'desktop_files':args.desktop_files,'checks':checks,'cancel':True,
                'source_sha256':hashlib.sha256((args.source_root/'win95lx/shell/run_dialog.py').read_bytes()).hexdigest(),
                'scope':'Owned XTest Start > Run and field keys; delayed clipboard ownership is a separate controlled callback test.'}
        (args.output / 'report.json').write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps(result))
    finally:
        shell.destroy(); x.XCloseDisplay(d); flush_draws(Gtk)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-root', type=Path, default=ROOT / 'src')
    p.add_argument('--assets', type=Path, default=ROOT / 'private/shell-assets')
    p.add_argument('--size', choices=('800x600', '1280x720'), default='800x600')
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--desktop-files', type=int, choices=(0,10), default=0)
    p.add_argument('--child', action='store_true'); p.add_argument('--display-pid', type=int)
    args = p.parse_args()
    if args.child: return child(args)
    if not args.output.resolve().is_relative_to((ROOT / 'private').resolve()):
        p.error('Store fidelity evidence under private/.')
    args.output.mkdir(parents=True, exist_ok=False)
    run(__file__, ['--source-root', str(args.source_root.resolve()),
        '--assets', str(args.assets.resolve()), '--size', args.size,
        '--output', str(args.output.resolve()), '--desktop-files',str(args.desktop_files)], args.size)


if __name__ == '__main__':
    main()
