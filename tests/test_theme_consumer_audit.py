import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('theme_audit',ROOT/'tools/theme_consumer_audit.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)


def row(name):
    return dict(id=name,source='src/'+name+'.py',status='not_tested',required_regions=['body'],evidence=[])


class ThemeConsumerAuditTests(unittest.TestCase):
    def test_current_gui_registry_is_covered_but_does_not_claim_visual_acceptance(self):
        document=json.loads((ROOT/'config/theme-consumer-audit.json').read_text())
        before=json.dumps(document,sort_keys=True)
        report=audit.check(ROOT/'src',document)
        self.assertTrue(report['passed']);self.assertEqual(report['missing'],[])
        self.assertEqual(json.dumps(document,sort_keys=True),before)

    def test_new_window_or_dialog_without_audit_entry_fails(self):
        for code in ['class App(Gtk.Window): pass','def create(): return Gtk.Dialog()',
                     'class Sheet(PropertySheet): pass']:
            with tempfile.TemporaryDirectory()as temp:
                root=Path(temp);(root/'new.py').write_text(code)
                report=audit.check(root,dict(schema=1,consumers=[]))
                self.assertFalse(report['passed']);self.assertEqual(report['missing'],['src/new.py'])
                self.assertTrue(audit.check(root,dict(schema=1,consumers=[row('new')]))['passed'])

    def test_registered_factory_requires_coverage_even_without_static_window_constructor(self):
        with tempfile.TemporaryDirectory()as temp:
            root=Path(temp);registry=root/'win95lx/shell/accessories.py';registry.parent.mkdir(parents=True)
            registry.write_text("APPLICATIONS={'new':('new_app','create')}\n")
            gui=root/'win95lx/apps/new_app.py';gui.parent.mkdir(parents=True);gui.write_text('def create(): return factory()\n')
            report=audit.check(root,dict(schema=1,consumers=[]))
            self.assertEqual(report['missing'],['src/win95lx/apps/new_app.py'])
    def test_shared_combo_popup_subclass_needs_its_own_theme_evidence(self):
        with tempfile.TemporaryDirectory()as temp:
            root=Path(temp);(root/'new.py').write_text('class ReadOnly(ComboPopup): pass\n')
            report=audit.check(root,dict(schema=1,consumers=[]))
            self.assertFalse(report['passed']);self.assertEqual(report['missing'],['src/new.py'])
            self.assertTrue(audit.check(root,dict(schema=1,consumers=[row('new')]))['passed'])

    def test_non_gui_module_does_not_create_false_entry(self):
        with tempfile.TemporaryDirectory()as temp:
            root=Path(temp);(root/'maths.py').write_text('def add(a,b): return a+b\n')
            self.assertTrue(audit.check(root,dict(schema=1,consumers=[]))['passed'])

    def test_duplicate_invalid_path_and_unsubstantiated_status_are_rejected(self):
        with tempfile.TemporaryDirectory()as temp:
            root=Path(temp);(root/'app.py').write_text('class App(Gtk.Window): pass\n')
            for rows in [[row('app'),row('app')],[dict(row('app'),source='src/../app.py')],
                         [dict(row('app'),status='accepted')],[dict(row('app'),status='unknown')]]:
                with self.assertRaises(ValueError):audit.check(root,dict(schema=1,consumers=rows))

    def test_missing_or_redirected_source_cannot_claim_registered_coverage(self):
        with tempfile.TemporaryDirectory()as temp:
            root=Path(temp)
            with self.assertRaises(ValueError):audit.check(root,dict(schema=1,consumers=[row('app')]))
            (root/'real.py').write_text('pass\n');(root/'app.py').symlink_to('real.py')
            with self.assertRaises(ValueError):audit.check(root,dict(schema=1,consumers=[row('app')]))


if __name__=='__main__':unittest.main()
