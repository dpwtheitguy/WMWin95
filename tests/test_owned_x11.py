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



class PrivateSessionEnvironment(unittest.TestCase):
    def test_inherited_user_bus_runtime_and_session_are_replaced(self):
        from unittest.mock import Mock
        import os,stat
        server=Mock(pid=12345)
        def execute(args,**kwargs):
            env=kwargs['env'];self.assertEqual(args[:2],['/usr/bin/dbus-run-session','--'])
            self.assertNotIn('DBUS_SESSION_BUS_ADDRESS',env);self.assertNotIn('SESSION_MANAGER',env)
            self.assertNotIn('DBUS_STARTER_ADDRESS',env)
            for name in('HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME','XDG_DATA_HOME','XDG_RUNTIME_DIR'):
                path=Path(env[name]);self.assertIn('win95lx-owned-x11-',str(path));self.assertEqual(stat.S_IMODE(path.stat().st_mode),0o700)
        environment={'DBUS_SESSION_BUS_ADDRESS':'unix:path=/run/user/actual/bus','XDG_RUNTIME_DIR':'/run/user/actual','SESSION_MANAGER':'actual-session','DBUS_STARTER_ADDRESS':'actual-starter'}
        with patch.dict(os.environ,environment),patch.object(owned.shutil,'which',side_effect=lambda name:'/usr/bin/'+name),patch.object(owned.subprocess,'Popen',return_value=server),patch.object(owned.select,'select',return_value=([1],[],[])),patch.object(owned.os,'read',return_value=b'99\n'),patch.object(owned.subprocess,'run',side_effect=execute):
            owned.run(__file__,[],timeout=3)
        server.terminate.assert_called_once();server.wait.assert_called_once()
    def test_child_failure_still_stops_owned_display(self):
        from unittest.mock import Mock
        server=Mock(pid=12345)
        with patch.object(owned.shutil,'which',side_effect=lambda name:'/usr/bin/'+name),patch.object(owned.subprocess,'Popen',return_value=server),patch.object(owned.select,'select',return_value=([1],[],[])),patch.object(owned.os,'read',return_value=b'99\n'),patch.object(owned.subprocess,'run',side_effect=subprocess.CalledProcessError(1,'fixture')):
            with self.assertRaises(subprocess.CalledProcessError):owned.run(__file__,[],timeout=3)
        server.terminate.assert_called_once();server.wait.assert_called_once()

if __name__=='__main__':unittest.main()
