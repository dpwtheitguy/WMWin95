#!/usr/bin/env python3
"""Check the filesystem Edit menu using a disposable drive and an owned X11 shell."""
import argparse
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import sys
import time
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'dev'), str(ROOT / 'tools')]
from candidate_scope import inventory
from owned_x11 import owns_display, run

SPEC = ROOT / 'config/explorer-edit-menu-reference.json'
STATES = ('empty-AltE', 'empty-Down', 'empty-Up', 'empty-mouse-open',
          'empty-mouse-hover-Undo', 'empty-mouse-click-disabled-Undo',
          'notepad-selected-AltE', 'notepad-selected-Down', 'notepad-selected-Up',
          'empty-disabled-Undo-Enter', 'empty-disabled-Cut-mnemonic',
          'empty-enabled-SelectAll-mnemonic', 'SelectAll-warning-Cancelled')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(file, record):
    file.write_text(json.dumps(record, indent=2) + '\n')


def read_pin(pin):
    path = ROOT / pin['path']
    assert sha(path) == pin['sha256'], path
    return json.loads(path.read_text())


def references():
    conf = json.loads(SPEC.read_text())
    assert conf['schema'] == 1 and set(conf['profiles']) == {'classic', 'ie4', 'plus'}
    proof = read_pin(conf['provenance'])
    assert proof['reproducible_build_equal']
    assert proof['binary_sha256'] == proof['rebuild_binary_sha256']
    manifest = read_pin(conf['manifest'])
    assert len(manifest['states']) == 39
    refs = {}
    for profile, spec in conf['profiles'].items():
        receipt = read_pin(spec['receipt'])
        assert receipt['profile'] == profile and receipt['states'] == list(range(13))
        assert read_pin(spec['restore'])['different_pixels'] == 0
        assert receipt['source_sha256'] == proof['actual_source_sha256']
        folder = (ROOT / spec['receipt']['path']).parent
        states = [s for s in manifest['states'] if s['profile'] == profile]
        assert tuple(s['label'] for s in states) == STATES
        for i, state in enumerate(states):
            # Capture-machine paths are not portable.
            # Derive the portable path from the pinned profile and state number.
            path = folder / ('state-%02d.json' % i)
            png = path.with_suffix('.png')
            assert sha(path) == state['json_sha256'] and sha(png) == state['png_sha256']
            assert all(state[k] == v for k, v in json.loads(path.read_text()).items())
            assert (state['dpi'], state['depth'], state['locale']) == (96, 8, 1033)
            if i < 9:
                assert state['owner_class'] == 'CabinetWClass' and state['owner'] == state['foreground']
                assert state['focus_class'] in ('SysListView32', 'SHELLDLL_DefView')
                assert state['popup'] and state['popup_rect'][2:] == [156, 143]
                assert state['selected_count'] == int(i >= 6)
                if i >= 6:
                    assert state['selected_identity_properties_caption'] == 'Notepad Properties'
                for key in ('view_style_low2', 'swap_buttons', 'explorer_file_version', 'shell32_file_version'):
                    assert state[key] == spec[key]
                anchor = [state['popup_rect'][j] - state['owner_rect'][j] for j in range(2)]
                assert anchor == spec['anchor']
                refs[profile, i] = (png, state['popup_rect'], anchor, state['png_sha256'])
            elif i in (9, 10):
                assert not state['popup'] and not state['selected_count'] and state['foreground'] == state['owner']
    return sha(SPEC), refs


class Cursor(C.Structure):
    _fields_ = [('x', C.c_short), ('y', C.c_short), ('w', C.c_ushort), ('h', C.c_ushort),
                ('hx', C.c_ushort), ('hy', C.c_ushort), ('serial', C.c_ulong),
                ('pixels', C.POINTER(C.c_ulong))]


