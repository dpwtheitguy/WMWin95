#!/usr/bin/env python3
"""Exercise Keyboard Speed on an owned X11 display and compare real window pixels."""
import argparse
import ctypes as C
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'dev'), str(ROOT / 'tools')]
from candidate_scope import inventory
from owned_x11 import owns_display, run

TARGETS = {'b': ('slider', 'blink_ms'), 'r': ('slider', 'rate'),
           't': ('entry', 'test'), 'd': ('slider', 'delay_ms')}
NATIVE_IDS = {'b': 105, 'r': 101, 't': 102, 'd': 100}
POPULATED = {'test-populated': ('t', [7, 7]), 'test-away-AltD': ('d', [7, 7]),
             'test-return-AltT': ('t', [0, 7])}
CONFIG = ROOT / 'config/keyboard-speed-reference.json'


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def references():
    spec = json.loads(CONFIG.read_text())
    manifest = ROOT / spec['manifest']
    assert spec['schema'] == 1 and digest(manifest) == spec['manifest_sha256']
    protocol = spec['populated_protocol']
    assert digest(ROOT / protocol['path']) == protocol['sha256']
    sealed = json.loads(manifest.read_text())
    assert set(spec['profiles']) == set(sealed['populated_selection_native_profiles']) == {'classic', 'ie4', 'plus'}
    edit = spec['edit_manifest']
    assert digest(ROOT / edit['path']) == edit['sha256']
    focus = {'keyboard-speed-Alt' + key.upper(): key for key in TARGETS}
    for profile, row in spec['profiles'].items():
        assert set(row['states']) == set(focus) | set(POPULATED)
        for label, case in row['states'].items():
            path = ROOT / case['metadata']
            assert digest(path) == case['json_sha256'], path
            assert digest(path.with_suffix('.png')) == case['png_sha256'], path
            meta = json.loads(path.read_text())
            match, = [item for item in sealed['states']
                      if item['profile'] == profile and item['label'] == label]
            assert match['json'] == case['metadata'] and match['png_sha256'] == case['png_sha256']
            assert match['png'] == str(Path(case['metadata']).with_suffix('.png'))
            assert all(match[k] == v for k, v in meta.items())
            assert meta['label'] == label and meta['owner'] == meta['foreground'] and meta['focus']
            if label in POPULATED:
                key, selection = POPULATED[label]
                packed = meta['edit_selection_packed']
                assert meta['edit_length'] == 7 and [packed & 65535, packed >> 16] == selection
            else:
                key = focus[label]
            assert meta['id'] == NATIVE_IDS[key]
            assert meta['class'] == ('Edit' if key == 't' else 'msctls_trackbar32')
            if label == 'keyboard-speed-AltD':
                x, y = meta['rect'][:2]
                assert row['window'] == [x - 126, y - 113, 404, 448]
    edit_rows = json.loads((ROOT / edit['path']).read_text())['states']
    assert len(spec['edit_states']) == 17 and len(edit_rows) == 51
    for profile in spec['profiles']:
        assert [row['label'] for row in edit_rows if row['profile'] == profile] == spec['edit_states']
    paste = spec['paste_manifest']
    assert digest(ROOT / paste['path']) == paste['sha256']
    pasted = json.loads((ROOT / paste['path']).read_text())['states']
    final = spec['final_manifest']
    assert digest(ROOT / final['path']) == final['sha256']
    pasted += json.loads((ROOT / final['path']).read_text())['states']
    assert len(spec['paste_states']) == 17 and len(pasted) == 51
    for profile in spec['profiles']:
        assert [r['label'] for r in pasted if r['profile'] == profile] == spec['paste_states']
    for row in edit_rows + pasted:
        profile, label = row['profile'], row['label']
        assert digest(ROOT / row['json']) == row['json_sha256']
        assert digest(ROOT / row['png']) == row['png_sha256']
        assert row['png'] == str(Path(row['json']).with_suffix('.png'))
        x, y, width, height = spec['profiles'][profile]['window']
        assert row['rect'] == [x + 45, y + 254, 314, 23]
        cases = spec['profiles'][profile]['states']
        assert label not in cases
        cases[label] = dict(metadata=row['json'], json_sha256=row['json_sha256'],
                            png_sha256=row['png_sha256'], caret=label not in spec['edit_caret_off'][profile])
    for profile, row in spec['profiles'].items():
        assert len(row['states']) == 41 and set(spec['edit_caret_off'][profile]) <= set(row['states'])
    return spec


