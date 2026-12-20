"""Wine cleanup is scoped to the temporary display's own prefixes."""
from pathlib import Path
import tempfile,unittest,subprocess
from unittest.mock import patch
from dev import owned_x11 as owned

class FixtureWineOwnership(unittest.TestCase):
    def test_no_prefix_does_not_issue_server_commands(self):
        with tempfile.TemporaryDirectory(prefix='win95lx-owned-x11-')as td,patch.object(owned.subprocess,'run')as run:
            owned.stop_fixture_wine(td);run.assert_not_called()
    def test_only_owned_nested_prefix_is_stopped_and_waited(self):
        with tempfile.TemporaryDirectory(prefix='win95lx-owned-x11-')as td,patch.object(owned.shutil,'which',return_value='/usr/bin/wineserver'),patch.object(owned.subprocess,'run')as run:
            prefix=Path(td)/'HOME/.local/share/savers/group/prefix';prefix.mkdir(parents=True);owned.stop_fixture_wine(td)
            self.assertEqual([v.args[0]for v in run.call_args_list],[['/usr/bin/wineserver','-k'],['/usr/bin/wineserver','-w']])
            self.assertTrue(all(v.kwargs['env']['WINEPREFIX']==str(prefix)and v.kwargs['check']and v.kwargs['timeout']==8 for v in run.call_args_list))
    def test_redirected_prefix_is_rejected_without_a_command(self):
        with tempfile.TemporaryDirectory(prefix='win95lx-owned-x11-')as td,tempfile.TemporaryDirectory()as external,patch.object(owned.subprocess,'run')as run:
            (Path(td)/'prefix').symlink_to(external,target_is_directory=True)
            with self.assertRaises(ValueError):owned.stop_fixture_wine(td)
            run.assert_not_called()
    def test_unowned_location_is_rejected(self):
        with tempfile.TemporaryDirectory()as td,patch.object(owned.subprocess,'run')as run:
            with self.assertRaises(ValueError):owned.stop_fixture_wine(td)
            run.assert_not_called()
    def test_failed_server_shutdown_is_not_hidden(self):
        with tempfile.TemporaryDirectory(prefix='win95lx-owned-x11-')as td,patch.object(owned.shutil,'which',return_value='/usr/bin/wineserver'),patch.object(owned.subprocess,'run',side_effect=subprocess.CalledProcessError(1,'wineserver',stderr='shutdown failed')):
            (Path(td)/'prefix').mkdir()
            with self.assertRaises(subprocess.CalledProcessError):owned.stop_fixture_wine(td)

    def test_already_stopped_server_still_requires_successful_wait(self):
        with tempfile.TemporaryDirectory(prefix='win95lx-owned-x11-')as td,patch.object(owned.shutil,'which',return_value='/usr/bin/wineserver'),patch.object(owned.subprocess,'run',side_effect=[subprocess.CalledProcessError(1,'wineserver',output='',stderr=''),None])as run:
            (Path(td)/'prefix').mkdir();owned.stop_fixture_wine(td)
            self.assertEqual([call.args[0][-1]for call in run.call_args_list],['-k','-w'])
    def test_failed_wait_after_no_server_is_not_accepted(self):
        with tempfile.TemporaryDirectory(prefix='win95lx-owned-x11-')as td,patch.object(owned.shutil,'which',return_value='/usr/bin/wineserver'),patch.object(owned.subprocess,'run',side_effect=[subprocess.CalledProcessError(1,'wineserver',output='',stderr=''),subprocess.CalledProcessError(1,'wineserver',output='',stderr='')]):
            (Path(td)/'prefix').mkdir()
            with self.assertRaises(subprocess.CalledProcessError):owned.stop_fixture_wine(td)
    def test_other_silent_shutdown_status_is_not_accepted(self):
        with tempfile.TemporaryDirectory(prefix='win95lx-owned-x11-')as td,patch.object(owned.shutil,'which',return_value='/usr/bin/wineserver'),patch.object(owned.subprocess,'run',side_effect=subprocess.CalledProcessError(2,'wineserver',output='',stderr='')):
            (Path(td)/'prefix').mkdir()
            with self.assertRaises(subprocess.CalledProcessError):owned.stop_fixture_wine(td)

if __name__=='__main__':unittest.main()
