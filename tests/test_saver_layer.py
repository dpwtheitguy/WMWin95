"""Lifecycle cases. Uses no Wine installation, X server, bus, or real settings."""
from pathlib import Path
import sys,threading,unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.apps.screensaver_host import ScreenSaverHost,SaverTasks

class Child:
    def __init__(self):
        self.exited=threading.Event()
    def poll(self):
        return 0 if self.exited.is_set() else None
    def wait(self):
        if not self.exited.wait(3):raise RuntimeError('test exit timeout')
        return 0

class Runtime:
    def __init__(self):
        self.child=None
        self.entered=threading.Event()
        self.allow=threading.Event()
    def prepare(self,identity):pass
    def launch(self,identity,mode):
        self.entered.set()
        if not self.allow.wait(3):raise RuntimeError('test launch timeout')
        self.child=Child()
        return self.child
    def stop(self):
        if self.child:self.child.exited.set()
    def close(self):self.stop()

class SaverLayerTests(unittest.TestCase):
    def host(self):
        h=ScreenSaverHost.__new__(ScreenSaverHost)
        h.idle=NS(process=None)
        h.tasks=NS(fullscreen_process=None,busy=False)
        h.closed=False
        h.shell=NS(taskbar_layer=Mock(),area=Mock())
        h.status='';h.request_waiting=False;h.session_mode='fullscreen'
        h.return_focus=True;h.restore_focus=Mock();h.listeners=[]
        return h
    def test_no_activity_for_status_only_or_preparing(self):
        h=self.host();h.status='Screen saver running.'
        self.assertFalse(h.fullscreen_active)
        h.status='Preparing screen saver...'
        self.assertFalse(h.fullscreen_active)
    def test_diagnostic_text_does_not_lose_live_child(self):
        h=self.host();p=Child();h.tasks.fullscreen_process=p
        h.changed('Ownership service unavailable.')
        self.assertTrue(h.fullscreen_active)
        p.exited.set()
        self.assertFalse(h.fullscreen_active)
    def test_worker_reports_only_launched_fullscreen(self):
        for mode in ('configure','fullscreen'):
            with self.subTest(mode=mode):
                runtime=Runtime();status=threading.Event()
                h=self.host();h.tasks=SaverTasks(runtime,changed=lambda text,error:status.set()if text in ('Screen saver running.','Screen saver settings are open.')else None)
                worker=h.tasks.submit('nature',mode)
                self.assertTrue(runtime.entered.wait(1))
                self.assertFalse(h.fullscreen_active)
                runtime.allow.set();self.assertTrue(status.wait(1))
                self.assertEqual(h.fullscreen_active,mode=='fullscreen')
                runtime.child.exited.set();worker.join(2)
                self.assertFalse(worker.is_alive());self.assertFalse(h.fullscreen_active)
    def test_stopped_during_launch_discards_stale_running_notification(self):
        rt=Runtime();calls=[];events=[]
        tasks=SaverTasks(rt,dispatch=calls.append,changed=lambda text,error:events.append(text))
        worker=tasks.submit('nature','fullscreen');self.assertTrue(rt.entered.wait(1))
        stop=tasks.stop();rt.allow.set();worker.join(2);stop.join(2)
        for cb in calls:cb()
        self.assertEqual(events,['Ready.'])
        self.assertIsNone(tasks.fullscreen_process)
        self.assertFalse(tasks.busy)
    def test_late_running_delivery_never_hides_for_dead_process(self):
        rt=Runtime();rt.allow.set();calls=[];queued=threading.Event()
        def queue(cb):
            calls.append(cb)
            if len(calls)==2:queued.set()
        h=self.host();h.tasks=SaverTasks(rt,dispatch=queue)
        worker=h.tasks.submit('nature','fullscreen');self.assertTrue(queued.wait(1))
        rt.child.exited.set();worker.join(2)
        for cb in calls:
            cb();self.assertFalse(h.fullscreen_active)
    def test_idle_detects_process_even_with_explicit_preparation(self):
        h=self.host();h.status='Preparing screen saver...';h.idle.process=Child()
        self.assertTrue(h.fullscreen_active)
        h.idle.process.exited.set();self.assertFalse(h.fullscreen_active)
    def test_idle_identity_even_when_previously_exited(self):
        h=self.host();h.idle.process=Child();h.idle.process.exited.set()
        with patch('gi.repository.GLib.idle_add')as enqueue:
            with h._observe_idle():h.idle.process=None
            enqueue.assert_called_once_with(h._sync_layer)
            h.shell.taskbar_layer.sync.assert_not_called()
            self.assertFalse(enqueue.call_args[0][0]())
            h.shell.taskbar_layer.sync.assert_called_once()
    def test_idle_no_process_change_no_new_owner_event(self):
        h=self.host();h.idle.process=Child()
        with patch('gi.repository.GLib.idle_add')as enqueue:
            with h._observe_idle():pass
            enqueue.assert_not_called()
    def test_idle_transition_schedules_even_on_error(self):
        h=self.host();h.idle.process=Child();h.idle.process.exited.set()
        with patch('gi.repository.GLib.idle_add')as enqueue:
            with self.assertRaisesRegex(RuntimeError,'stop failed'):
                with h._observe_idle():
                    h.idle.process=None
                    raise RuntimeError('stop failed')
            enqueue.assert_called_once_with(h._sync_layer)
    def test_destroyed_owner_ignores_queued_sync_or_late_failure(self):
        h=self.host();h.idle.process=Child();h.closed=True
        self.assertFalse(h.fullscreen_active)
        self.assertFalse(h._sync_layer())
        h.changed('The screen saver could not be started.',RuntimeError('not ready'))
        h.restore_focus.assert_not_called();h.shell.taskbar_layer.sync.assert_not_called()
        h.shell.area.queue_draw.assert_not_called()
    def test_terminal_failure_consumes_focus_request_once(self):
        h=self.host();h.changed('The screen saver could not be started.',OSError())
        self.assertFalse(h.return_focus);self.assertIsNone(h.session_mode)
        h.changed('Ready.')
        h.restore_focus.assert_called_once()
    def test_sync_is_direct_not_dependent_on_an_expose(self):
        h=self.host()
        h.changed('Screen saver running.')
        h.shell.taskbar_layer.sync.assert_called_once()
        h.shell.area.queue_draw.assert_called_once()
    def test_stop_failure_unblocks_task_and_reports_error(self):
        rt=Runtime();rt.stop=Mock(side_effect=RuntimeError('server failed'))
        calls=[];tasks=SaverTasks(rt,changed=lambda *a:calls.append(a))
        worker=tasks.stop();worker.join(1)
        self.assertFalse(tasks.busy);self.assertFalse(worker.is_alive())
        self.assertEqual(len(calls),1);self.assertIsInstance(calls[0][1],RuntimeError)