def compare(spec, captures, pixbuf):
    def rgb(path, rect):
        image = pixbuf.new_from_file(str(path))
        x, y, w, h = rect
        assert image.get_n_channels() == 3 and image.get_bits_per_sample() == 8
        assert 0 <= x <= image.get_width() - w and 0 <= y <= image.get_height() - h
        pixels = image.get_pixels()
        stride = image.get_rowstride()
        return b''.join(pixels[j * stride + 3*x:j * stride + 3*(x+w)] for j in range(y, y+h))

    results = []
    for profile, row in spec['profiles'].items():
        for label, native in row['states'].items():
            capture = captures[label, native.get('caret')]
            actual = rgb(capture, [0, 0, 404, 448])
            expected = rgb((ROOT / native['metadata']).with_suffix('.png'), row['window'])
            diff = [] if expected == actual else [
                i // 3 for i in range(0, len(expected), 3) if actual[i:i+3] != expected[i:i+3]]
            bounds = None
            if diff:
                xs = [i % 404 for i in diff]
                bounds = [min(xs), diff[0] // 404, max(xs), diff[-1] // 404]
            results.append(dict(profile=profile, state=label, different_pixels=len(diff), bounds=bounds,
                                frame=capture.name, sha256=digest(capture), native=native))
    return results


def external_clipboard(inputs):
    """Read CLIPBOARD from a separate GTK client while serving selection requests."""
    script = """
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk
import json
print(json.dumps(Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).wait_for_text()))
"""
    with subprocess.Popen([sys.executable, '-B', '-c', script], text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
        deadline = time.monotonic() + 5
        while child.poll() is None:
            if time.monotonic() >= deadline:
                child.kill()
                child.communicate()
                raise TimeoutError('The independent clipboard client did not return.')
            inputs.wait(.01)
        output, errors = child.communicate()
        assert child.returncode == 0 and not errors, errors
        return json.loads(output)


def exercise_edit(inputs, sheet, clipboard, spec, capture):
    # The Win32 probe used EM_SETSEL twice. Recreate both complete ranges
    # with real keys on this side, including the selection before Ctrl+X.
    ctrl, shift = 'Control_L', 'Shift_L'
    all_text = [(ctrl, 'Home'), (ctrl, shift, 'End')]
    steps = [
        ('empty-own-clipboard-seed', []),
        ('typed-abc-def', [(key,) for key in ('a', 'b', 'c', 'space', 'd', 'e', 'f')]),
        ('CtrlA', [(ctrl, 'a')]),
        ('CtrlHome', [(ctrl, 'Home')]),
        ('CtrlEnd', [(ctrl, 'End')]),
        ('CtrlShiftLeft', [(ctrl, shift, 'Left')]),
        ('CtrlInsert', [(ctrl, 'Insert')]),
        ('CtrlC', [(ctrl, 'c')]),
        ('replace-word-X', [('x',)]),
        ('home-before-paste', [(ctrl, 'Home')]),
        ('CtrlV', [(ctrl, 'v')]),
        ('programmatic-select-all-for-ShiftInsert', all_text),
        ('ShiftInsert-replace', [(shift, 'Insert')]),
        ('ShiftDelete', all_text + [(shift, 'Delete')]),
        ('ShiftInsert-restore', [(shift, 'Insert')]),
        ('CtrlX', all_text + [(ctrl, 'x')]),
        ('CtrlV-restore', [(ctrl, 'v')]),
    ]
    clipboard.set_text('seed', -1)
    inputs.chord('Alt_L', 't')
    actual = []
    for label, chords in steps:
        for chord in chords:
            inputs.chord(*chord)
        assert sheet.focus_action == TARGETS['t']
        entry = sheet.test_entry
        actual.append(dict(label=label, text=entry.text, selection=entry.selection,
                           limit=entry.limit, clipboard=clipboard.wait_for_text()))
        phases = {row['states'][label]['caret'] for row in spec['profiles'].values()}
        for phase in sorted(phases, reverse=True):
            capture(label, phase)
    states = json.loads((ROOT / spec['edit_manifest']['path']).read_text())['states']
    assert len(states) == len(steps) * len(spec['profiles'])
    for profile in spec['profiles']:
        rows = [row for row in states if row['profile'] == profile]
        assert len(rows) == len(steps)
        for row, observed in zip(rows, actual):
            path = ROOT / row['json']
            native = json.loads(path.read_text())
            assert native['class'] == 'Edit' and native['id'] == 102 and native['clipboard_readable']
            assert native['focus'] and native['foreground'] == native['owner']
            packed = native['selection_packed']
            expected = dict(label=native['label'], text=native['text'], selection=[packed & 65535, packed >> 16],
                            limit=native['limit'], clipboard=native['clipboard'])
            assert observed == expected, (profile, path, observed, expected)
    return actual


def exercise_paste(inputs, sheet, clipboard, spec, capture):
    """Reach the native probe's WM_SETTEXT/EM_SETSEL fixtures via paste and keys."""
    def paste(value):
        clipboard.set_text(value, -1)
        start = time.monotonic()
        inputs.chord('Control_L', 'v')
        return round(time.monotonic() - start, 4)

    rows = json.loads((ROOT / spec['paste_manifest']['path']).read_text())['states']
    rows += json.loads((ROOT / spec['final_manifest']['path']).read_text())['states']
    entry = sheet.test_entry
    track = []

    def check(label, text, duration):
        assert sheet.focus_action == TARGETS['t'] and entry.text == text, label
        matching = [row for row in rows if row['label'] == label]
        assert {row['profile'] for row in matching} == set(spec['profiles'])
        for row in matching:
            native = json.loads((ROOT / row['json']).read_text())
            assert native['id'] == 102 and native['focus'] and native['owner'] == native['foreground']
            assert native['limit'] == entry.limit and native['length'] == native['read_length'] == len(text)
            assert native['prefix_bytes'] == list(text[:24].encode('ascii'))
            assert native['tail_bytes'] == list(text[-24:].encode('ascii'))
            packed = native['selection_packed']
            assert entry.selection == [packed & 65535, packed >> 16]
        track.append(dict(label=label, length=len(text), selection=entry.selection,
                          first=sheet.test_scroll, seconds=duration))
        if len(text) == 30000:
            assert duration < (15 if label == '30k-Left51more' else 3), (label, duration)
        phases = {row['states'][label]['caret'] for row in spec['profiles'].values()}
        for phase in sorted(phases, reverse=True):
            capture(label, phase)

    inputs.chord('Alt_L', 't')
    check('CRLF-paste-empty', 'ab', paste('ab\r\ncd'))
    inputs.chord('Alt_L', 't')
    inputs.chord('Delete')
    check('TAB-paste-empty', 'ab\tcd', paste('ab\tcd'))
    inputs.chord('Alt_L', 't')
    body = 'a' * 30000
    paste(body)
    inputs.chord('Control_L', 'End')
    assert entry.text == body and entry.selection == [30000, 30000]
    check('full-limit-paste-XYZ', body, paste('XYZ'))
    inputs.chord('Shift_L', 'Left')
    assert entry.selection == [29999, 30000]
    check('last-one-selected-paste-XYZ', body[:-1] + 'X', paste('XYZ'))
    for name, separator in [('LF', '\n'), ('CR', '\r'), ('SOH', '\x01'), ('DEL', '\x7f')]:
        inputs.chord('Alt_L', 't')
        inputs.chord('Delete')
        value = 'ab' + separator + 'cd'
        check(name + '-paste-empty', 'ab' if name == 'CR' else value, paste(value))

    def navigate(label, text, *chord, count=1):
        start = time.monotonic()
        for _ in range(count):
            inputs.chord(*chord)
        check(label, text, round(time.monotonic() - start, 4))

    inputs.chord('Alt_L', 't')
    paste(body)
    navigate('30k-CtrlEnd', body, 'Control_L', 'End')
    navigate('30k-Left1', body, 'Left')
    navigate('30k-Left51more', body, 'Left', count=51)
    navigate('30k-Home', body, 'Home')
    navigate('30k-Right1', body, 'Right')
    navigate('30k-End', body, 'End')
    navigate('30k-ShiftHome', body, 'Shift_L', 'Home')
    paste('a' * 51)
    navigate('51a-End', 'a' * 51, 'End')
    navigate('52a-overflow', 'a' * 52, 'a')
    return track


def live_transports(inputs, sheet, gtk):
    """Offer exactly one X11 selection target at a time to the actual paste handler."""
    from unittest.mock import patch
    gdk = inputs.gdk
    entry = sheet.test_entry
    seen = []
    for target, payload, expected in [('UTF8_STRING', b'ab\ncd', 'ab\ncd'),
                                      ('STRING', b'caf\xe9', 'café'),
                                      ('COMPOUND_TEXT', b'legacy', 'legacy'),
                                      ('text/plain;charset=utf-8', b'plain', 'plain'),
                                      ('UTF8_STRING', b'\xff', None)]:
        owner = gtk.Invisible()
        owner.realize()
        atom = gdk.Atom.intern(target, False)
        gtk.selection_add_target(owner, gdk.SELECTION_CLIPBOARD, atom, 1)
        def reply(_widget, data, _info, _time):
            data.set(atom, 8, payload)
        owner.connect('selection-get', reply)
        try:
            assert gtk.selection_owner_set(owner, gdk.SELECTION_CLIPBOARD, gdk.CURRENT_TIME)
            inputs.chord('Alt_L', 't')
            saved = (entry.text, entry.anchor, entry.cursor)
            with patch.object(sheet, 'error') as error:
                inputs.chord('Control_L', 'v')
                if expected is None:
                    assert error.call_count == 1 and (entry.text, entry.anchor, entry.cursor) == saved
                else:
                    assert not error.called and entry.text == expected, (target, entry.text, expected)
            seen.append(target if expected is not None else 'invalid UTF8_STRING')
        finally:
            owner.destroy()
    inputs.chord('Alt_L', 't')
    saved = (entry.text, entry.anchor, entry.cursor)
    with patch.object(gtk.Clipboard, 'get', side_effect=RuntimeError('Clipboard unavailable')), \
            patch.object(sheet, 'error') as error:
        inputs.chord('Control_L', 'x')
        assert error.call_count == 1 and (entry.text, entry.anchor, entry.cursor) == saved
    return seen


def late_pastes(sheet, inputs, gtk):
    """Delay clipboard replies while using XTest for every intervening edit."""
    from unittest.mock import patch
    from types import SimpleNamespace

    requests, checked = [], []
    entry = sheet.test_entry
    delayed = SimpleNamespace(
        request_contents=lambda target, callback, context: requests.append((target.name(), callback, context)),
        request_text=lambda callback, token: requests.append(('text', callback, token)))

    def request():
        before = len(requests)
        with patch.object(gtk.Clipboard, 'get', return_value=delayed):
            inputs.chord('Control_L', 'v')
        assert len(requests) == before + 1
        assert requests[-1][0] == 'UTF8_STRING'
        return requests[-1]

    def deliver(request, text):
        target, callback, token = request
        if target == 'text':
            callback(delayed, text, token)
        else:
            data = text.encode('utf-8') if isinstance(text, str) else text
            # PyGObject reports unavailable targets as length -1 with b''.
            selection = SimpleNamespace(get_length=lambda: -1 if data is None else len(data),
                                        get_data=lambda: data or b'')
            callback(delayed, selection, token)
        inputs.wait(.035)

    def unchanged(tag, request, value='stale'):
        snapshot = (entry.text, entry.cursor, entry.anchor)
        deliver(request, value)
        assert (entry.text, entry.cursor, entry.anchor) == snapshot, tag
        checked.append(tag)

    inputs.chord('Alt_L', 't')
    pending = request()
    inputs.chord('q')
    assert entry.text == 'q'
    unchanged('typing', pending)

    pending = request()
    inputs.click(sheet, 115, 265)
    assert sheet.focus_action == TARGETS['t']
    unchanged('same-edit-click', pending)

    pending = request()
    inputs.chord('Control_L', 'Tab')
    assert sheet.tab == 1
    inputs.chord('Control_L', 'Shift_L', 'Tab')
    inputs.chord('Alt_L', 't')
    assert sheet.tab == 0
    unchanged('away-and-back', pending)

    pending = request()
    other = gtk.Window()
    try:
        other.show_all()
        other.present()
        other.get_window().focus(inputs.gdk.CURRENT_TIME)
        inputs.wait()
        assert other.is_active() and not sheet.is_active()
        unchanged('focus-out', pending)
    finally:
        other.destroy()
        sheet.get_window().focus(inputs.gdk.CURRENT_TIME)
        inputs.wait()
    assert sheet.is_active()

    def unavailable(held, expected):
        before = len(requests)
        deliver(held, None)
        assert len(requests) == before + 1 and requests[-1][0] == expected
        return requests[-1]

    empty = request()
    count = len(requests)
    deliver(empty, b'')
    assert len(requests) == count and entry.text == 'q'
    no_utf8 = unavailable(request(), 'STRING')
    fallback = unavailable(no_utf8, 'text')
    unchanged('empty-reply', fallback, None)
    first, second = request(), request()
    unchanged('superseded', first)
    deliver(second, 'current')
    assert entry.text == 'current'
    unchanged('duplicate-reply', second)

    inputs.chord('Alt_L', 't')
    latin = unavailable(request(), 'STRING')
    deliver(latin, b'caf\xe9')
    assert entry.text == 'café'
    inputs.chord('Alt_L', 't')
    plain = unavailable(unavailable(request(), 'STRING'), 'text')
    deliver(plain, 'plain')
    assert entry.text == 'plain'
    for target in ('STRING', 'text'):
        late = unavailable(request(), 'STRING')
        if target == 'text':
            late = unavailable(late, 'text')
        inputs.click(sheet, 115, 265)
        deliver(late, 'ignored')
        assert entry.text == 'plain'
    with patch.object(sheet, 'error') as error:
        deliver(request(), b'\xff')
        assert error.call_count == 1 and entry.text == 'plain'

    pending = request()
    inputs.chord('Escape')
    assert not sheet.get_visible()
    unchanged('destroyed', pending)
    return checked


class Input:
    def __init__(self, gdk, gtk):
        self.gdk, self.gtk = gdk, gtk
        self.x, self.t = C.CDLL('libX11.so.6'), C.CDLL('libXtst.so.6')
        ptr, num, ulong = C.c_void_p, C.c_int, C.c_ulong
        self.x.XOpenDisplay.restype = ptr
        self.x.XOpenDisplay.argtypes = [C.c_char_p]
        self.x.XKeysymToKeycode.argtypes = [ptr, ulong]
        self.x.XKeysymToKeycode.restype = C.c_ubyte
        self.x.XSync.argtypes = [ptr, num]
        self.x.XCloseDisplay.argtypes = [ptr]
        self.t.XTestFakeKeyEvent.argtypes = [ptr, C.c_uint, num, ulong]
        self.t.XTestFakeButtonEvent.argtypes = [ptr, C.c_uint, num, ulong]
        self.t.XTestFakeMotionEvent.argtypes = [ptr, num, num, num, ulong]
        self.d = self.x.XOpenDisplay(None)
        assert self.d

    def wait(self, duration=.07):
        self.x.XSync(self.d, 0)
        until = time.monotonic() + duration
        while time.monotonic() < until:
            while self.gtk.events_pending():
                self.gtk.main_iteration_do(False)
            time.sleep(.002)
        self.gdk.Display.get_default().sync()

    def chord(self, *names):
        codes = [self.x.XKeysymToKeycode(self.d, self.gdk.keyval_from_name(n)) for n in names]
        assert all(codes)
        for down, keys in ((1, codes), (0, reversed(codes))):
            for code in keys:
                assert self.t.XTestFakeKeyEvent(self.d, code, down, 0)
        self.wait()

    def click(self, window, x, y):
        ox, oy = window.get_position()
        assert self.t.XTestFakeMotionEvent(self.d, -1, ox + x, oy + y, 0)
        for down in (1, 0):
            assert self.t.XTestFakeButtonEvent(self.d, 1, down, 0)
        self.wait()


def exercise(source, output, size, display_pid):
    if not owns_display(os.environ.get('DISPLAY'), display_pid):
        raise RuntimeError('An owned Xvfb display is required.')
    sys.path.insert(0, str(source))
    before = inventory(source)
    spec = references()
    import gi
    gi.__path__.append(str(ROOT / 'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'))
    gi.require_foreign('cairo')
    from win95lx.shell.app import Shell, Gtk
    from win95lx.apps import keyboard, property_sheet
    from win95lx.control_panel import keyboard_preferences
    from win95lx.shell import text_entry
    from gi.repository import Gdk, GdkPixbuf

    modules = {}
    for module in (keyboard, property_sheet, keyboard_preferences, text_entry):
        name = Path(module.__file__).resolve().relative_to(source).as_posix()
        modules[name] = before[name]
    screen = Gdk.get_default_root_window()
    assert (screen.get_width(), screen.get_height()) == tuple(map(int, size.split('x')))
    errors = []

    def callback_error(*info):
        errors.append(str(info[1]))
        sys.__excepthook__(*info)

    sys.excepthook = callback_error
    prefs = keyboard_preferences.KeyboardPreferences()
    path = Path.home() / '.config/win95lx/keyboard.json'
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(asdict(prefs), indent=2) + '\n')
    original = path.read_bytes()

    class ReadOnly:
        def preferences(self):
            return prefs

        def snapshot(self):
            raise AssertionError('Unexpected keyboard settings transaction')

        def apply(self, *_):
            raise AssertionError('Unexpected keyboard settings change')

    inputs = Input(Gdk, Gtk)
    shell = Shell(ROOT / 'private/shell-assets')
    shell.disconnect_by_func(Gtk.main_quit)

    def open_sheet():
        window = keyboard.KeyboardWindow(shell, ReadOnly())
        window.show_all()
        window.present()
        inputs.wait(.14)
        assert window.is_active() and window.get_size() == (404, 448)
        return window

    def capture(label, phase=None):
        # Wait for the sealed native phase without changing the widget timer.
        if sheet.focus_action == TARGETS['t']:
            visible = True if phase is None else phase
            until = time.monotonic() + 1.5
            while time.monotonic() < until:
                if sheet.caret == visible:
                    inputs.wait(.04)
                    if sheet.caret == visible:
                        break
                inputs.wait(.03)
            assert sheet.caret == visible
        frame = sheet.get_window()
        assert sheet.is_active() and frame.is_viewable()
        assert (frame.get_width(), frame.get_height()) == (404, 448)
        suffix = '' if phase is None else ('.on' if phase else '.off')
        target = Path(str(output) + '.' + label + suffix + '.png')
        pix = Gdk.pixbuf_get_from_window(frame, 0, 0, 404, 448)
        assert pix is not None and pix.savev(str(target), 'png', [], [])
        frames[label, phase] = target

    def cancel(pointer):
        assert sheet.controller.pending != prefs
        if pointer:
            inputs.click(sheet, 276, 426)
        else:
            inputs.chord('Escape')
        assert not sheet.get_visible() and sheet.controller.pending == sheet.controller.applied == prefs
        assert path.read_bytes() == original

    frames, states, populated, arrows, clicks, scoped = {}, [], [], [], [], []
    try:
        sheet = open_sheet()
        for repeat in range(2):
            for name, target in TARGETS.items():
                inputs.chord('Alt_L', name)
                assert sheet.focus_action == target, (name, sheet.focus_action, target)
                assert sheet.controller.pending == sheet.controller.applied == prefs
                if not repeat:
                    capture('keyboard-speed-Alt' + name.upper())
                states.append([name, target])

        inputs.chord('Alt_L', 't')
        for char in 'abc def':
            inputs.chord('space' if char == ' ' else char)
        for label, (name, selection) in POPULATED.items():
            if label != 'test-populated':
                inputs.chord('Alt_L', name)
            assert sheet.focus_action == TARGETS[name] and sheet.test_entry.text == 'abc def'
            assert sheet.test_entry.selection == selection
            populated.append([label, sheet.test_entry.text, sheet.test_entry.selection])
            capture(label)
        clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        clipboard.set_text('previous clipboard value', -1)
        inputs.chord('Control_L', 'c')
        copied = external_clipboard(inputs)
        assert copied == 'abc def', ('Ctrl+C', copied)
        assert sheet.test_entry.text == 'abc def' and sheet.test_entry.selection == [0, 7]
        inputs.chord('q')
        assert sheet.test_entry.text == 'q'
        inputs.chord('Alt_L', 't')
        assert sheet.test_entry.selection == [0, 1]
        for name in 'brd':
            field = TARGETS[name][1]
            previous = sheet.controller.pending
            pos, _ = previous.position(field)
            inputs.chord('Alt_L', name)
            inputs.chord('Left')
            assert sheet.controller.pending == previous.slider(field, pos - 1) != previous
            assert sheet.controller.applied == prefs and path.read_bytes() == original
            arrows.append([name, getattr(sheet.controller.pending, field)])
        for tab, names in ((1, 'bt'), (2, 'brtd')):
            inputs.chord('Control_L', 'Tab')
            assert sheet.tab == tab
            for name in names:
                inputs.chord('Alt_L', name)
                assert sheet.tab == tab and sheet.focus_action not in TARGETS.values()
                scoped.append([tab, name, sheet.focus_action])
        cancel(False)

        sheet = open_sheet()
        for name, y in [('d', 126), ('r', 201), ('b', 350), ('t', 266)]:
            inputs.click(sheet, 139, y)
            assert sheet.focus_action == TARGETS[name]
            if name != 't':
                field = TARGETS[name][1]
                assert sheet.controller.pending.position(field)[0] == 0
            clicks.append([name, sheet.focus_action])
        cancel(True)

        sheet = open_sheet()
        edit_states = exercise_edit(inputs, sheet, clipboard, spec, capture)
        transports = live_transports(inputs, sheet, Gtk)
        rejected = late_pastes(sheet, inputs, Gtk)
        sheet = open_sheet()
        pastes = exercise_paste(inputs, sheet, clipboard, spec, capture)
        inputs.chord('Escape')
        assert not sheet.get_visible() and path.read_bytes() == original
    finally:
        shell.destroy()
        inputs.wait()
        inputs.x.XCloseDisplay(inputs.d)
    assert not errors, errors
    results = compare(spec, frames, GdkPixbuf.Pixbuf)
    dump(Path(str(output) + '.pixels.json'), results)
    failures = [(r['profile'], r['state'], r['different_pixels'], r['bounds'])
                for r in results if r['different_pixels']]
    assert len(results) == 123
    for name, module in tuple(sys.modules.items()):
        if name.startswith('win95lx.') and getattr(module, '__file__', None):
            assert Path(module.__file__).resolve().relative_to(source).as_posix() in before, name
    assert before == inventory(source) and spec == references()
    dump(Path(str(output) + '.source.json'), before)
    dump(output, dict(passed=not failures, source=str(source), size=size, modules=modules,
                      clipboard_transports=transports,
                      config_sha256=digest(CONFIG), states=states, slider_arrows=arrows,
                      pointer=clicks, populated=populated, page_scope=scoped, external_copy=copied,
                      cancel=['Escape', 'pointer'], preference_unchanged=True, edit_states=edit_states,
                      late_pastes=rejected, pastes=pastes, capture='Gdk.pixbuf_get_from_window', comparisons=results))
    assert not failures, failures


def dump(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'src')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--size', choices=('800x600', '1280x720'), default='800x600')
    parser.add_argument('--child', action='store_true')
    parser.add_argument('--display-pid', type=int)
    args = parser.parse_args()
    if not __debug__:
        parser.error('This input check needs an unoptimized interpreter.')
    if (args.output.resolve().is_relative_to(args.source.resolve()) or args.output.exists()
            or any(args.output.parent.glob(args.output.name + '.*.png'))
            or any(args.output.parent.glob(args.output.name + '.*.json'))):
        parser.error('Use a new receipt outside the tested source tree.')
    if not args.child:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        run(__file__, sys.argv[1:], size=args.size, timeout=105)
    else:
        exercise(args.source.resolve(), args.output, args.size, args.display_pid)
        print('PASS Keyboard Speed keys, pending sliders, pointer, Cancel and native frames')
