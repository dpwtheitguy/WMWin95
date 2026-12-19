#!/usr/bin/env python3
"""Exercise Explorer file drags on owned X11. No native keyboard parity inference."""
import argparse
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'dev'), str(ROOT / 'tools')]
from candidate_scope import inventory
from owned_x11 import owns_display, run


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def imports(source, pin, modules):
    result = {}
    for name, module in tuple(modules.items()):
        if name == 'win95lx' or name.startswith('win95lx.'):
            if getattr(module, '__file__', None):
                path = Path(module.__file__).resolve()
                key = path.relative_to(source).as_posix()
                if key not in pin or digest(path) != pin[key]['sha256']:
                    raise ValueError(f'Unexpected module {name} at {path}')
            else:
                locations = [Path(p).resolve() for p in module.__path__]
                if locations != [source.joinpath(*name.split('.'))]:
                    raise ValueError(f'Unpinned namespace {name}')
                key = locations[0].relative_to(source).as_posix() + '/'
            result[name] = key
    return result


def expected_move(files, selected, folder, copy):
    result = dict(files)
    for key in selected:
        target = (folder / Path(key).name).as_posix()
        if target in result:
            raise ValueError(f'Fixture collision at {target}')
        result[target] = files[key]
        if not copy:
            del result[key]
    return result


