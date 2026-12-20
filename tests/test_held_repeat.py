from unittest import TestCase
from win95lx.control_panel.held_repeat import HeldRepeat


class RepeatTests(TestCase):
    def setUp(self):
        self.calls=[];self.timers={};self.serial=0;self.delays=[]
        def schedule(delay,callback):
            self.serial+=1;self.timers[self.serial]=callback;self.delays.append(delay);return self.serial
        self.repeat=HeldRepeat(self.calls.append,schedule,lambda token:self.timers.pop(token,None))
    def tick(self):
        token=self.repeat.source;callback=self.timers.pop(token);self.assertFalse(callback())
    def test_initial_step_then_delayed_regular_repeat(self):
        self.repeat.start(1);self.assertEqual(self.calls,[1]);self.assertEqual(self.delays,[500])
        self.tick();self.tick();self.assertEqual(self.calls,[1,1,1]);self.assertEqual(self.delays,[500,100,100])
    def test_outside_pauses_and_return_resumes_existing_timer(self):
        self.repeat.start(-1);self.repeat.motion(False);self.tick();self.tick();self.assertEqual(self.calls,[-1])
        self.repeat.motion(True);self.tick();self.assertEqual(self.calls,[-1,-1]);self.assertEqual(self.delays[-1],100)
    def test_release_cancels_timer_and_returns_command_without_extra_step(self):
        self.repeat.start(1);self.assertEqual(self.repeat.stop(),1);self.assertEqual(self.calls,[1]);self.assertFalse(self.timers)
    def test_late_cancelled_callback_cannot_rearm_or_invoke(self):
        self.repeat.start(1);late=self.timers[self.repeat.source];self.repeat.stop();self.assertFalse(late());self.assertEqual(self.calls,[1]);self.assertFalse(self.timers)
    def test_replaced_hold_does_not_accept_previous_callback(self):
        self.repeat.start(1);late=self.timers[self.repeat.source];self.repeat.start(-1);late();self.assertEqual(self.calls,[1,-1]);self.assertEqual(len(self.timers),1)
    def test_owner_destroy_during_invoke_does_not_rearm(self):
        self.repeat.invoke=lambda value:self.repeat.close();self.repeat.start(1);self.assertTrue(self.repeat.closed);self.assertFalse(self.timers)
    def test_invoke_failure_cancels_repeat(self):
        self.repeat.start(1)
        def fail(value):raise OSError('Owner failed')
        self.repeat.invoke=fail
        with self.assertRaises(OSError):self.tick()
        self.assertIsNone(self.repeat.command);self.assertFalse(self.timers)
    def test_closed_owner_ignores_new_press(self):
        self.repeat.close();self.repeat.start(1);self.assertFalse(self.calls);self.assertFalse(self.timers)
    def test_elapsed_uses_monotonic_clock_and_does_not_reset_for_inside_motion(self):
        now=[10.];self.repeat.clock=lambda:now[0];self.repeat.start(1);now[0]=12.1
        self.repeat.motion(True);self.assertAlmostEqual(self.repeat.elapsed,2.1)
    def test_leave_and_return_reset_acceleration_without_restarting_repeat_delay(self):
        now=[10.];self.repeat.clock=lambda:now[0];self.repeat.start(1);now[0]=13.;self.repeat.motion(False)
        self.assertEqual(self.repeat.elapsed,0);now[0]=14.;self.repeat.motion(True);self.assertEqual(self.repeat.elapsed,0)
        now[0]=14.1;self.tick();self.assertEqual(self.delays,[500,100]);self.assertAlmostEqual(self.repeat.elapsed,.1)
    def test_stop_clears_elapsed_state(self):
        now=[10.];self.repeat.clock=lambda:now[0];self.repeat.start(1);now[0]=13.;self.repeat.stop()
        self.assertEqual(self.repeat.elapsed,0);self.assertIsNone(self.repeat.entered)