def exercise(src, output, size, pid):
    if not owns_display(os.environ.get('DISPLAY'), pid):
        raise RuntimeError('Expected a dedicated Xvfb child of the test runner.')
    assert Path.home().parent.name.startswith('win95lx-owned-x11-')
    before = inventory(src)
    config_hash, refs = references()
    sys.path.insert(0, str(src))
    import gi
    gi.__path__.append(str(ROOT / 'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'))
    gi.require_version('Gtk', '3.0')
    gi.require_foreign('cairo')
    from gi.repository import Gtk, Gdk, GdkPixbuf
    from win95lx.shell.app import Shell
    from win95lx.explorer.namespace import read_shortcut

    frames = output.with_name(output.name + '.frames')
    frames.mkdir(exist_ok=False)
    shell = Shell(ROOT / 'private/shell-assets')
    shell.disconnect_by_func(Gtk.main_quit)
    shell.show_all()
    errors = []

    def hook(*info):
        errors.append(str(info[1]))
        sys.__excepthook__(*info)

    sys.excepthook = hook

    x = C.CDLL('libX11.so.6')
    t = C.CDLL('libXtst.so.6')
    ptr, i, u, ul = (C.c_void_p, C.c_int, C.c_uint, C.c_ulong)

    def fn(lib, name, result, *args):
        f = getattr(lib, name)
        f.restype = result
        f.argtypes = args
        return f

    d = fn(x, 'XOpenDisplay', ptr, C.c_char_p)(None)
    assert d
    sync = fn(x, 'XSync', i, ptr, i)
    close = fn(x, 'XCloseDisplay', i, ptr)
    keycode = fn(x, 'XKeysymToKeycode', C.c_ubyte, ptr, ul)
    keyevent = fn(t, 'XTestFakeKeyEvent', i, ptr, u, i, ul)
    motion = fn(t, 'XTestFakeMotionEvent', i, ptr, i, i, i, ul)
    button = fn(t, 'XTestFakeButtonEvent', i, ptr, u, i, ul)
    getfocus = fn(x, 'XGetInputFocus', i, ptr, C.POINTER(ul), C.POINTER(i))

    def focus():
        win = ul()
        revert = i()
        getfocus(d, C.byref(win), C.byref(revert))
        return win.value

    def wait(dt=0.09):
        sync(d, 0)
        end = time.monotonic() + dt
        while time.monotonic() < end:
            while Gtk.events_pending():
                Gtk.main_iteration_do(False)
            time.sleep(0.002)
        assert not errors, errors
        Gdk.Display.get_default().sync()

    def chord(*names, delay=0.08):
        codes = [keycode(d, Gdk.keyval_from_name(name)) for name in names]
        assert all(codes)
        for down, keys in ((1, codes), (0, reversed(codes))):
            for code in keys:
                assert keyevent(d, code, down, 0)
        if delay:
            wait(delay)

    def at(xx, yy, delay=0.08):
        assert motion(d, -1, int(xx), int(yy), 0)
        if delay:
            wait(delay)

    def press(down, delay=0.08):
        assert button(d, 1, down, 0)
        if delay:
            wait(delay)

    def click(xx, yy):
        at(xx, yy, 0)
        press(1, 0)
        press(0, 0.09)

    def locate(test):
        return next((h for h in reversed(shell.hits) if test(h[4])))

    def center(hit):
        xx, yy, w, h, _ = hit
        return (int(xx + w // 2), int(yy + min(h // 2, 12)))

    def double(test):
        pos = center(locate(test))
        click(*pos)
        click(*pos)
        wait(0.09)

    def pixel_buffer(path):
        pix = GdkPixbuf.Pixbuf.new_from_file(str(path))
        assert pix.get_n_channels() == 3
        return (pix.get_width(), pix.get_height(), pix.get_rowstride(), pix.get_pixels())

    def screenshot(name, box):
        pix = Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(), *box)
        path = frames / (name + '.png')
        assert pix.savev(str(path), 'png', [], [])
        return path

    def nav():
        wait(0.18)
        assert (shell.width, shell.height) == tuple(map(int, size.split('x')))
        double(lambda action: action == ('desktop', 'computer'))
        model = shell.state.active
        assert model.kind == 'computer'
        double(lambda action: action[0] == 'item' and action[3] == '(C:)')
        assert model is shell.state.active and model.kind == 'drive'
        browser = shell.browser_for(model)
        assert browser.view.root.is_relative_to(Path.home())
        at(shell.width - 20, shell.height - 64)
        return (model, browser)

    def label():
        return shell.popup[2][1] if shell.popup else None

    def heading(name):
        return locate(lambda act: act[0] == 'window-menu' and act[1] is model and (act[2] == name))

    def keyopen():
        chord('Alt_L', 'e')
        assert label() == 'Edit'

    def esc():
        chord('Escape')
        assert not shell.popup and focus() == shell.get_window().get_xid()

    def mouseopen():
        wait(0.27)
        click(*center(heading('Edit')))
        assert label() == 'Edit'

    def select(name):
        click(*center(locate(lambda ac: ac[0] == 'item' and ac[1] is model and (ac[3] == name))))
        assert browser.selection == {name}, browser.selection

    def trigger(dx, dy):
        at(ox + dx, oy + dy)
        press(1)
        press(0)

    def drag(dx, dy, queued=False, escape=False):
        wait(0.28)
        at(*center(heading('Edit')))
        press(1, 0 if queued else 0.075)
        if not queued:
            assert shell.menu_pointer_down and label() == 'Edit'
        at(ox + dx, oy + dy, 0 if queued else 0.08)
        if escape:
            chord('Escape')
        press(0, 0.11)


    cursor = fn(C.CDLL('libXfixes.so.3'), 'XFixesGetCursorImage', C.POINTER(Cursor), ptr)
    free = fn(x, 'XFree', i, ptr)

    def cursor_plane(requested):
        """Read the actual pointer plane omitted by GDK root-window capture."""
        image = cursor(d)
        assert image
        try:
            v = image.contents
            assert (v.x, v.y) == requested
            values = [int(v.pixels[k]) & 0xffffffff for k in range(v.w * v.h)]
            assert all(n >> 24 in (0, 255) for n in values)
            return {(v.x - v.hx + j % v.w, v.y - v.hy + j // v.w): (n & 0xffffff).to_bytes(3, 'big')
                    for j, n in enumerate(values) if n >> 24}
        finally:
            free(image)

    def snap(stage, point=None):
        assert label() == 'Edit'
        hit = next(h[:4] for h in shell.hits[shell.popup_hit_start:] if h[4][0] == 'dismiss')
        x0, y0, w, h = hit
        assert (x0, y0) == shell.popup[:2] and (w, h) == (156, 143)
        delta = [x0 - model.x, y0 - model.y]
        assert delta == [47, 45]
        assert len(browser.selection) == int(stage >= 6) and not shell.file_clipboard.sources
        pic = screenshot('%02d' % stage, hit)
        plane = cursor_plane(point) if point else {}
        controls = [(x - x0, y - y0, width, height, ac[2])
                    for x, y, width, height, ac in shell.hits[shell.popup_hit_start:] if ac[0] == 'drive-edit']
        targets = ([(3, 29, 150, 17, 'cut'), (3, 46, 150, 17, 'copy')] if stage >= 6 else [])
        assert controls == targets + [(3, 106, 150, 17, 'select-all'), (3, 123, 150, 17, 'invert')]
        _, _, stride, actual = pixel_buffer(pic)
        for profile in ('classic', 'ie4', 'plus'):
            ref, (rx, ry, rw, rh), anchor, ref_hash = refs[profile, stage]
            width, height, step, expected = pixel_buffer(ref)
            assert (rw, rh) == (w, h) and rx + w <= width and ry + h <= height
            raw = visible = 0
            for yy in range(h):
                for xx in range(w):
                    ai = yy * stride + xx * 3
                    ri = (yy + ry) * step + (xx + rx) * 3
                    value, target = actual[ai:ai + 3], expected[ri:ri + 3]
                    raw += value != target
                    visible += plane.get((x0 + xx, y0 + yy), value) != target
            report['comparisons'].append(dict(label=STATES[stage], profile=profile, frame=pic.name,
                frame_sha256=sha(pic), reference_sha256=ref_hash, raw_pixels=raw, pixels=visible,
                anchor=delta, native_anchor=anchor, server_cursor_point=point))
            # Current shell uses IE4 chrome and arrow. Retain the Classic mismatches explicitly.
            if profile != 'classic':
                assert delta == anchor
            if profile != 'classic' or point is None:
                assert visible == 0, (profile, stage, visible)

    def calls():
        return [call.args[1] for call in shell.drive_edit.call_args_list]

    def check(name, ok, **more):
        report['checks'].append(dict(name=name, passed=bool(ok), popup=label(),
            highlight=shell.drive_menu_highlight, held=shell.menu_pointer_down,
            selection=sorted(browser.selection), commands=calls(), **more))
        assert ok, name

    def clipboard_names():
        return [s.name for s in shell.file_clipboard.sources]

    def cleaned():
        return (not shell.popup and shell.drive_menu_highlight is None and not shell.menu_pointer_down
                and shell.popup_hover_action is None and not any(h[4][0] == 'drive-edit' for h in shell.hits)
                and focus() == owner)

    def pointer_cases():
        mouseopen()
        for name in ('File', 'Edit', 'View', 'Edit'):
            at(*center(heading(name)))
            check('Hover heading ' + name, label() == name and not calls() and focus() == owner)
        # Local hit contract. These individual bevel points have no native input trace.
        for dx, dy, expected in ((0, 110, None), (2, 110, None), (3, 110, 'select-all'),
                (152, 110, 'select-all'), (153, 110, None), (154, 110, None), (155, 110, None),
                (80, 105, None), (80, 106, 'select-all'), (80, 122, 'select-all'),
                (80, 123, 'invert'), (80, 139, 'invert'), (80, 140, None), (80, 29, 'cut'),
                (80, 45, 'cut'), (80, 46, 'copy'), (80, 62, 'copy'), (80, 63, 'paste'),
                (80, 80, 'paste-shortcut'), (80, 97, None)):
            at(ox + dx, oy + dy)
            check('Hover %s,%s' % (dx, dy), shell.drive_menu_highlight == expected)
        for dx in (2, 153, 154):
            trigger(dx, 110)
            check('Bevel release ' + str(dx), label() == 'Edit' and not calls() and not browser.selection)
        esc()
        drag(80, 10)
        check('Disabled release stays open', label() == 'Edit' and not calls() and not shell.menu_pointer_down)
        esc()
        drag(80, 110, escape=True)
        check('Escape during drag', cleaned() and not calls())
        drag(80, 110)
        check('Held Select All runs once', cleaned() and calls() == ['select-all'] and browser.selection == names)
        drag(80, 131, queued=True)
        check('Queued Invert runs once', cleaned() and calls() == ['select-all', 'invert'] and not browser.selection)


    def openfolder(name):
        nonlocal browser
        # Separate repeated double clicks on the same icon after navigation.
        wait(0.65)
        double(lambda ac: ac[0] == 'item' and ac[1] is model and (ac[3] == name))
        browser = shell.browser_for(model)
        assert browser.view.resolve(browser.directory) == root / name, (browser.directory, browser.entries, browser.selection)

    def back():
        nonlocal browser
        chord('BackSpace')
        browser = shell.browser_for(model)
        assert browser.view.resolve(browser.directory) == root

    def route(key, expected=None, pre=(), queued=False):
        prev = calls()
        chord('Alt_L', 'e', delay=0 if queued else 0.087)
        if not queued:
            assert label() == 'Edit'
        for direction in pre:
            chord(direction, delay=0 if queued else 0.075)
        chord(*((key,) if isinstance(key, str) else key), delay=0.13)
        name = f'Edit {pre} {key} dispatch={expected}' + (' (queued)' if queued else '')
        check(name, cleaned() and calls() == prev + ([expected] if expected else []))

    def ledger():
        return {str(f.relative_to(root)): sha(f) for f in sorted(root.rglob('*')) if f.is_file()}


    # The inert .EXE is only an identity for one selected item.
    root = Path.home() / 'Win95LXDrive'
    root.mkdir(exist_ok=True)
    (root / 'empty').mkdir()
    (root / 'NOTEPAD.EXE').write_bytes(b'Inert selection fixture.\n')
    (root / 'sample.txt').write_text('Second fixture.\n')
    shell.drive_edit = Mock(wraps=shell.drive_edit)
    report = dict(source=str(src), size=size, config_sha256=config_hash, checks=[], comparisons=[])

    try:
        model, browser = nav()
        owner = shell.get_window().get_xid()
        assert not browser.selection and not shell.file_clipboard.sources
        names = {key for key, _ in browser.entries}
        origin = ledger()
        report['initial_files'] = origin
        keyopen()
        ox, oy = shell.popup[:2]
        snap(0)
        chord('Down')
        snap(1)
        chord('Up')
        snap(2)
        esc()
        click(ox + 10, oy - 9)
        snap(3, (ox + 10, oy - 9))
        at(ox + 12, oy + 10)
        snap(4, (ox + 12, oy + 10))
        press(1)
        press(0)
        snap(5, (ox + 12, oy + 10))
        check('Click disabled Undo retains popup and focus',
              label() == 'Edit' and (not calls()) and (shell.drive_menu_highlight == 'undo')
              and (not shell.menu_pointer_down) and (focus() == owner))
        esc()
        pointer_cases()
        select('NOTEPAD.EXE')
        at(shell.width - 20, shell.height - 64)
        keyopen()
        snap(6)
        chord('Down')
        snap(7)
        chord('Up')
        snap(8)
        esc()
        route('i', 'invert')
        route('a', 'select-all')
        check('A selects every ordinary item', browser.selection == names)
        route('i', 'invert')
        check('I returns selection to empty', not browser.selection)
        route('Return')
        route('KP_Enter', pre=('Down',))
        for k in ['u', 't', 'c', 'p', 's']:
            route(k)
        route('t', queued=True)
        check('Disabled routes untouched',
              not browser.selection and (not shell.file_clipboard.sources) and (ledger() == origin))
        keyopen()
        for key in ('n', 'x', 'q', 'h'):
            prev = calls()
            chord(key)
            check('Unknown letter ' + key + ' retains menu without typeahead or dispatch',
                  label() == 'Edit' and shell.drive_menu_highlight == 'undo' and (not browser.selection)
                  and (calls() == prev) and (not shell.file_clipboard.sources) and (focus() == owner))
        esc()
        check('Esc purges popup rows', cleaned())
        route(('Shift_L', 'a'), 'select-all', queued=True)
        check('Uppercase queued A reaches every item', browser.selection == names)
        route('i', 'invert', queued=True)
        select('sample.txt')
        prev = calls()
        keyopen()
        for k in ('Down', 'Down', 'Escape'):
            chord(k)
        check('Cancel before Copy leaves files and clipboard unchanged',
              cleaned() and browser.selection == {'sample.txt'} and (calls() == prev)
              and (not shell.file_clipboard.sources) and (ledger() == origin))
        route('Return', 'copy', pre=('Down', 'Down'), queued=True)
        check('Queued Alt E Down Down Return copies exact source',
              not shell.file_clipboard.move and clipboard_names() == ['sample.txt'])
        route('c', 'copy')
        check('C puts one copy source on internal clipboard',
              not shell.file_clipboard.move and clipboard_names() == ['sample.txt']
              and (ledger() == origin))
        openfolder('empty')
        assert not browser.entries
        route('a')
        route('i')
        check('A and I unavailable in empty directory', not browser.selection and ledger() == origin)
        route('p', 'paste', queued=True)
        source = root / 'sample.txt'
        destination = root / 'empty' / 'sample.txt'
        check('P produces independent original and copy bytes',
              source.read_bytes() == destination.read_bytes() == b'Second fixture.\n'
              and (not source.samefile(destination)) and (len(shell.file_clipboard.sources) == 1)
              and ('sample.txt' in dict(browser.entries)))
        route('s', 'paste-shortcut')
        shortcut = root / 'empty' / 'Shortcut to sample.txt.desktop'
        link = read_shortcut(shortcut)
        check('S writes a link to the original file',
              link is not None and link.kind == 'path' and (link.target == str(source))
              and (shortcut.name in dict(browser.entries)), link=shortcut.read_text())
        report['copy_link_files'] = ledger()
        back()
        select('NOTEPAD.EXE')
        route('t', 'cut')
        check('T arms Cut without moving anything',
              shell.file_clipboard.move and clipboard_names() == ['NOTEPAD.EXE']
              and (ledger() == report['copy_link_files']))
        openfolder('empty')
        route('p', 'paste')
        target = root / 'empty' / 'NOTEPAD.EXE'
        check('P after T moves one file and clears move sources',
              not (root / 'NOTEPAD.EXE').exists() and sha(target) == origin['NOTEPAD.EXE']
              and (not shell.file_clipboard.sources) and (target.name in dict(browser.entries)))
        back()
        openfolder('empty')
        check('Reopened directory preserves all three entries and bytes',
              set(dict(browser.entries)) == {'sample.txt', shortcut.name, 'NOTEPAD.EXE'}
              and sha(target) == origin['NOTEPAD.EXE'] and (sha(destination) == origin['sample.txt'])
              and (read_shortcut(shortcut) == link))
        report['final_files'] = ledger()
        assert len(report['comparisons']) == 27
        report['completed'] = True

    finally:
        try:
            press(0)
            shell.destroy()
            wait()
        finally:
            close(d)
            modules = {k: str(Path(m.__file__).resolve()) for k, m in list(sys.modules.items())
                       if k.startswith('win95lx.') and getattr(m, '__file__', None)}
            after = inventory(src)
            pinned = before == after and all(Path(f).relative_to(src).as_posix() in before for f in modules.values())
            report.update(imports=modules, errors=errors, unchanged=pinned)
            dump(Path(str(output) + '.source.json'), before)
            report['passed'] = bool(report.get('completed') and not errors and pinned
                                    and (config_hash, refs) == references())
            dump(output, report)
    assert report['passed']
    print('PASS filesystem Edit input, file effects and scoped native popup comparisons')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'src')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--size', choices=('800x600', '1280x720'), default='800x600')
    parser.add_argument('--child', action='store_true')
    parser.add_argument('--display-pid', type=int)
    args = parser.parse_args()
    output = args.output.absolute()
    src = args.source.resolve()
    files = [output, Path(str(output) + '.source.json'), Path(str(output) + '.frames')]
    if not __debug__ or output.resolve().is_relative_to(src) or any(p.exists() or p.is_symlink() for p in files):
        parser.error('Use assertions and a fresh receipt outside the tested source.')
    if not args.child:
        output.parent.mkdir(parents=True, exist_ok=True)
        run(__file__, sys.argv[1:], size=args.size, timeout=95)
    else:
        exercise(src, output, args.size, args.display_pid)
