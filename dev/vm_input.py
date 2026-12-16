"""Development VM pointing devices; preserve mouse semantics for GTK controls."""


def pointing_devices(mode='usb'):
    if mode=='usb':
        return ['-device','qemu-xhci,id=win95mouseusb',
                '-device','usb-tablet,id=win95abs,bus=win95mouseusb.0']
    if mode=='legacy-virtio':
        # Recovery only: saved machines with this device need matching hardware.
        # Linux classifies it as a touchscreen, which suppresses GTK hover.
        return ['-device','virtio-tablet-pci']
    raise ValueError('Unknown VM pointing-device mode')
