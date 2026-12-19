"""Guards for native evidence; portable fixtures do not establish fidelity."""
import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('explorer_ownership_gate',ROOT/'dev/check_explorer_font_ownership.py')
gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)


def controls():
    return [{'class':kind,'id':number,'visible':1,'font_hex':'fixture'} for kind,number in
            [('ReBarWindow32',40965),('ToolbarWindow32',0),('ToolbarWindow32',40960),
             ('ComboBoxEx32',41477),('msctls_statusbar32',40961)]]


class OwnershipEvidenceTests(unittest.TestCase):
    def test_hidden_favorites_toolbar_is_not_the_menu_owner(self):
        values=controls();values.append(dict(values[1],visible=0))
        self.assertEqual(set(gate.control_roles({'controls':values})),set(gate.ROLES))

    def test_missing_and_ambiguous_visible_owners_are_rejected(self):
        for values in (controls()[:-1],controls()+[dict(controls()[1])]):
            with self.subTest(values=values),self.assertRaises(ValueError):
                gate.control_roles({'controls':values})

    def test_restoration_requires_complete_run_equal_media_pixels_and_running(self):
        receipt={'done':{'complete':True}}
        restore=dict(loaded=True,dimensions_match=True,different_pixels=0,media_equal=True)
        status=dict(running=True,status='running')
        gate.capture_is_restored(receipt,restore,status)
        for field,value in [('loaded',False),('dimensions_match',False),('different_pixels',1),('media_equal',False)]:
            with self.subTest(field=field),self.assertRaises(ValueError):
                gate.capture_is_restored(receipt,dict(restore,**{field:value}),status)
        for bad in ({'running':False,'status':'paused'},{'running':True,'status':'paused'}):
            with self.assertRaises(ValueError):gate.capture_is_restored(receipt,restore,bad)
        with self.assertRaises(ValueError):gate.capture_is_restored({'done':{'complete':False}},restore,status)

    def test_preset_lifetime_matrix_rejects_holes_and_duplicates(self):
        cases=[dict(preset=i,lifetime=state)for i in range(13)for state in ('existing','reopened')]
        config=dict(schema=1,expected_states=26,cases=cases)
        gate.validate_cases(config)
        for rows in (cases[:-1],cases[:-1]+[cases[0]],cases+[cases[0]]):
            with self.assertRaises(ValueError):gate.validate_cases(dict(config,cases=rows))

    def test_pre_apply_selection_is_required_and_later_label_is_independent(self):
        versions=[dict(name='fixture',available=1,file_version=[4,0,0,950])]
        case=dict(name='Nature',lifetime='existing')
        meta=dict(dpi=96,bpp=8,lcid=1033,os=[4,0,1111],screen=[800,600],
                  versions=versions,requested='Nature',before_apply_selected='Nature',
                  selected='Later native label',checks=[0,0,0,0,0,0,1,1])
        gate.validate_state(meta,case,versions)
        for field in ('requested','before_apply_selected'):
            with self.assertRaises(ValueError):gate.validate_state(dict(meta,**{field:'Other'}),case,versions)
        with self.assertRaises(ValueError):gate.validate_state(dict(meta,checks=[1]*8),case,versions)

    def test_dpi_depth_release_locale_and_component_versions_cannot_inherit(self):
        versions=[];case=dict(name='Default',lifetime='reopened')
        meta=dict(dpi=96,bpp=8,lcid=1033,os=[4,0,1111],screen=[800,600],
                  versions=versions,requested='Default',before_apply_selected='Default')
        gate.validate_state(meta,case,versions)
        for field,value in [('dpi',120),('bpp',16),('lcid',1031),('os',[4,0,950]),
                            ('screen',[1280,720]),('versions',[{'name':'changed'}])]:
            with self.subTest(field=field),self.assertRaises(ValueError):
                gate.validate_state(dict(meta,**{field:value}),case,versions)

    def test_mutated_or_escaping_evidence_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);file=root/'capture.json';file.write_bytes(b'original')
            entry=dict(path=file.name,sha256=hashlib.sha256(b'original').hexdigest())
            self.assertEqual(gate.verify(root,entry),b'original')
            file.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'Changed native input'):gate.verify(root,entry)
            for name in ('../escape.json',str(file)):
                with self.assertRaises(ValueError):gate.verify(root,dict(entry,path=name))

    def test_symlink_cannot_replace_sealed_capture(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'capture').write_bytes(b'original');(root/'alias').symlink_to('capture')
            with self.assertRaises(ValueError):gate.verify(root,dict(path='alias',sha256=hashlib.sha256(b'original').hexdigest()))


if __name__=='__main__':unittest.main()
