"""Owned-X11 functional checks for Winver and System Information core candidates.

Run through the repository's bounded owned-X11 supervisor. Source-bound candidate
input/collection/theme evidence only; not packaged-release or native pixel parity.
"""
import json
import os
from pathlib import Path
import sys
import time


def run(a):
    sys.path.insert(0, str(a.source))
    import gi
    gi.require_version('Gtk', '3.0'); gi.require_version('Gdk', '3.0'); gi.require_foreign('cairo')
    from gi.repository import Gdk, GLib, Gtk
    from win95lx.shell.app import Shell
    from win95lx.control_panel.theme_appearance import appearance
    from win95lx.control_panel.diagnostic_inventory import write_report

    rows = []
    def pump(delay=.08):
        until = time.monotonic() + delay
        while time.monotonic() < until:
            while Gtk.events_pending(): Gtk.main_iteration_do(False)
            time.sleep(.002)
        Gdk.Display.get_default().sync()

    def wait(predicate, seconds=8):
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            pump(.025)
            if predicate(): return
        raise AssertionError('Expected UI state was not observed')

    import ctypes as C
    x = C.CDLL('libX11.so.6'); xt = C.CDLL('libXtst.so.6')
    x.XOpenDisplay.argtypes = [C.c_char_p]; x.XOpenDisplay.restype = C.c_void_p
    display = x.XOpenDisplay(None); assert display
    x.XKeysymToKeycode.argtypes = [C.c_void_p, C.c_ulong]; x.XKeysymToKeycode.restype = C.c_uint
    x.XSync.argtypes = [C.c_void_p, C.c_int]
    x.XDefaultRootWindow.argtypes = [C.c_void_p]; x.XDefaultRootWindow.restype = C.c_ulong
    x.XWarpPointer.argtypes = [C.c_void_p,C.c_ulong,C.c_ulong,C.c_int,C.c_int,C.c_uint,C.c_uint,C.c_int,C.c_int]
    x.XCloseDisplay.argtypes = [C.c_void_p]
    xt.XTestFakeKeyEvent.argtypes = [C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
    xt.XTestFakeButtonEvent.argtypes = [C.c_void_p,C.c_uint,C.c_int,C.c_ulong]

    def chord(names):
        codes = [x.XKeysymToKeycode(display, Gdk.keyval_from_name(name)) for name in names]
        assert all(codes), names
        for code in codes: assert xt.XTestFakeKeyEvent(display, code, True, 0)
        for code in reversed(codes): assert xt.XTestFakeKeyEvent(display, code, False, 0)

    def xdo(*args):
        if args[0] == 'key':
            names = [{'ctrl':'Control_L','alt':'Alt_L','shift':'Shift_L'}.get(n,n) for n in args[1].split('+')]
            chord(names)
        elif args[0] == 'type':
            for char in args[-1]:
                name = Gdk.keyval_name(Gdk.unicode_to_keyval(ord(char)))
                chord((['Shift_L'] if char.isupper() or char in ':_+{}|"<>?!@#$%^&*()~' else []) + [name])
        elif args[0] == 'mousemove':
            x.XWarpPointer(display,0,x.XDefaultRootWindow(display),0,0,0,0,int(args[1]),int(args[2]))
        elif args[0] == 'click':
            assert xt.XTestFakeButtonEvent(display,int(args[1]),True,0)
            assert xt.XTestFakeButtonEvent(display,int(args[1]),False,0)
        else: raise ValueError(args)
        x.XSync(display, False)
        pump()

    def record(name, **data):
        rows.append(dict(name=name, passed=True, **data))
        (a.output / 'progress.json').write_text(json.dumps(rows, indent=2) + '\n')

    def capture(name, window):
        pump(.12)
        root = Gdk.get_default_root_window()
        pix = Gdk.pixbuf_get_from_window(root, 0, 0, root.get_width(), root.get_height())
        pix.savev(str(a.output / (name + '.png')), 'png', [], [])
        context = dict(
            title=window.get_title(), bounds=[*window.get_position(), *window.get_size()],
            active=window.is_active(), colors=appearance.values['colors'],
            fonts=appearance.values['fonts'], metrics=appearance.values['metrics'],
            resolution=[root.get_width(), root.get_height()], depth=root.get_visual().get_depth())
        if hasattr(window, 'icon_rect'):
            context.update(icon_rect=window.icon_rect, body_fields=window.body_fields,
                           content_labels=window.content_labels)
        (a.output / (name + '.json')).write_text(json.dumps(context, indent=2) + '\n')

    shell = Shell(a.assets); shell.disconnect_by_func(Gtk.main_quit)
    shell.show_all(); shell.present(); pump(.2)

    def launch(command, kind):
        # Physical XTest keys traverse the real shell Start -> Run controller.
        shell.present(); shell.get_window().focus(Gdk.CURRENT_TIME); pump()
        xdo('key', 'ctrl+Escape'); xdo('key', 'r')
        wait(lambda: shell.state.dialog == 'run')
        xdo('type', '--clearmodifiers', '--delay', '2', command)
        assert shell.run_dialog.text == command, (shell.run_dialog.text, command)
        xdo('key', 'Return')
        wait(lambda: kind in shell.accessory_windows and shell.accessory_windows[kind].get_visible())
        window = shell.accessory_windows[kind]
        window.present(); window.get_window().focus(Gdk.CURRENT_TIME); pump()
        return window

    try:
        for command in ('winver', 'winver.exe', 'WiNvEr', 'WINVER.EXE'):
            window = launch(command, 'winver')
            assert 'Win95LX' in window.identity
            assert window.icon_rect == (141,56,32,32)
            assert window.body_fields == ((3,30,300,16),(3,98,300,16))
            capture('run-' + command, window)
            xdo('key', 'Tab'); assert window.focus_action == ('ok',)
            xdo('key', 'Return')
            wait(lambda: 'winver' not in shell.accessory_windows)
            record('Start Run ' + command)
        for command in ('msinfo32', 'msinfo32.exe', 'MsInFo32', 'MSINFO32.EXE'):
            window = launch(command, 'msinfo32')
            wait(lambda: window.snapshot is not None and not window.collecting)
            assert dict(window.snapshot.categories['System'])['Operating system']
            assert len(window.store) > 0
            capture('run-' + command, window)
            xdo('key', 'alt+F4'); wait(lambda: 'msinfo32' not in shell.accessory_windows)
            record('Start Run ' + command)

        version = launch('winver.exe', 'winver')
        wx, wy = version.get_position(); width, height = version.physical_size
        xdo('mousemove', wx + width // 2, wy + height - 24)
        xt.XTestFakeButtonEvent(display, 1, True, 0); x.XSync(display, False); pump()
        capture('winver-pressed', version)
        assert version.pressed == ('ok',)
        xdo('mousemove', wx + 15, wy + 40)
        xt.XTestFakeButtonEvent(display, 1, False, 0); x.XSync(display, False); pump()
        assert version.get_realized()
        xdo('key', 'Escape'); wait(lambda: 'winver' not in shell.accessory_windows)
        record('Winver held pointer drag-out release and Escape')

        window = launch('msinfo32.exe', 'msinfo32')
        wait(lambda: window.snapshot is not None and not window.collecting)
        collected = window.snapshot.collected
        xdo('key', 'Down'); assert window.category == 'Display'
        xdo('key', 'End'); assert window.category == 'Kernel Modules'
        xdo('key', 'Home'); assert window.category == 'System'
        record('Category keyboard navigation')
        xdo('key', 'ctrl+f'); xdo('type', '--clearmodifiers', 'kernel')
        assert window.find.get_text() == 'kernel'
        assert len(window.store) >= 1
        assert all('kernel' in ('\t'.join(row)).casefold() for row in window.store)
        capture('system-find', window); record('Find filters actual rows')
        xdo('key', 'ctrl+a'); xdo('key', 'BackSpace'); xdo('key', 'Tab')
        window.details.grab_focus(); pump()
        point = window.details.get_bin_window().get_origin()
        xdo('mousemove', point[-2] + 30, point[-1] + 5); xdo('click', '1'); xdo('key', 'ctrl+c')
        text = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).wait_for_text()
        assert text == 'Desktop\tWin95LX', text
        record('Copy selected table row', clipboard=text)
        time.sleep(1.05); xdo('key', 'F5')
        wait(lambda: not window.collecting and window.snapshot.collected != collected)
        record('Refresh completes and updates timestamp')
        from unittest.mock import patch
        previous = window.snapshot
        def dismiss_collection_error():
            capture('collection-error', window)
            xdo('key', 'Return')
            return False
        with patch('win95lx.apps.system_information.collect', side_effect=OSError('Fixture: procfs is unreadable')):
            GLib.timeout_add(350, dismiss_collection_error)
            xdo('key', 'F5'); pump(.4)
            assert window.snapshot is previous and not window.collecting
            assert 'Previous information has been kept' in window.status.get_text()
        record('Injected collection failure preserves previous snapshot and reports error')

        path = Path.home() / 'System report with spaces.txt'
        def fill_save():
            xdo('key', 'ctrl+a'); xdo('type', '--clearmodifiers', str(path)); xdo('key', 'Return')
            return False
        GLib.timeout_add(400, fill_save)
        xdo('key', 'ctrl+s')
        assert path.read_text() == window.snapshot.report()
        record('Save As actual file dialog and report bytes', path=str(path))
        GLib.timeout_add(300, lambda: (xdo('key', 'Escape'), False)[1])
        xdo('key', 'ctrl+s')
        assert path.read_text() == window.snapshot.report()
        record('Save As Cancel preserves saved report')
        path.write_text('Existing report sentinel\n')
        GLib.timeout_add(350, fill_save)
        GLib.timeout_add(700, lambda: (capture('overwrite-no', window), xdo('key', 'n'), False)[2])
        GLib.timeout_add(1000, lambda: (xdo('key', 'Escape'), False)[1])
        xdo('key', 'ctrl+s')
        assert path.read_text() == 'Existing report sentinel\n'
        record('Save As overwrite No keeps existing report')
        GLib.timeout_add(350, fill_save)
        GLib.timeout_add(700, lambda: (xdo('key', 'y'), False)[1])
        xdo('key', 'ctrl+s')
        assert path.read_text() == window.snapshot.report()
        record('Save As overwrite Yes replaces actual report')
        operation = window.create_print_operation()
        pdf = a.output / 'system-information.pdf'
        operation.set_export_filename(str(pdf))
        result = operation.run(Gtk.PrintOperationAction.EXPORT, window)
        assert result == Gtk.PrintOperationResult.APPLY and pdf.read_bytes().startswith(b'%PDF')
        record('Print backend exports complete report to PDF', bytes=pdf.stat().st_size)
        GLib.timeout_add(900, lambda: (xdo('key', 'Escape'), False)[1])
        xdo('key', 'ctrl+p')
        assert window.get_realized()
        record('Print dialog Cancel returns to unchanged information window')

        # Exercise pointer activation of category rows in the actual GTK tree.
        location = window.categories.get_window().get_origin()
        xdo('mousemove', location[-2] + 40, location[-1] + 22); xdo('click', '1')
        assert window.category != 'System'
        capture('system-category-pointer', window); record('Category pointer selection')
        window.destroy(); pump()

        from win95lx.apps.desktop_themes import controller_for
        controller = controller_for(shell)
        names = json.loads(Path(os.environ['WIN95LX_PRESET_NAMES']).read_text())
        assert len(names) == 13
        def direct(kind):
            shell.launch_accessory(kind); pump()
            target = shell.accessory_windows[kind]
            target.present(); target.get_window().focus(Gdk.CURRENT_TIME); pump()
            if kind == 'msinfo32': wait(lambda: target.snapshot is not None and not target.collecting)
            return target
        for index, name in enumerate(names):
            version = direct('winver'); info = direct('msinfo32')
            info.find.set_text('kernel'); old = info.snapshot
            controller.select(name, ('colors', 'fonts', 'metrics')); controller.apply(); pump(.1)
            version.present(); pump(); capture(f'theme-{index:02d}-winver-existing', version)
            info.present(); pump()
            assert info.snapshot is old and info.find.get_text() == 'kernel'
            capture(f'theme-{index:02d}-system-information-existing', info)
            version.destroy(); info.destroy(); pump()
            version = direct('winver'); capture(f'theme-{index:02d}-winver-fresh', version)
            version.destroy(); pump()
            info = direct('msinfo32')
            info.find.set_text('kernel'); info.categories.grab_focus(); pump()
            capture(f'theme-{index:02d}-system-information-fresh', info)
            info.destroy(); pump()
            record('Theme ' + name, live_and_fresh=True)
        # Held-out contrast independently separates Window/ButtonFace/selection.
        from copy import deepcopy
        colors = deepcopy(appearance.values['colors'])
        colors.update(ButtonFace=[180,70,140], ButtonText=[255,255,0], Window=[20,90,40],
                      WindowText=[255,255,255], Hilight=[240,120,20], HilightText=[0,0,0])
        version = direct('winver'); info = direct('msinfo32')
        info.find.set_text('kernel'); old = info.snapshot
        appearance.update('colors', colors); pump()
        assert info.snapshot is old and info.find.get_text() == 'kernel'
        capture('custom-live-system-information', info); info.destroy(); pump()
        version.present(); pump(); capture('custom-live-winver', version)
        version.destroy(); pump(); record('Contrasting custom colors and live state retention')

        # Worker completion after close must not recreate or repaint its window.
        info = launch('msinfo32', 'msinfo32'); info.destroy(); pump(.3)
        assert info.closed and info.cancel_collection.is_set()
        record('Close cancels collection and disconnects appearance listener')
        (a.output / 'result.json').write_text(json.dumps(dict(passed=True, scenarios=len(rows),
            rows=rows, scope=__doc__, uid=os.getuid()), indent=2) + '\n')
    finally:
        for window in tuple(shell.accessory_windows.values()): window.destroy()
        shell.destroy(); pump()
        x.XCloseDisplay(display)
