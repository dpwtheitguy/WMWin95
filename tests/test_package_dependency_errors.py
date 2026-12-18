"""The real Vim Tiny base dependency refusal is useful and survives IPC."""
import json
import unittest
from unittest.mock import Mock
from types import SimpleNamespace
from win95lx.control_panel.package_service import DependencyBlocked,PackageEngine,parse_changes,error_response,response_error
from win95lx.control_panel.addremove_preferences import Catalogue,Programme,SetupError

class DependencyErrors(unittest.TestCase):
 def test_vim_tiny_plan_names_base_dependency_without_exposing_it_in_summary(self):
  with self.assertRaises(DependencyBlocked)as caught:
   parse_changes('Remv ubuntu-minimal [1.539.2]\nRemv vim-tiny [2:9.1.0016-1ubuntu7.22]\n',('vim-tiny',),False)
  error=caught.exception
  self.assertIn('base system',str(error));self.assertNotIn('ubuntu',str(error))
  self.assertEqual(error.details,{'requested':['vim-tiny'],'also_removed':['ubuntu-minimal'],'protected':['ubuntu-minimal']})
 def test_error_round_trip_retains_details_and_ordinary_errors_still_work(self):
  error=DependencyBlocked(('vim-tiny',),('ubuntu-minimal',))
  decoded=response_error(json.loads(json.dumps(error_response(error))))
  self.assertIsInstance(decoded,DependencyBlocked);self.assertEqual(decoded.details,error.details)
  self.assertEqual(str(response_error(error_response(SetupError('offline')))),'offline')
 def test_invalid_details_are_not_shown_as_trusted_package_information(self):
  bad=error_response(DependencyBlocked(('vim-tiny',),('ubuntu-minimal',)))
  bad['details']['also_removed']=['bad\nlabel']
  self.assertNotIsInstance(response_error(bad),DependencyBlocked)
 def test_other_dependency_refusal_is_distinct_from_base_protection(self):
  with self.assertRaises(DependencyBlocked)as caught:parse_changes('Remv helper [1]\nRemv demo [1]\n',('demo',),False)
  self.assertFalse(caught.exception.details['protected']);self.assertIn('Other installed programs',str(caught.exception))
 def test_refused_plan_never_creates_confirmation_or_job(self):
  engine=PackageEngine(Catalogue((),(Programme('vim','Vim Tiny',('vim-tiny',)),)),run=Mock(side_effect=[SimpleNamespace(returncode=0,stdout='db'),SimpleNamespace(returncode=0,stdout='Remv ubuntu-minimal [1.539.2]\nRemv vim-tiny [9]\n',stderr='')]))
  with self.assertRaises(DependencyBlocked):engine.plan('vim',False)
  self.assertFalse(engine.plans);self.assertFalse(engine.jobs)
