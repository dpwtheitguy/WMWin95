"""Recycle sound follows completed empty operations and the applied scheme.

Execute the actual Shell handler with disposable collaborators; do not require
GTK or a running audio server for this outcome/routing regression.
"""
import ast
from pathlib import Path
import sys
from types import ModuleType,SimpleNamespace
import unittest
from unittest.mock import Mock,patch
ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/'src/win95lx/shell/app.py'
sys.path.insert(0,str(ROOT/'src'))
from win95lx.control_panel.sound_preferences import SoundPreferences
from win95lx.sound import play_event

class RecycleSoundOperations(unittest.TestCase):
    def invoke(self,command='empty',answer=1,entries=('a','b'),fail=()):
        records=[(key,Path('/disposable')/key,False)for key in entries]
        events=[]
        trash=Mock();trash.entries.return_value=records
        def delete(key):
            if key in fail:raise OSError('blocked')
            events.append('delete:'+key)
        trash.delete.side_effect=delete
        owner=SimpleNamespace(trash=trash,trash_selection={'a'},assets=Path('/assets'),area=Mock(),refresh_file_views=Mock())
        errors=Mock()
        def message(*args,**kwargs):
            if len(args)>3 and args[3]=='error':errors(*args,**kwargs)
            return answer
        dialogs=ModuleType('win95lx.apps.dialogs');dialogs.message_box=Mock(side_effect=message);dialogs.YES_NO=object()
        modal=ModuleType('win95lx.apps.menu_modal');modal.prepare_menu_modal=Mock()
        recycle=ModuleType('win95lx.apps.recycle_prompt');recycle.confirm_recycle=Mock(return_value=answer)
        tree=ast.parse(APP.read_text())
        shell=next(node for node in tree.body if isinstance(node,ast.ClassDef)and node.name=='Shell')
        method=next(node for node in shell.body if isinstance(node,ast.FunctionDef)and node.name=='trash_command')
        owner.events=events
        sound=Mock(side_effect=lambda *args:events.append('sound'));scope={'Gtk':SimpleNamespace(ResponseType=SimpleNamespace(YES=1,NO=0),MessageType=SimpleNamespace(ERROR='error',QUESTION='question',WARNING='warning')),'play_event':sound}
        exec(compile(ast.Module(body=[method],type_ignores=[]),'actual Shell.trash_command','exec'),scope)
        with patch.dict(sys.modules,{'win95lx.apps.dialogs':dialogs,'win95lx.apps.menu_modal':modal,'win95lx.apps.recycle_prompt':recycle}):scope['trash_command'](owner,command)
        return owner,sound,errors

    def test_successful_empty_requests_one_semantic_sound_after_all_deletes(self):
        owner,sound,_=self.invoke()
        self.assertEqual(owner.trash.delete.call_count,2)
        sound.assert_called_once_with(Path('/assets'),'EmptyRecycleBin')
        self.assertEqual(owner.events,['delete:a','delete:b','sound'])
        owner.refresh_file_views.assert_called_once()

    def test_cancel_keeps_files_and_is_silent(self):
        owner,sound,_=self.invoke(answer=0)
        owner.trash.delete.assert_not_called();sound.assert_not_called()
        owner.refresh_file_views.assert_not_called();self.assertEqual(owner.trash_selection,{'a'})

    def test_already_empty_is_silent(self):
        owner,sound,_=self.invoke(entries=())
        owner.trash.delete.assert_not_called();sound.assert_not_called()

    def test_all_deletes_failed_is_silent(self):
        owner,sound,error=self.invoke(fail=('a','b'))
        self.assertEqual(owner.trash.delete.call_count,2);sound.assert_not_called()
        self.assertEqual(error.call_count,2)

    def test_partial_completion_requests_one_sound_for_actual_deletion(self):
        owner,sound,error=self.invoke(fail=('a',))
        self.assertEqual(owner.trash.delete.call_count,2)
        sound.assert_called_once_with(Path('/assets'),'EmptyRecycleBin');error.assert_called_once()

    def test_selected_permanent_delete_does_not_impersonate_empty_command(self):
        owner,sound,_=self.invoke(command='delete')
        owner.trash.delete.assert_called_once_with('a');sound.assert_not_called()

    def test_restore_does_not_play_empty_sound(self):
        owner,sound,_=self.invoke(command='restore')
        owner.trash.restore.assert_called_once_with('a');owner.trash.delete.assert_not_called();sound.assert_not_called()

class RecycleSoundPlayback(unittest.TestCase):
    def test_windows95_default_routes_ding(self):
        self.assertEqual(SoundPreferences().events['EmptyRecycleBin'],'sound-ding.wav')
        with patch('win95lx.sound.preferences',return_value=SoundPreferences()),patch('win95lx.sound._player.play')as player:
            self.assertTrue(play_event(Path('/assets'),'EmptyRecycleBin'))
            player.assert_called_once_with(Path('/assets/sound-ding.wav'))

    def test_no_sounds_is_silent(self):
        with patch('win95lx.sound.preferences',return_value=SoundPreferences().select('No Sounds')),patch('win95lx.sound._player.play')as player:
            self.assertFalse(play_event(Path('/assets'),'EmptyRecycleBin'));player.assert_not_called()

    def test_custom_or_plus_mapping_is_used_without_default_fallback(self):
        prefs=SoundPreferences().assign('EmptyRecycleBin','/private/theme/Nature empty recycle bin.wav')
        with patch('win95lx.sound.preferences',return_value=prefs),patch('win95lx.sound._player.play')as player:
            self.assertTrue(play_event(Path('/assets'),'EmptyRecycleBin'))
            player.assert_called_once_with(Path('/private/theme/Nature empty recycle bin.wav'))

    def test_unavailable_audio_does_not_fail_file_operation_caller(self):
        with patch('win95lx.sound.preferences',return_value=SoundPreferences()),patch('win95lx.sound._player.play',side_effect=RuntimeError('No audio')):
            self.assertFalse(play_event(Path('/assets'),'EmptyRecycleBin'))

if __name__=='__main__':unittest.main()
