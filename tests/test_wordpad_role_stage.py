"""Failure gates for source-bound WordPad preparation; not native acceptance."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import cairo

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools')]
from stage_wordpad_roles import stage


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def png(path, width, height, colors):
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, width, height)
    ctx = cairo.Context(surface)
    for x, y, value in colors:
        ctx.set_source_rgb(*(channel / 255 for channel in value))
        ctx.rectangle(x, y, 1, 1)
        ctx.fill()
    surface.write_to_png(str(path))


class WordPadStageGuards(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root / 'assets'
        self.output.mkdir()
        self.reference = self.root / 'reference.json'
        # Deliberately synthetic unit data. Actual reference pixels are gated
        # separately against the sealed original-VM capture packets.
        self.vectors = [
            [(i, i + 25, i + 50) for i in range(25)],
            [(i * 8, 0, 0) for i in range(25)],
            [(0, i * 8, 8) for i in range(25)],
        ]
        # Use only VGA fixed colors so physical palette rounding is invariant.
        from win95lx.control_panel.display_preferences import VGA
        self.vectors[0][5] = VGA[15]
        self.vectors[1][5] = VGA[1]
        self.vectors[2][5] = VGA[2]
        self.vectors[0][15] = VGA[7]
        self.vectors[1][15] = VGA[3]
        self.vectors[2][15] = VGA[4]
        png(self.output / 'control.png', 2, 1,
            [(0, 0, self.vectors[0][5]), (1, 0, self.vectors[0][15])])
        self.spec = {'schema': 1, 'scope': 'synthetic unit fixture', 'pins': {},
                     'references': {}, 'items': {'control.png': {
                         'source_sha256': sha(self.output / 'control.png'),
                         'size': [2, 1], 'required_roles': [5, 15], 'profiles': {}}}}
        for profile in ('classic', 'ie4', 'plus'):
            states = {}
            for n, label in enumerate(('stock', 'first', 'second')):
                image = self.root / (profile + '-' + label + '.png')
                png(image, 800, 600,
                    [(80, 65, self.vectors[n][5]), (81, 65, self.vectors[n][15])])
                metadata = self.root / (profile + '-' + label + '.json')
                metadata.write_text(json.dumps({
                    'screen': [800, 600], 'window': [80, 65, 600, 411],
                    'bpp': 8, 'dpi': 96, 'lcid': 1033, 'os': [4, 0, 1111],
                    'colors': [r | g << 8 | b << 16 for r, g, b in self.vectors[n]],
                }))
                states[label] = {'image': image.name, 'image_sha256': sha(image),
                                 'metadata': metadata.name, 'metadata_sha256': sha(metadata)}
            self.spec['references'][profile] = states
            self.spec['items']['control.png']['profiles'][profile] = {
                'reference': profile, 'origin': [80, 65]}
        self.save()

    def save(self):
        self.reference.write_text(json.dumps(self.spec))

    def run_stage(self):
        self.save()
        return stage(self.output, project_root=self.root, reference=self.reference)

    def test_complete_source_bound_set(self):
        self.assertEqual(len(self.run_stage()), 2)
        data = json.loads((self.output / 'wordpad-color-roles.json').read_text())
        self.assertEqual(len(data['frames']['control.png']['native_profiles']), 3)

    def test_metric_variant_binds_original_source_and_requires_native_metrics(self):
        import struct
        entry = self.spec['items'].pop('control.png')
        entry.update(source='control.png', birth_scroll_width=13)
        self.spec['items']['control-scroll13.png'] = entry
        for states in self.spec['references'].values():
            for row in states.values():
                path = self.root / row['metadata']
                data = json.loads(path.read_text())
                ncm = bytearray(340)
                struct.pack_into('<2i', ncm, 8, 13, 13)
                data['ncm_hex'] = ncm.hex()
                path.write_text(json.dumps(data))
                row['metadata_sha256'] = sha(path)
        self.run_stage()
        data = json.loads((self.output / 'wordpad-color-roles.json').read_text())
        self.assertEqual(data['frames']['control-scroll13.png']['source'], 'control.png')
        self.assertFalse((self.output / 'control-scroll13.png').exists())
        row = self.spec['references']['ie4']['first']
        path = self.root / row['metadata']
        data = json.loads(path.read_text())
        ncm = bytearray.fromhex(data['ncm_hex'])
        struct.pack_into('<i', ncm, 8, 16)
        data['ncm_hex'] = ncm.hex()
        path.write_text(json.dumps(data))
        row['metadata_sha256'] = sha(path)
        before = (self.output / 'wordpad-color-roles.json').read_bytes()
        with self.assertRaisesRegex(ValueError, 'birth scroll metrics'):
            self.run_stage()
        self.assertEqual((self.output / 'wordpad-color-roles.json').read_bytes(), before)

    def test_changed_source_cannot_reuse_old_roles(self):
        self.run_stage()
        catalog = (self.output / 'wordpad-color-roles.json').read_bytes()
        (self.output / 'control.png').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'reference changed'):
            self.run_stage()
        self.assertEqual((self.output / 'wordpad-color-roles.json').read_bytes(), catalog)

    def test_native_hash_change_holds_publication(self):
        entry = self.spec['references']['ie4']['second']
        (self.root / entry['image']).write_bytes(b'corrupt')
        with self.assertRaisesRegex(ValueError, 'reference changed'):
            self.run_stage()
        self.assertFalse((self.output / 'wordpad-color-roles.json').exists())
        self.assertFalse((self.output / 'control.roles.zlib').exists())

    def test_missing_profile_does_not_inherit_other_evidence(self):
        del self.spec['items']['control.png']['profiles']['plus']
        del self.spec['references']['plus']
        with self.assertRaisesRegex(ValueError, 'Missing independent'):
            self.run_stage()
        self.assertFalse((self.output / 'control.roles.zlib').exists())

    def test_mismatched_capture_conditions_hold_publication(self):
        entry = self.spec['references']['classic']['first']
        path = self.root / entry['metadata']
        data = json.loads(path.read_text())
        data['dpi'] = 120
        path.write_text(json.dumps(data))
        entry['metadata_sha256'] = sha(path)
        with self.assertRaisesRegex(ValueError, 'conditions'):
            self.run_stage()
        self.assertFalse((self.output / 'wordpad-color-roles.json').exists())

    def test_ambiguous_role_vectors_are_rejected(self):
        for label in ('first', 'second'):
            entry = self.spec['references']['classic'][label]
            path = self.root / entry['metadata']
            data = json.loads(path.read_text())
            data['colors'][6] = data['colors'][5]
            path.write_text(json.dumps(data))
            entry['metadata_sha256'] = sha(path)
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            self.run_stage()
        self.assertFalse((self.output / 'control.roles.zlib').exists())


if __name__ == '__main__':
    unittest.main()
