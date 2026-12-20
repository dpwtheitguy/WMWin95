"""Exercise the existing sound worker lifecycle with silent owned subprocesses."""
import os
import select
import subprocess
import sys
import unittest
from win95lx.sound import SoundPlayer


@unittest.skipUnless(os.name=='posix','Win95LX Linux process lifecycle')
class SoundProcessLifecycle(unittest.TestCase):
    def child(self,code):
        process=subprocess.Popen([sys.executable,'-I','-B','-c',code],
                                 stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL)
        def finish():
            if process.poll()is None:process.kill()
            process.wait(timeout=2)
            process.stdout.close()
        self.addCleanup(finish)
        return process

    def ready(self,process):
        self.assertTrue(select.select([process.stdout],[],[],2)[0],'Owned worker did not start')
        self.assertEqual(process.stdout.readline(),b'ready\n')

    def test_stop_terminates_and_reaps_a_running_worker(self):
        process=self.child("import time;print('ready',flush=True);time.sleep(10)")
        self.ready(process);player=SoundPlayer();player.process=process
        self.assertTrue(player.playing);player.stop()
        self.assertIsNotNone(process.returncode);self.assertIsNone(player.process)
        self.assertFalse(player.playing)

    def test_stop_kills_and_reaps_a_worker_ignoring_terminate(self):
        process=self.child("import signal,time;signal.signal(signal.SIGTERM,signal.SIG_IGN);print('ready',flush=True);time.sleep(10)")
        self.ready(process);player=SoundPlayer();player.process=process;player.stop()
        self.assertEqual(process.returncode,-9);self.assertIsNone(player.process)

    def test_stop_after_natural_exit_is_repeatable(self):
        process=self.child('pass');process.wait(timeout=2)
        player=SoundPlayer();player.process=process;player.stop();player.stop()
        self.assertEqual(process.returncode,0);self.assertIsNone(player.process)

    def test_immediate_worker_completion_does_not_break_stop(self):
        for unused in range(8):
            process=self.child('pass');player=SoundPlayer();player.process=process
            player.stop();self.assertIsNotNone(process.returncode);self.assertIsNone(player.process)


if __name__=='__main__':unittest.main()
