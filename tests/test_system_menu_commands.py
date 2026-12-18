"""Control-menu mnemonics use the live window's enabled command profile."""
import unittest
from win95lx.shell.system_menu import COMMANDS,MNEMONIC_INDEXES,action_for_mnemonic,options

class SystemMenuCommands(unittest.TestCase):
 def test_rendered_underlines_share_the_command_registry(self):
  for _,label,mnemonic in COMMANDS:
   self.assertEqual(label[MNEMONIC_INDEXES[label]].casefold(),mnemonic)
 def rows(self,**profile):
  self.window=object()
  return [(label,('system-command',self.window,command) if enabled else None)
          for command,label,_,enabled in options(**profile)]
 def test_normal_resizable_commands_and_uppercase(self):
  rows=self.rows(resizable=True,minimizable=True,maximized=False)
  for key,command in [('m','move'),('s','size'),('n','minimize'),('x','maximize'),('c','close')]:
   for letter in (key,key.upper()):
    self.assertEqual(action_for_mnemonic(rows,letter),('system-command',self.window,command))
  self.assertIsNone(action_for_mnemonic(rows,'r'))
 def test_maximized_profile_rejects_disabled_commands(self):
  rows=self.rows(resizable=True,minimizable=True,maximized=True)
  for key in ('m','s','x'):self.assertIsNone(action_for_mnemonic(rows,key))
  self.assertEqual(action_for_mnemonic(rows,'r')[2],'restore')
 def test_fixed_sheet_cannot_size_minimize_or_maximize(self):
  rows=self.rows(resizable=False,minimizable=False,maximized=False)
  for key in ('r','s','n','x'):self.assertIsNone(action_for_mnemonic(rows,key))
  self.assertEqual(action_for_mnemonic(rows,'m')[2],'move')
  self.assertEqual(action_for_mnemonic(rows,'c')[2],'close')
 def test_unknown_keys_and_unrelated_menu_rows_do_not_dispatch(self):
  rows=[None,('Close',('close',object()))]
  for key in ('c','Escape','F4','',None,'z'):self.assertIsNone(action_for_mnemonic(rows,key))
