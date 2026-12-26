import json,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.desktop_enhancements import Enhancements,EnhancementController,read,activate,window_profile
from win95lx.shell.model import DesktopState
from win95lx.shell.start_menu import layout


class EnhancementsTests(unittest.TestCase):
    def test_independent_combinations_persist_and_reopen(self):
        with TemporaryDirectory()as tmp:
            path=Path(tmp)/'levels.json';effects=[]
            def apply(new,old):effects.append(new);return lambda:effects.append(old)
            controller=EnhancementController(path,apply)
            for ie4,plus in ((False,True),(True,False),(False,False),(True,True)):
                controller.pending=Enhancements(ie4,plus);controller.apply()
                self.assertEqual(read(path)[1],Enhancements(ie4,plus))
                self.assertEqual(EnhancementController(path,apply).applied,controller.applied)
            self.assertEqual(len(effects),4)
    def test_cancel_does_not_write_or_change_session(self):
        with TemporaryDirectory()as tmp:
            path=Path(tmp)/'levels.json'
            c=EnhancementController(path,lambda *_:self.fail('Unexpected effect'))
            c.pending=Enhancements(False,False);c.cancel();c.apply()
            self.assertFalse(path.exists());self.assertEqual(c.pending,Enhancements())
    def test_failed_save_restores_session_and_keeps_pending_edits(self):
        with TemporaryDirectory()as tmp:
            effects=[]
            def apply(new,old):effects.append(new);return lambda:effects.append(old)
            def denied(*_):raise PermissionError('Fixture write denied')
            c=EnhancementController(Path(tmp)/'levels.json',apply,denied);c.pending=Enhancements(False,False)
            with self.assertRaises(PermissionError):c.apply()
            self.assertEqual(effects,[Enhancements(False,False),Enhancements()])
            self.assertEqual(c.applied,Enhancements());self.assertEqual(c.pending,Enhancements(False,False))
    def test_stale_window_cannot_overwrite_newer_settings(self):
        with TemporaryDirectory()as tmp:
            path=Path(tmp)/'levels.json';a=EnhancementController(path,lambda *_:lambda:None);b=EnhancementController(path,lambda *_:self.fail('Stale effect'))
            a.pending=Enhancements(False,True);a.apply();b.pending=Enhancements(True,False)
            with self.assertRaisesRegex(ValueError,'changed'):b.apply()
            self.assertEqual(read(path)[1],a.applied)
    def test_reject_invalid_unknown_duplicate_and_redirected_settings(self):
        with TemporaryDirectory()as tmp:
            path=Path(tmp)/'levels.json'
            for value in ('{"schema":1,"ie4":0,"plus":true}','{"schema":1,"ie4":true,"plus":true,"extra":1}','{"schema":1,"ie4":true,"ie4":false,"plus":true}','[]','x'*4097):
                path.write_text(value)
                with self.assertRaises((ValueError,TypeError)):read(path)
            other=Path(tmp)/'redirect.json';other.write_text('{}');path.unlink();path.symlink_to(other)
            with self.assertRaises(ValueError):read(path)
    def test_classic_windows_hide_ie4_surfaces_and_restore_own_choices(self):
        state=DesktopState();state.open('computer');w=state.active;w.web_view=False
        window_profile(w,False);self.assertFalse(w.toolbar or w.address_bar or w.web_view)
        window_profile(w,False);window_profile(w,True)
        self.assertEqual((w.toolbar,w.address_bar,w.web_view),(True,True,False))
        state.ie4=False;state.open('control');self.assertFalse(state.active.ie4 or state.active.web_view)
    def test_plus_catalogue_visibility_is_independent_of_ie4(self):
        for ie4 in (False,True):
            shell=SimpleNamespace(state=DesktopState())
            activate(shell,Enhancements(ie4,False));self.assertNotIn('themes',[r[2]for r in shell._cpl_entries])
            self.assertIn('display',[r[2]for r in shell._cpl_entries])
            activate(shell,Enhancements(ie4,True));self.assertIn('themes',[r[2]for r in shell._cpl_entries])
    def test_switch_preserves_other_folder_selection(self):
        state=DesktopState();state.open('computer');selected=(state.active,'(C:)')
        shell=SimpleNamespace(state=state,item_selection=selected)
        activate(shell,Enhancements(False,False));self.assertEqual(shell.item_selection,selected)
        shell.item_selection=(state.active,'Desktop Themes')
        activate(shell,Enhancements(False,False));self.assertIsNone(shell.item_selection)
    def test_classic_start_menu_compacts_favorites_without_changing_action_ids(self):
        for small in (False,True):
            ie4,classic=layout(small),layout(small,False)
            self.assertEqual(classic.height,ie4.height-ie4.row_height)
            self.assertEqual(classic.row_top(0,2),ie4.row_top(0,1))
            self.assertEqual(classic.row_top(0,7),ie4.row_top(0,7)-ie4.row_height)

    def test_plus_removal_resets_metrics_and_rolls_back_provider_state(self):
        from unittest.mock import patch
        from win95lx.control_panel.desktop_enhancements import apply_to_shell
        with TemporaryDirectory()as tmp:
            class Provider:
                value='custom spacing'
                def snapshot(self):return self.value
                def apply(self,value):self.value=value
                def restore(self,value):self.value=value
            provider=Provider();path=Path(tmp)/'theme.json';path.write_bytes(b'original theme')
            controller=SimpleNamespace(providers={'metrics':provider},themes={'Windows Default':{'metrics':'factory spacing'}},pending=SimpleNamespace(components=('metrics',)),path=path,select=lambda *_:None,apply=lambda:None)
            shell=SimpleNamespace(state=DesktopState(),accessory_windows={})
            fake=SimpleNamespace(controller_for=lambda _:controller)
            with patch.dict(sys.modules,{'win95lx.apps.desktop_themes':fake}):
                undo=apply_to_shell(shell,Enhancements(False,False),Enhancements())
                self.assertEqual(provider.value,'factory spacing');self.assertFalse(shell.enhancements.plus)
                undo();self.assertEqual(provider.value,'custom spacing');self.assertEqual(path.read_bytes(),b'original theme')
                self.assertEqual(shell.enhancements,Enhancements())

    def test_open_theme_editor_blocks_removal_without_discarding_its_edits(self):
        from win95lx.control_panel.desktop_enhancements import apply_to_shell
        shell=SimpleNamespace(accessory_windows={'themes':object()},state=DesktopState())
        with self.assertRaisesRegex(ValueError,'Close Desktop Themes'):
            apply_to_shell(shell,Enhancements(True,False),Enhancements())
        self.assertIn('themes',shell.accessory_windows)

    def test_classic_file_menu_removes_web_commands_and_empty_separators(self):
        from win95lx.control_panel.desktop_enhancements import classic_file_rows
        rows=tuple(SimpleNamespace(command=name)if name else None for name in('open',None,'computer',None,'offline','close'))
        result=classic_file_rows(rows)
        self.assertEqual([row.command if row else None for row in result],['open',None,'close'])

if __name__=='__main__':unittest.main()
