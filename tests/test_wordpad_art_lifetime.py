"""Native lifetime operation contracts, separate from original pixel gates."""
from copy import deepcopy
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch
import cairo
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from win95lx.apps.theme_frame import RoleFrame
from win95lx.control_panel.theme_appearance import DEFAULT_COLORS
from win95lx.control_panel.system_colors import SystemColors
from win95lx.control_panel.wordpad_art import LifetimeFrame, device_rgb


def pixel(surface, x):
    surface.flush()
    value = struct.unpack_from('=I', surface.get_data(), x * 4)[0]
    return (value >> 16 & 255, value >> 8 & 255, value & 255)


class WordPadLifetime(unittest.TestCase):
    def frame(self):
        image = cairo.ImageSurface(cairo.FORMAT_RGB24, 3, 1)
        base = RoleFrame(image, (3, 1), bytes((15, 5, 254)), required_roles=(5, 15))
        return LifetimeFrame(base, bytes((254, 254, 18)), bytes((254, 5, 254)))

    def test_live_ink_change_preserves_birth_ink_and_xor(self):
        colors = deepcopy(DEFAULT_COLORS)
        colors['ButtonText'] = (0, 128, 0)
        born = SystemColors.prepare(colors, {})
        frame = self.frame()
        first = frame.surface(colors, True, state=born)
        self.assertEqual(pixel(first, 2), (0, 128, 0))
        colors['ButtonText'] = (255, 0, 0)
        current = SystemColors.prepare(colors, {}, born)
        live = frame.surface(colors, True, state=current)
        self.assertEqual(pixel(live, 2), (0, 128, 0))
        self.assertEqual(pixel(live, 1), pixel(first, 1))
        fresh = self.frame().surface(colors, True, state=current)
        self.assertEqual(pixel(fresh, 2), (255, 0, 0))
        self.assertNotEqual(pixel(live, 1), pixel(fresh, 1))

    def test_cached_custom_slot_resolves_through_current_palette(self):
        # Original causal evidence: stored ButtonFace slot9 changes from
        # Dangerous112 to the default palette's physical167,200,240.
        colors = deepcopy(DEFAULT_COLORS)
        colors.update(ButtonFace=(112, 112, 112), ButtonShadow=(72, 72, 72),
                      ButtonHilight=(184, 184, 184))
        born = SystemColors.prepare(colors, {})
        image = cairo.ImageSurface(cairo.FORMAT_RGB24, 1, 1)
        base = RoleFrame(image, (1, 1), bytes((15,)), required_roles=(15,))
        frame = LifetimeFrame(base, bytes((15,)), bytes((254,)))
        self.assertEqual(pixel(frame.surface(colors, True, state=born), 0), (112, 112, 112))
        default = SystemColors.prepare(DEFAULT_COLORS, {}, born)
        self.assertEqual(pixel(frame.surface(DEFAULT_COLORS, True, state=default), 0), (167, 200, 240))

    def test_cached_surface_keeps_complete_dynamic_coverage(self):
        colors = deepcopy(DEFAULT_COLORS)
        colors['ButtonText'] = (112, 112, 112)
        colors['ButtonFace'] = (112, 112, 112)
        state = SystemColors.prepare(colors, {})
        frame = self.frame()
        first = frame.surface(colors, True, state=state)
        coverage = frame.coverage
        self.assertIsNotNone(coverage)
        with patch.object(Path, 'read_bytes', side_effect=AssertionError('warm file I/O')):
            second = frame.surface(colors, True, state=state)
        self.assertIs(second, first)
        self.assertIs(frame.coverage, coverage)

    def test_unmeasured_middle_indices_are_explicitly_unqualified(self):
        with self.assertRaisesRegex(ValueError, 'middle'):
            device_rgb(SystemColors.prepare(DEFAULT_COLORS, {}), 240)

    def test_truecolor_does_not_claim_indexed_lifetime_acceptance(self):
        frame = self.frame()
        frame.surface(DEFAULT_COLORS, True)
        self.assertTrue(frame.unqualified_lifetime)
        frame.surface(DEFAULT_COLORS, True, state=SystemColors.prepare(DEFAULT_COLORS, {}))
        self.assertTrue(frame.unqualified_lifetime)

    def test_fringe_preserves_birth_ink_and_reuses_prepared_sprite(self):
        colors=deepcopy(DEFAULT_COLORS);colors['ButtonText']=(0,128,0)
        born=SystemColors.prepare(colors,{})
        base=self.frame().base
        frame=LifetimeFrame(base,bytes((254,254,18)),bytes((254,5,254)),[dict(rect=[0,1,3,1],birth_role=18)])
        frame.surface(colors,True,state=born);sprite=frame.extras[0]
        self.assertEqual((sprite.x,sprite.y),(0,1));self.assertEqual(pixel(sprite.surface,1),(0,128,0))
        colors['ButtonText']=(255,0,0);current=SystemColors.prepare(colors,{},born)
        frame.surface(colors,True,state=current);self.assertEqual(pixel(frame.extras[0].surface,1),(0,128,0))
        cached=frame.extras
        with patch.object(Path,'read_bytes',side_effect=AssertionError('warm I/O')):
            frame.surface(colors,True,state=current)
        self.assertIs(frame.extras,cached)
    def test_unbounded_or_invalid_fringe_cannot_load(self):
        for extra in (dict(rect=[0,1,4,1],birth_role=18),dict(rect=[0,1,3,1],birth_role=True),dict(rect=[0,100,3,1],birth_role=18)):
            with self.assertRaises(ValueError):
                LifetimeFrame(self.frame().base,bytes((254,254,18)),bytes((254,5,254)),[extra])
    def test_rejects_overlapping_or_wrong_size_operations(self):
        base = self.frame().base
        with self.assertRaisesRegex(ValueError, 'Overlapping'):
            LifetimeFrame(base, bytes((18, 254, 254)), bytes((5, 254, 254)))
        with self.assertRaisesRegex(ValueError, 'dimensions'):
            LifetimeFrame(base, b'', b'')


if __name__ == '__main__':
    unittest.main()


class WordPadMetricSelection(unittest.TestCase):
    def test_only_birth_variant_is_prepared_and_original_source_is_reused(self):
        from win95lx.control_panel.wordpad_art import control_names
        frames={'field.png':{},'other.png':{},'field13.png':dict(source='field.png',birth_scroll_width=13)}
        document=dict(frames=frames)
        self.assertEqual(control_names(document,16),('field.png','other.png'))
        self.assertEqual(control_names(document,13),('field13.png','other.png'))
        self.assertEqual(control_names(document,21),('field.png','other.png'))
        frames['field13.png']['birth_scroll_width']=14
        with self.assertRaisesRegex(ValueError,'metric variant'):control_names(document,13)