def exercise(source, output, size, pid):
    if not owns_display(os.environ.get('DISPLAY'), pid):
        raise RuntimeError('An isolated Xvfb owned by this check is required')
    home = Path.home()
    assert home.name == 'HOME' and home.parent.name.startswith('win95lx-owned-x11-')
    before = inventory(source)
    sys.path.insert(0, str(source))
    import gi
    gi.__path__.append(str(ROOT / 'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'))
    gi.require_version('Gtk', '3.0')
    gi.require_version('Gdk', '3.0')
    gi.require_foreign('cairo')
    from gi.repository import Gdk, GLib, Gtk
    from win95lx.shell.app import Shell

    errors, cases = [], []
    report = dict(source=str(source), size=size, driver=digest(Path(__file__)), cases=cases,
                  errors=errors, passed=False)
    frames = Path(str(output) + '.frames')
    frames.mkdir()

    def hook(*info):
        errors.append(str(info[1]))
        sys.__excepthook__(*info)

    sys.excepthook = hook
    shell = Shell(ROOT / 'private/shell-assets')
    shell.disconnect_by_func(Gtk.main_quit)
    shell.show_all()
    paints = []

    def painted(*_):
        paints.append(time.monotonic())
        return False

    shell.area.connect('draw', painted)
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
    def wait(dt=0.065):
        sync(d, 0)
        end = time.monotonic() + dt
        while time.monotonic() < end:
            while Gtk.events_pending():
                Gtk.main_iteration_do(False)
            time.sleep(0.002)
        assert not errors, errors
        Gdk.Display.get_default().sync()

    def chord(*names, delay=0.06):
        codes = [keycode(d, Gdk.keyval_from_name(name)) for name in names]
        assert all(codes)
        for down, keys in ((1, codes), (0, reversed(codes))):
            for code in keys:
                assert keyevent(d, code, down, 0)
        if delay:
            wait(delay)

    # Separate freshly created icons can reuse the same screen position.
    settings = Gtk.Settings.get_default()
    double_click = settings.get_property('gtk-double-click-time') / 1000
    radius = settings.get_property('gtk-double-click-distance')
    point, previous, last_press = None, None, 0

    def at(xx, yy, delay=0.06):
        nonlocal point
        point = int(xx), int(yy)
        assert motion(d, -1, int(xx), int(yy), 0)
        if delay:
            wait(delay)

    def press(down, delay=0.06):
        nonlocal previous, last_press
        if down and previous and all(abs(a - b) <= radius for a, b in zip(previous, point)):
            wait(max(0, last_press + double_click + .12 - time.monotonic()))
        if down:
            previous, last_press = point, time.monotonic()
        assert button(d, 1, down, 0)
        if delay:
            wait(delay)

    def click(xx, yy):
        at(xx, yy, 0)
        press(1, 0)
        press(0, 0.09)

    def modifier(key, down):
        assert keyevent(d, keycode(d, Gdk.keyval_from_name(key)), int(down), 0)
        wait(.025)

    def frame(label):
        image = Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(), 0, 0, shell.width, shell.height)
        assert image.savev(str(frames / (label + '.png')), 'png', [], [])
        return image.new_subpixbuf(675, 295, 40, 40).copy().get_pixels()

    def expose():
        shell.refresh_file_views()
        shell.area.queue_draw()
        if surfaces:
            surfaces.reconcile()
            surfaces.invalidate()
        wait(.14)

    def window(folder, x0):
        shell.open('drive', folder)
        model = shell.state.active
        model.x, model.y, model.width, model.height = x0, 55, 330, 366
        expose()
        assert shell.browser_for(model).directory == Path(folder)
        return model

    def icon(owner, name):
        if owner is None:
            h = next(h for h in shell.hits if h[4] == ('desktop', name))
            return h[0] + 37, h[1] + 15
        hits = surfaces.surface_for(owner).hits if surfaces else shell.hits
        h = next(h for h in hits if h[4][0] == 'item' and h[4][1] is owner and h[4][3] == name)
        return h[0] + 32, h[1] + 15

    def tree():
        return {p.relative_to(drive).as_posix(): digest(p) for p in sorted(drive.rglob('*')) if p.is_file()}

    def fixture(path):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as f:
            f.write(path.relative_to(drive).as_posix().encode() + b'\x00\x80\xff')

    def gesture(group, case, start, end, selected=(), folder=None, keys=(), early=False,
                copy=False, cancel=False, recycle=False, check_image=False):
        print(group, case, flush=True)
        initial = tree()
        expected = expected_move(initial, selected, folder, copy) if selected else initial
        prompts = []

        def respond():
            dialogs = [w for w in Gtk.Window.list_toplevels() if w.get_mapped() and isinstance(w, Gtk.Dialog)]
            if dialogs:
                prompts.append(dialogs[-1].get_title())
                chord('Escape', delay=0)
                sync(d, 0)
            return True

        if check_image:
            # Start just after the clock repaint so it cannot erase a stale drag image.
            marker = len(paints)
            deadline = time.monotonic() + 2.2
            while len(paints) == marker and time.monotonic() < deadline:
                wait(.02)
        at(*start)
        press(1)
        assert shell.file_drag or shell.icon_drag, case
        if shell.file_drag:
            win, label = shell.file_drag[:2]
            browser = shell.browser_for(win)
            active = [(browser.directory / name).as_posix() for name in sorted(browser.selection)]
        else:
            active = ['Desktop/' + shell.icon_drag[0].removeprefix('file:')]
        original = {key: value for key, value in initial.items()
                    if any(Path(key).is_relative_to(name) for name in active)}
        assert original, (case, active)
        if check_image:
            empty = frame('before')
        if not early:
            at(*end)
        for key in keys:
            chord(*key.split('+'))
        if early:
            at(*end)
        if check_image:
            held = frame('held')
            paint_count = len(paints)
        if cancel:
            chord('Escape')
        if copy:
            modifier('Control_L', True)
        timer = GLib.timeout_add(100, respond)
        try:
            press(0, .22 if recycle else .12)
        finally:
            GLib.source_remove(timer)
            if copy:
                modifier('Control_L', False)
        wait(.04)
        actual = tree()
        problems = []
        if check_image:
            released = frame('released')
            report['ghost'] = dict(rect=[675, 295, 40, 40],
                                   release_paints=len(paints) - paint_count,
                                   visible=empty != held, restored=released == empty)
            if empty == held or released != empty or len(paints) == paint_count:
                problems.append('drag image missing or left visible')
        if prompts != (['Confirm File Delete'] if recycle else []):
            problems.append('unexpected confirmation')
        fields = ('file_drag', 'file_drag_source', 'file_drag_origin', 'file_drag_point',
                  'file_hover', 'icon_drag', 'icon_drag_point')
        if any(getattr(shell, k, None) is not None for k in fields):
            problems.append('uncleared drag state')
        delta = {p: [expected.get(p), actual.get(p)] for p in sorted(actual.keys() | expected.keys())
                 if actual.get(p) != expected.get(p)}
        if delta:
            problems.append('unexpected path or bytes')
        cases.append(dict(group=group, case=case, start=start, end=end, keys=keys,
                          original_payload=original, expected_sources=selected, prompts=prompts,
                          difference=delta, problems=problems))

    try:
        wait(.16)
        assert (shell.width, shell.height) == tuple(map(int, size.split('x')))
        drive = shell._drive.view.root
        assert drive.resolve().is_relative_to(home) and shell.desktop_folder == drive / 'Desktop'
        surfaces = getattr(shell, 'namespace_surfaces', None)
        for label in ('A', 'B/Nested', 'Desktop/DeskTarget'):
            (drive / label).mkdir(parents=True)
        target = window('B', 450)
        nested = icon(target, 'Nested')
        assert nested == (493, 125)
        pane = (695, 310)
        edge = (518, 125)  # First pixel beyond the Nested drop zone.
        for desktop in (False, True):
            for case, end, folder in [('pane', pane, 'B'), ('nested', nested, 'B/Nested'),
                                      ('margin', edge, 'B'), ('escape', nested, None),
                                      ('copy', nested, 'B/Nested')]:
                name = ('Desk' if desktop else 'Drive') + case + '.txt'
                src = ('Desktop/' if desktop else 'A/') + name
                fixture(drive / src)
                owner = None if desktop else window('A', 90)
                expose()
                start = icon(owner, 'file:' + name if desktop else name)
                gesture('desktop' if desktop else 'drive', case, start, end,
                        [src] if folder else [], Path(folder) if folder else None,
                        copy=case == 'copy', cancel=case == 'escape',
                        check_image=not desktop and case == 'pane')
        (drive / 'A/Intra').mkdir()
        owner = window('A', 90)
        for case, end, folder in [('desktop', (580, 505), 'Desktop'),
                                  ('desktop-folder', icon(None, 'file:DeskTarget'), 'Desktop/DeskTarget'),
                                  ('same-window', icon(owner, 'Intra'), 'A/Intra'),
                                  ('recycle', icon(None, 'recycle'), None)]:
            path = f'A/{case}.txt'
            fixture(drive / path)
            expose()
            gesture('drive', case, icon(owner, Path(path).name), end, [path] if folder else [],
                    Path(folder) if folder else None, recycle=case == 'recycle')

        # Each sibling and the identically named parent file have different bytes.
        mutations = [
            ('alt-up', ['Alt_L+Up']), ('backspace', ['BackSpace']),
            ('backspace-all', ['BackSpace', 'Control_L+a']), ('all', ['Control_L+a']),
            ('return-folder', ['Return']), ('return-folder-all', ['Return', 'Control_L+a']),
            ('refresh', ['F5']), ('refresh-all', ['F5', 'Control_L+a']),
            ('backspace-escape', ['BackSpace', 'Control_L+a', 'Escape']),
            ('all-early', ['Control_L+a']), ('backspace-all-early', ['BackSpace', 'Control_L+a']),
            ('close-early', ['Control_L+w']), ('close', ['Control_L+w']),
            ('alt-close', ['Alt_L+F4']), ('escape-early', ['Escape'])]
        for index, (case, keys) in enumerate(mutations):
            base = Path('Group%d' % index)
            home_dir = base / ('Inner%d' % index)
            name = 'Twin%d.txt' % index
            chosen = home_dir / name
            for rel in (chosen, base / name, home_dir / ('Extra%d.txt' % index)):
                fixture(drive / rel)
            if case.startswith('return-'):
                chosen = home_dir / ('Folder%d' % index)
                fixture(drive / chosen / name)
            owner = window(home_dir, 90)
            gesture('keyboard' if index < 9 else 'press-race', case, icon(owner, chosen.name),
                    nested, [chosen.as_posix()] if case == 'alt-up' else [], Path('B/Nested'),
                    keys=keys, early=case.endswith('-early'))

        for index, case in enumerate(('ctrl-move', 'shift-move', 'ctrl-copy', 'shift-copy',
                                      'ctrl-escape', 'immediate-next', 'same-window')):
            directory = Path('Multi%d' % index)
            names = [f'{index}{letter}.txt' for letter in 'ABC']
            for name in names:
                fixture(drive / directory / name)
            (drive / directory / 'Child').mkdir()
            owner = window(directory, 90)
            starts = [icon(owner, name) for name in names]
            shift = case.startswith('shift-')
            key = 'Shift_L' if shift else 'Control_L'
            click(*starts[0])
            modifier(key, True)
            click(*starts[2])
            modifier(key, False)
            group = names if shift else names[::2]
            assert shell.browser_for(owner).selection == set(group)
            selected = [(directory / n).as_posix() for n in group]
            start = starts[0]
            if case == 'immediate-next':
                at(*start)
                press(1)
                at(*nested)
                chord('Escape')
                press(0)
                start, selected = starts[1], [(directory / names[1]).as_posix()]
            same_window = case == 'same-window'
            cancel = case == 'ctrl-escape'
            gesture('multi', case, start, icon(owner, 'Child') if same_window else nested,
                    [] if cancel else selected, directory / 'Child' if same_window else Path('B/Nested'),
                    copy=case.endswith('-copy'), cancel=cancel)
        assert len(cases) == 36
        report['completed'] = True
    finally:
        try:
            shell.destroy()
            wait()
        finally:
            close(d)
            report['unchanged'] = inventory(source) == before
            report['imports'] = imports(source, before, sys.modules)
            report['frames'] = {path.name: digest(path) for path in sorted(frames.glob('*.png'))}
            report['passed'] = bool(report.get('completed') and report['unchanged'] and not errors
                                    and not any(row['problems'] for row in cases))
            save(Path(str(output) + '.source.json'), before)
            save(output, report)
    assert report['passed'], [(r['case'], r['problems']) for r in cases if r['problems']]
    print(f'PASS {size}, 36 physical drag checks on {len(before)} source files')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'src')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--size', choices=('800x600', '1280x720'), default='800x600')
    parser.add_argument('--child', action='store_true')
    parser.add_argument('--display-pid', type=int)
    args = parser.parse_args()
    output, source = args.output.absolute(), args.source.resolve()
    outputs = [output, Path(str(output) + '.source.json'), Path(str(output) + '.frames')]
    if (not __debug__ or output.resolve().is_relative_to(source)
            or any(f.exists() or f.is_symlink() for f in outputs)):
        parser.error('Use assertions and a fresh receipt outside the tested source.')
    if args.child:
        exercise(source, output, args.size, args.display_pid)
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        run(__file__, sys.argv[1:], size=args.size, timeout=110)