class FailedStopTests(unittest.TestCase):
    def started(self):
        runtime=Runtime();runtime.allow.set();running=threading.Event()
        def changed(text,error=None):
            if text=='Screen saver running.':running.set()
        tasks=SaverTasks(runtime,changed=changed)
        worker=tasks.submit('nature','fullscreen')
        self.assertTrue(running.wait(1))
        p=runtime.child
        self.assertIs(tasks.fullscreen_process,p)
        self.addCleanup(worker.join,2);self.addCleanup(p.exited.set)
        return runtime,tasks,p,worker
    def test_stop_failure_does_not_uncover_a_running_child(self):
        runtime,tasks,p,worker=self.started()
        runtime.stop=Mock(side_effect=RuntimeError('retained lease'))
        tasks.stop().join(1)
        self.assertFalse(tasks.busy);self.assertIsNone(p.poll())
        self.assertIs(tasks.fullscreen_process,p)
        p.exited.set();worker.join(1)
        self.assertIsNone(tasks.fullscreen_process)
    def test_replacement_does_not_uncover_while_stop_is_pending(self):
        runtime,tasks,p,worker=self.started()
        stopping=threading.Event();unblock=threading.Event()
        def stop():
            stopping.set()
            if not unblock.wait(2):raise RuntimeError('stop stalled')
            p.exited.set()
        runtime.stop=stop
        successor=tasks.submit('other',None)
        try:
            self.assertTrue(stopping.wait(1))
            self.assertIsNone(p.poll())
            self.assertIs(tasks.fullscreen_process,p)
        finally:
            unblock.set();worker.join(2);successor.join(2)
        self.assertIsNone(tasks.fullscreen_process)
    def test_idle_release_failure_retains_live_child(self):
        h=ScreenSaverHost.__new__(ScreenSaverHost);h.closed=False
        process=Child();h.idle=NS(process=process)
        with patch('gi.repository.GLib.idle_add')as enqueue:
            with self.assertRaisesRegex(RuntimeError,'still running'):
                with h._observe_idle():
                    h.idle.process=None
                    raise RuntimeError('still running')
            self.assertIs(h.idle.process,process)
            enqueue.assert_not_called()
if __name__=='__main__':unittest.main()
