import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'dev'))
from vm_input import pointing_devices


class VMInputTests(unittest.TestCase):
    def test_default_has_absolute_mouse_on_its_declared_virtual_bus(self):
        args=pointing_devices()
        self.assertEqual(args,['-device','qemu-xhci,id=win95mouseusb',
                               '-device','usb-tablet,id=win95abs,bus=win95mouseusb.0'])
        self.assertNotIn('virtio-tablet-pci',args)

    def test_old_snapshot_hardware_requires_explicit_mode(self):
        self.assertEqual(pointing_devices('legacy-virtio'),['-device','virtio-tablet-pci'])
        with self.assertRaises(ValueError):pointing_devices('physical-usb')
