#!/usr/bin/env python3
"""Physical close/cycle regression for distinct, deliberately identical models."""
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
        def twins(count):
            return [model.Window('computer', 'My Computer', 100, 65, 512, 461)
                    for _ in range(count)]
        assert tuple(shell.get_size()) == tuple(map(int, args.size.split('x')))
        first, second = twins(2)
        shell.state.windows = [first, second]; shell.area.queue_draw(); settle()
        capture('before-close')
        # Exact same data values; the close hit must still target the second object.
        hit = next(h for h in reversed(shell.hits) if h[-1][0] == 'close')
        assert hit[-1][1] is second
        xx, yy, w, h, _ = hit
        t.XTestFakeMotionEvent(d, -1, int(xx+w/2), int(yy+h/2), 0)
        t.XTestFakeButtonEvent(d, 1, True, 0); t.XTestFakeButtonEvent(d, 1, False, 0)
        settle(); capture('after-close')
        assert len(shell.state.windows) == 1 and shell.state.windows[0] is first
        first, second, third = twins(3)
        shell.state.windows = [first, second, third]; shell.area.queue_draw(); settle()
        alt = x.XKeysymToKeycode(d, Gdk.KEY_Alt_L)
        tab = x.XKeysymToKeycode(d, Gdk.KEY_Tab)
        for code, down in ((alt, True), (tab, True), (tab, False), (alt, False)):
            t.XTestFakeKeyEvent(d, code, down, 0)
        settle(); capture('after-cycle')
        assert shell.state.active is second
        assert [id(w) for w in shell.state.windows] == [id(first), id(third), id(second)]
        result = {'viewport': args.size, 'physical_close_correct_identity': True,
            'physical_cycle_preserves_all_identities': True,
            'model_sha256': hashlib.sha256(Path(model.__file__).read_bytes()).hexdigest(),
            'scope': 'Disposable identical models; tests object ownership, not ordinary duplicate-window entry or new native artwork.'}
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
