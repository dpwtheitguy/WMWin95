#!/usr/bin/env python3
"""Read actual GDK devices in the guest desktop; never changes input settings."""
import argparse,json
from pathlib import Path


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.output.exists():p.error('Choose a fresh input-source receipt')
    import gi
    gi.require_version('Gdk','3.0');gi.require_version('Gtk','3.0')
    from gi.repository import Gdk,Gtk
    Gtk.init([]);display=Gdk.Display.get_default()
    devices=[{'name':device.get_name(),'source':device.get_source().value_nick}
        for device in display.get_default_seat().get_slaves(Gdk.SeatCapabilities.ALL)]
    required=any(row=={'name':'QEMU QEMU USB Tablet','source':'mouse'}for row in devices)
    legacy=any(row['name']=='QEMU Virtio Tablet'for row in devices)
    report={'devices':devices,'gtk_touchscreen_mode':Gtk.Settings.get_default().get_property('gtk-touchscreen-mode'),
        'expected_mouse_present':required,'legacy_touch_device_present':legacy,
        'status':'pass'if required and not legacy else'fail',
        'scope':'Default development VM device contract; physical hover/drag and hardware-specific input remain separate tests.'}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report));return int(report['status']!='pass')


if __name__=='__main__':raise SystemExit(main())
