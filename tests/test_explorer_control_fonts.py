"""Portable placement/asset guards; native fidelity is a separate captured gate."""
import copy,importlib.util,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('control_font_stager',ROOT/'tools/stage_explorer_control_fonts.py')
stager=importlib.util.module_from_spec(spec);spec.loader.exec_module(stager)
LABELS=json.loads((ROOT/'config/explorer-control-fonts-reference.json').read_text())['labels']


def samples():
    return [{'bpp':depth,'strings':[{'index':i,'glyphs':len(text),'gcp':1,
              'extent':[len(text),13],'dx':[1]*len(text)}for i,text in enumerate(LABELS)]}
            for depth in (1,32)]


class PlacementTests(unittest.TestCase):
    def test_italic_extension_has_one_exact_identity_and_one_plus_profile(self):
        config=json.loads((ROOT/'config/explorer-italic-header-reference.json').read_text())
        self.assertEqual(stager.qualification_shape(config),(1,True))
        for field,value in [('italic',False),('weight',700),('height',-13)]:
            bad=copy.deepcopy(config);bad['fonts'][0]['font'][field]=value
            with self.assertRaises(ValueError):stager.qualification_shape(bad)
        bad=copy.deepcopy(config);bad['profiles'].append(dict(bad['profiles'][0],name='classic'))
        with self.assertRaises(ValueError):stager.qualification_shape(bad)

    def test_legacy_manifest_shape_remains_twelve_faces_across_three_profiles(self):
        config=json.loads((ROOT/'config/explorer-control-fonts-reference.json').read_text())
        self.assertEqual(stager.qualification_shape(config),(12,False))
        config['kind']='unknown'
        with self.assertRaises(ValueError):stager.qualification_shape(config)

    def test_complete_context_independent_ascii_vector(self):
        self.assertEqual(stager.placement_vector(samples(),LABELS),[1]*95)

    def test_empty_or_partial_native_context_is_not_acceptance(self):
        for value in ([],samples()[:1]):
            with self.subTest(value=value),self.assertRaises(ValueError):stager.placement_vector(value,LABELS)
        value=samples();value[0]['strings'].pop()
        with self.assertRaises(ValueError):stager.placement_vector(value,LABELS)

    def test_single_context_spacing_difference_is_rejected(self):
        value=samples()
        for row in value[1]['strings']:
            for i,char in enumerate(LABELS[row['index']]):
                if char=='A':row['dx'][i]=2
            row['extent'][0]=sum(row['dx'])
        with self.assertRaisesRegex(ValueError,'contexts disagree'):stager.placement_vector(value,LABELS)

    def test_same_character_cannot_have_contextual_fixed_advances(self):
        value=samples();value[0]['strings'][0]['dx'][0]=2;value[0]['strings'][0]['extent'][0]+=1
        with self.assertRaisesRegex(ValueError,'Context-dependent'):stager.placement_vector(value,LABELS)

    def test_extent_and_glyph_count_must_both_match(self):
        for key in ('extent','glyphs','gcp'):
            value=samples();row=value[0]['strings'][0]
            if key=='extent':row[key][0]+=1
            else:row[key]=0
            with self.subTest(key=key),self.assertRaises(ValueError):stager.placement_vector(value,LABELS)

    def test_missing_printable_character_is_rejected(self):
        labels=[s.replace('~','|')for s in LABELS];value=samples()
        with self.assertRaisesRegex(ValueError,'ASCII coverage'):stager.placement_vector(value,labels)


if __name__=='__main__':unittest.main()
