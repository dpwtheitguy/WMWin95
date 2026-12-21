import os
from pathlib import Path
import select
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'dev'))
from reference_capture_signals import RestorationSignals


class ReferenceSignalsTests(unittest.TestCase):
    def test_real_interrupts_unwind_and_repeated_signals_do_not_interrupt_recovery(self):
        for trigger in (signal.SIGTERM, signal.SIGINT):
            with self.subTest(trigger=trigger):
                self.interrupt_flow(trigger)

    def interrupt_flow(self, trigger):
        with TemporaryDirectory() as folder:
            target = Path(folder)/'restored'
            program = '''
import signal,time,sys
from pathlib import Path
from reference_capture_signals import RestorationSignals,CaptureInterrupted
with RestorationSignals() as guard:
    try:
        try:
            print('ready',flush=True)
            while True:signal.pause()
        except CaptureInterrupted:
            print('unwinding',flush=True)
            time.sleep(.15)
            raise
    finally:
        guard.begin_restore()
        print('restoring',flush=True)
        time.sleep(.2)
        Path(sys.argv[1]).write_text('verified recovery finished')
'''
            p = subprocess.Popen([sys.executable, '-B', '-c', program, str(target)],
                env={**os.environ, 'PYTHONPATH': str(ROOT/'dev')},
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                self.assertTrue(select.select([p.stdout], [], [], 5)[0])
                self.assertEqual(p.stdout.readline().strip(), 'ready')
                p.send_signal(trigger)
                self.assertTrue(select.select([p.stdout], [], [], 5)[0])
                self.assertEqual(p.stdout.readline().strip(), 'unwinding')
                p.send_signal(signal.SIGTERM);p.send_signal(signal.SIGINT)
                self.assertTrue(select.select([p.stdout], [], [], 5)[0])
                self.assertEqual(p.stdout.readline().strip(), 'restoring')
                p.send_signal(signal.SIGTERM);p.send_signal(signal.SIGINT)
                _, err = p.communicate(timeout=5)
                self.assertEqual(p.returncode, 1)
                self.assertIn('CaptureInterrupted', err)
                self.assertTrue(err.strip().endswith(signal.Signals(trigger).name))
                self.assertEqual(target.read_text(), 'verified recovery finished')
            finally:
                if p.poll() is None:p.kill();p.wait(timeout=5)
                p.stdout.close();p.stderr.close()

    def test_exception_and_restoration_phase_preserve_callers_handlers(self):
        before = {sig: signal.getsignal(sig) for sig in (signal.SIGTERM, signal.SIGINT)}
        with self.assertRaisesRegex(ValueError, 'work failed'):
            with RestorationSignals() as guard:
                try:raise ValueError('work failed')
                finally:
                    guard.begin_restore()
                    self.assertTrue(all(signal.getsignal(sig)==signal.SIG_IGN for sig in before))
        self.assertEqual({sig: signal.getsignal(sig) for sig in before}, before)

    def test_custom_handler_is_restored(self):
        def prior(*_):pass
        old = signal.signal(signal.SIGTERM, prior)
        try:
            with RestorationSignals():self.assertNotEqual(signal.getsignal(signal.SIGTERM), prior)
            self.assertIs(signal.getsignal(signal.SIGTERM), prior)
        finally:signal.signal(signal.SIGTERM, old)

    def test_inactive_restore_and_nested_reentry_are_rejected(self):
        guard = RestorationSignals()
        with self.assertRaises(RuntimeError):guard.begin_restore()
        with guard:
            with self.assertRaises(RuntimeError):guard.__enter__()
        guard.close()
        with self.assertRaises(RuntimeError):guard.begin_restore()
