#!/usr/bin/env python3
"""Owned-display regression for damaged Recycle Bin and recent-document metadata."""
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
    from win95lx.explorer.trash import TrashStore
    from win95lx.recent_documents import RecentDocuments
    store=TrashStore(); store.files.mkdir(parents=True); store.info.mkdir()
    (store.files/'damaged').write_text('preserved')
    (store.info/'damaged.trashinfo').write_text('not ini')
    good=Path.home()/'Good.txt'; good.write_text('good')
    store.put(good)
    history=RecentDocuments(); history.path.parent.mkdir(parents=True,exist_ok=True)
    document=Path.home()/'Document.txt'; document.write_text('hello')
    history.path.write_text(json.dumps(['/bad\0name',str(document)]))
    shell = Shell(args.assets)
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
        def click_action(action, twice=False):
            hit=next(h for h in reversed(shell.hits) if h[-1]==action)
            xx,yy,w,h,_=hit
            t.XTestFakeMotionEvent(d,-1,int(xx+w/2),int(yy+min(h/2,12)),0)
            for _ in range(2 if twice else 1):
                t.XTestFakeButtonEvent(d,1,True,0);t.XTestFakeButtonEvent(d,1,False,0)
            settle()
        settle()
        click_action(('desktop','recycle'),twice=True)
        assert shell.state.active.kind=='recycle'
        assert len(shell.trash.entries())==1
        capture('recycle-corrupt-metadata')
        win=shell.state.active; click_action(('close',win))
        assert shell.state.active is None
        click_action(('start',))
        assert shell.state.start_open
        # Exercise production Documents catalog, then actual Escape dismisses Start.
        rows=shell.submenu_entries(2)
        assert any(row[-1]==('recent-document',str(document)) for row in rows)
        escape=x.XKeysymToKeycode(d,Gdk.KEY_Escape)
        t.XTestFakeKeyEvent(d,escape,True,0);t.XTestFakeKeyEvent(d,escape,False,0)
        settle();assert not shell.state.start_open
        capture('after-recovery-input')
        result={'viewport':args.size,
                'sources':{name:hashlib.sha256((args.source_root/name).read_bytes()).hexdigest()
                           for name in ('win95lx/explorer/trash.py','win95lx/recent_documents.py')},'recycle_open_close':True,
                'documents_catalog_survives_bad_path':True,'start_escape':True,
                'scope':'Owned XTest desktop double click, Close, Start and Escape; Documents catalog queried directly.'}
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
    p.add_argument('--child', action='store_true'); p.add_argument('--display-pid', type=int)
    args = p.parse_args()
    if args.child: return child(args)
    if not args.output.resolve().is_relative_to((ROOT / 'private').resolve()):
        p.error('Store fidelity evidence under private/.')
    args.output.mkdir(parents=True, exist_ok=False)
    run(__file__, ['--source-root', str(args.source_root.resolve()),
        '--assets', str(args.assets.resolve()), '--size', args.size,
        '--output', str(args.output.resolve())], args.size)


if __name__ == '__main__':
    main()
