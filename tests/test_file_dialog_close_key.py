"""Native common file dialogs treat Alt+F4 as Cancel,never Save/Open."""
import ast
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
ROOT=Path(__file__).resolve().parents[1]


def dispatch(key,state=0):
    tree=ast.parse((ROOT/'src/win95lx/apps/dialogs.py').read_text())
    cls=next(node for node in tree.body if isinstance(node,ast.ClassDef)and node.name=='FileDialog')
    method=next(node for node in cls.body if isinstance(node,ast.FunctionDef)and node.name=='handle_key')
    namespace={'Gdk':NS(KEY_Escape=0xff1b,KEY_F4=0xffc1,KEY_BackSpace=0xff08,ModifierType=NS(MOD1_MASK=8)),
               'Gtk':NS(ResponseType=NS(CANCEL=-6))}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[method],type_ignores=[])),'<actual-common-dialog-key>','exec'),namespace)
    responses=[]
    def forbidden(*unused):raise AssertionError('Cancel must not accept or navigate the file selection')
    owner=NS(response=responses.append,view=NS(has_focus=lambda:False),accept=forbidden,change_folder=forbidden)
    handled=namespace['handle_key'](owner,owner,NS(keyval=key,state=state))
    return handled,responses


class FileDialogCloseKey(unittest.TestCase):
    def test_alt_f4_cancels_exactly_once(self):self.assertEqual(dispatch(0xffc1,8),(True,[-6]))
    def test_shift_does_not_turn_alt_f4_into_accept(self):self.assertEqual(dispatch(0xffc1,8|1),(True,[-6]))
    def test_escape_still_cancels(self):self.assertEqual(dispatch(0xff1b),(True,[-6]))
    def test_plain_f4_is_available_to_the_field(self):self.assertEqual(dispatch(0xffc1),(False,[]))
    def test_control_f4_is_not_the_window_close_shortcut(self):self.assertEqual(dispatch(0xffc1,4),(False,[]))


if __name__=='__main__':unittest.main()
