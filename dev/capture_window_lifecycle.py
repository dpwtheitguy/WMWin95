#!/usr/bin/env python3
"""One-shot read-only X11 stack/focus/client evidence on an explicit display.

Owns its X connection, selects no events, sends no window commands. Record task
membership and physical input separately in the lifecycle actor receipt.
"""
import argparse
import ctypes as C
import json
import os
from pathlib import Path
import re
import subprocess
import time


def process_identity(pid):
    path = Path('/proc') / str(pid)
    try:
        # Parenthesized comm may contain spaces or closing parentheses.
        ticks = int((path/'stat').read_text().rsplit(')', 1)[1].split()[19])
        executable = (path/'exe').stat()
        return dict(pid=pid, start_ticks=ticks, exe_device=executable.st_dev,
                    exe_inode=executable.st_ino, exe_path=os.readlink(path/'exe'))
    except (OSError, ValueError, IndexError):
        return None


def root_observation(display):
    x = C.CDLL('libX11.so.6')
    D, W = C.c_void_p, C.c_ulong
    x.XOpenDisplay.argtypes = [C.c_char_p]; x.XOpenDisplay.restype = D
    x.XDefaultRootWindow.argtypes = [D]; x.XDefaultRootWindow.restype = W
    x.XGetInputFocus.argtypes = [D, C.POINTER(W), C.POINTER(C.c_int)]
    x.XQueryTree.argtypes = [D, W, C.POINTER(W), C.POINTER(W), C.POINTER(C.POINTER(W)), C.POINTER(C.c_uint)]
    x.XFree.argtypes = [D]; x.XCloseDisplay.argtypes = [D]
    connection = x.XOpenDisplay(display.encode())
    if not connection: raise RuntimeError('Cannot open requested X11 display')
    children = C.POINTER(W)()
    try:
        root = x.XDefaultRootWindow(connection); parent = W(); rr = W(); count = C.c_uint()
        if not x.XQueryTree(connection, root, C.byref(rr), C.byref(parent), C.byref(children), C.byref(count)):
            raise RuntimeError('Cannot observe root stacking')
        stack = [children[i] for i in range(count.value)]
        focus = W(); revert = C.c_int()
        x.XGetInputFocus(connection, C.byref(focus), C.byref(revert))
        return dict(root=root, root_stack_bottom_to_top=stack, focus=focus.value,
                    focus_revert=revert.value)
    finally:
        if children: x.XFree(children)
        x.XCloseDisplay(connection)


def capture(display, xids):
    env = dict(os.environ, DISPLAY=display)
    def command(argv):
        result = subprocess.run(argv, env=env, text=True, capture_output=True, timeout=5)
        return dict(command=argv, exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr)
    root = root_observation(display)
    root['properties'] = command(['xprop', '-root', '_NET_SUPPORTING_WM_CHECK', '_NET_CLIENT_LIST_STACKING', '_NET_ACTIVE_WINDOW', '_NET_WORKAREA'])
    windows = []
    for xid in xids:
        properties = command(['xprop', '-id', hex(xid), 'WM_STATE', '_NET_WM_STATE', '_NET_WM_PID', 'WM_CLASS', 'WM_TRANSIENT_FOR', '_NET_WM_WINDOW_TYPE'])
        info = command(['xwininfo', '-id', hex(xid), '-tree', '-stats'])
        match = re.search(r'_NET_WM_PID\(CARDINAL\)\s*=\s*(\d+)', properties['stdout'])
        windows.append(dict(xid=xid, properties=properties, info=info,
                            process_identity=process_identity(int(match[1])) if match else None))
    return dict(schema=1, monotonic_ns=time.monotonic_ns(), display=display, root=root,
                windows=windows, scope='Non-atomic observation only; PID properties are client supplied, not command authorization. WM absence and task membership require separate evidence.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--display', required=True)
    p.add_argument('--xid', type=lambda s: int(s, 0), action='append', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    if len(a.xid) > 64 or any(x <= 1 for x in a.xid): p.error('Specify1–64 real client XIDs')
    value = capture(a.display, a.xid)
    with a.output.open('x') as f: json.dump(value, f, indent=2); f.write('\n')
    print(json.dumps(dict(output=str(a.output), windows=len(value['windows']))))


if __name__ == '__main__': main()
