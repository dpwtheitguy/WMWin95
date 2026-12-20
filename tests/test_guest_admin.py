"""Reviewed guest payload identity and cleanup under concurrent/failing calls."""
import importlib.util,json,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
SPEC=importlib.util.spec_from_file_location('guest_admin',Path(__file__).resolve().parents[1]/'dev/guest_admin.py')
MODULE=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(MODULE)


class GuestAdminTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);(self.root/'private/run').mkdir(parents=True)
        (self.root/'private/run/development-credentials.json').write_text(json.dumps({'password':'fixture-only'}))
        self.script=self.root/'reviewed.sh';self.script.write_bytes(b'set -eu\nprintf "%s\\n" "literal $() `text`"\n')
    def test_each_call_uses_its_own_exact_payload_and_cleans_only_its_path(self):
        with patch.object(MODULE.subprocess,'run')as run:
            MODULE.run(self.script,self.root);MODULE.run(self.script,self.root)
        calls=run.call_args_list;paths=[]
        for start in(0,3):
            upload,execute,cleanup=calls[start:start+3]
            path=upload.args[0][-1].split(' > ')[1];paths.append(path)
            self.assertRegex(path,r'^/home/developer/win95lx-reviewed-[0-9a-f]{32}\.sh$')
            self.assertEqual(upload.kwargs['input'],self.script.read_bytes())
            self.assertEqual(execute.args[0][-1],'sudo -S -p "" /bin/sh '+path)
            self.assertEqual(execute.kwargs['input'],b'fixture-only\n')
            self.assertEqual(cleanup.args[0][-1],'rm -f -- '+path)
            self.assertNotIn('fixture-only',str(execute.args))
        self.assertNotEqual(*paths)
    def test_remote_failure_preserves_error_and_attempts_cleanup(self):
        error=subprocess.CalledProcessError(2,['fixture'])
        with patch.object(MODULE.subprocess,'run',side_effect=[None,error,None])as run:
            with self.assertRaises(subprocess.CalledProcessError):MODULE.run(self.script,self.root)
        self.assertEqual(run.call_count,3);self.assertTrue(run.call_args.args[0][-1].startswith('rm -f -- '))
