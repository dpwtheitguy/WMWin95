# Virtual mouse classification and actual input acceptance

The former development VM used `virtio-tablet-pci`. In its real desktop session,
GDK classified **QEMU Virtio Tablet as TOUCHSCREEN**, while XTest was MOUSE.
`gtk-touchscreen-mode` was false, so that global setting did not expose the
device-dependent behavior. Calculator menus remained on Edit while the real
pointer hovered View/Help, even though source-identical XTest checks passed.

GTK documents dynamic touchscreen handling using the event's source device;
hover cannot be assumed from the deprecated global setting. See the
[GTK property documentation](https://docs.gtk.org/gtk3/property.Settings.gtk-touchscreen-mode.html).
The source/device discrepancy was reproduced and measured, not inferred solely
from this documentation.

QEMU's virtual USB tablet provides absolute positioning without capturing the
host pointer; see its [USB documentation](https://www.qemu.org/docs/master/system/devices/usb.html).
A controlled hotplug proved that this guest classifies **QEMU USB Tablet as
MOUSE**. Selecting it immediately restored real heading hover. The permanent
launcher now supplies a virtual XHCI controller and USB tablet; no host USB
device is passed through. The VM was shut down cleanly and cold-booted with
only the new pointing configuration. No package, host input policy, mixer or
laptop volume was changed.

`dev/check_input_source.py`, run as the actual non-admin desktop user after that
boot, passes: USB mouse present, legacy touch device absent. Receipt:
`private/calculator-delivery-20261216/cold-input-source.json`. QMP identifies the
active absolute HID tablet. Physical guest menu hover/held-copy/outside-cancel
screenshots are retained as `usb-*.png`; Minesweeper's corresponding real-device
checks and restored state comparisons are under
`private/minesweeper-delivery-20261216/`.

Two `test_vm_input.py` tests pin the default virtual device/bus wiring and require
explicit selection of old hardware. `dev/start_xubuntu.py --pointer legacy-virtio`
exists for recovering old snapshots that require their original device layout;
it is not the accepted current mouse configuration. New checkpoints must match
the USB layout. The focus skill and visual-regression workflow now distinguish
source identity, actual device class and physical gesture evidence. Validation
does not force real hardware touchscreens into mouse mode.

This accepts the development guest's mouse configuration and recorded gestures,
not every physical laptop, fractional viewer scale or input device. The separate
generic-accessory Ctrl+Esc/focus behavior remains its own feature gate.
