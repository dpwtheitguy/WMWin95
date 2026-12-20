"""Caret scheduling/focus lifetime; native phase pixels are a separate gate."""
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.caret import CaretClock


class Scheduler:
    def __init__(self):self.next=0;self.pending={};self.delays=[];self.removed=[]
    def add(self,ms,callback):
        self.next+=1;self.pending[self.next]=callback;self.delays.append(ms);return self.next
    def remove(self,ident):self.removed.append(ident);self.pending.pop(ident,None)
    def fire(self):
        ident=next(iter(self.pending));callback=self.pending.pop(ident);return callback()


class ClockTests(unittest.TestCase):
    def setUp(self):
        self.active=False;self.interval=500;self.scheduler=Scheduler();self.paint=Mock()
        self.clock=CaretClock(lambda:self.active,lambda:self.interval,self.paint,self.scheduler.add,self.scheduler.remove)
    def test_inactive_refresh_never_schedules_or_reads_interval(self):
        self.clock.read_interval=Mock(side_effect=AssertionError('inactive preference read'))
        for _ in range(50):self.clock.refresh(reset=True)
        self.assertFalse(self.clock.visible);self.assertEqual(self.scheduler.pending,{})
        self.paint.assert_not_called()
    def test_active_phase_changes_once_per_interval_without_duplicate_sources(self):
        self.active=True;self.clock.refresh();self.assertTrue(self.clock.visible)
        for _ in range(20):self.clock.refresh()
        self.assertEqual(self.scheduler.delays,[500]);self.assertEqual(len(self.scheduler.pending),1)
        self.assertFalse(self.scheduler.fire());self.assertFalse(self.clock.visible)
        self.scheduler.fire();self.assertTrue(self.clock.visible)
        self.assertEqual(self.paint.call_count,3);self.assertEqual(len(self.scheduler.pending),1)
    def test_focus_loss_cancels_timer_and_hides_caret_immediately(self):
        self.active=True;self.clock.refresh();self.active=False;self.clock.refresh()
        self.assertFalse(self.clock.visible);self.assertIsNone(self.clock.source)
        self.assertEqual(len(self.scheduler.removed),1);self.assertEqual(self.scheduler.pending,{})
    def test_activity_and_preference_changes_reset_visible_phase_and_rate(self):
        self.active=True;self.clock.refresh();self.scheduler.fire();self.assertFalse(self.clock.visible)
        self.interval=200;self.clock.refresh(reset=True)
        self.assertTrue(self.clock.visible);self.assertEqual(self.scheduler.delays[-1],200)
        self.assertEqual(len(self.scheduler.pending),1)
        self.interval=0;self.clock.refresh();self.assertTrue(self.clock.visible)
        self.assertEqual(self.scheduler.pending,{})
    def test_late_callback_cannot_resurrect_replaced_or_closed_timer(self):
        self.active=True;self.clock.refresh();old=next(iter(self.scheduler.pending.values()))
        self.clock.refresh(reset=True);new=self.clock.source
        self.assertFalse(old());self.assertEqual(self.clock.source,new)
        self.clock.close();self.clock.close();self.assertFalse(old())
        self.assertEqual(self.scheduler.pending,{});self.assertFalse(self.clock.visible)
    def test_tick_observes_focus_loss_even_if_gtk_did_not_emit_a_signal(self):
        self.active=True;self.clock.refresh();self.active=False;self.scheduler.fire()
        self.assertEqual(self.scheduler.pending,{});self.assertFalse(self.clock.active)

    def test_menu_pause_preserves_both_phases_and_resumes_one_timer(self):
        for visible in(True,False):
            paused=[False];self.clock.is_paused=lambda:paused[0]
            self.active=True;self.clock.refresh(reset=True)
            if not visible:self.scheduler.fire()
            stale=next(iter(self.scheduler.pending.values()))
            paused[0]=True;self.clock.refresh()
            self.assertEqual(self.clock.visible,visible);self.assertEqual(self.scheduler.pending,{})
            self.assertFalse(stale());self.assertEqual(self.scheduler.pending,{})
            paused[0]=False;self.clock.refresh()
            self.assertEqual(self.clock.visible,visible);self.assertEqual(len(self.scheduler.pending),1)
            self.scheduler.fire();self.assertEqual(self.clock.visible,not visible)
            self.clock.stop()

    def test_paused_focus_loss_and_destroy_cannot_resume_a_stale_caret(self):
        self.active=True;self.clock.refresh();self.clock.is_paused=lambda:True
        self.clock.refresh();self.active=False;self.clock.refresh()
        self.assertFalse(self.clock.visible);self.assertEqual(self.scheduler.pending,{})
        self.clock.close();self.active=True;self.clock.refresh()
        self.assertFalse(self.clock.visible);self.assertEqual(self.scheduler.pending,{})


class Widget:
    def __init__(self):self.signals={};self.next=0;self.mapped=True
    def connect(self,name,callback):self.next+=1;self.signals[self.next]=(name,callback);return self.next
    def handler_is_connected(self,ident):return ident in self.signals
    def disconnect(self,ident):del self.signals[ident]
    def get_mapped(self):return self.mapped


class BindingTests(unittest.TestCase):
    def test_owned_popup_keeps_clock_then_dismissal_and_destroy_release_every_hook(self):
        import gi
        gi.require_version('Gtk','3.0')
        from win95lx.apps.entry_caret import EntryCaret
        settings=Widget();settings.get_property=lambda name:{'gtk-cursor-blink':True,'gtk-cursor-blink-time':1000}[name]
        owner=Widget();combo=Widget();entry=Widget();area=Widget();area.queue_draw=Mock()
        owner.is_active=lambda:False;owner.get_focus=lambda:entry
        scheduler=Scheduler()
        with patch('win95lx.apps.entry_caret.Gtk.grab_get_current',return_value=None),patch('win95lx.apps.entry_caret.Gtk.Settings.get_default',return_value=settings),patch('win95lx.apps.entry_caret.GLib.timeout_add',scheduler.add),patch('win95lx.apps.entry_caret.GLib.source_remove',scheduler.remove):
            caret=EntryCaret(owner,combo,entry,area);self.assertEqual(scheduler.pending,{})
            owner.win95_combo_popup=NS(finished=False,combo=combo,get_visible=lambda:True)
            caret.refresh();self.assertTrue(caret.visible);self.assertEqual(scheduler.delays,[500])
            owner.win95_combo_popup.finished=True;caret.refresh()
            self.assertFalse(caret.visible);self.assertEqual(scheduler.pending,{})
            owner.is_active=lambda:True;caret.refresh();self.assertEqual(len(scheduler.pending),1)
            caret.close();caret.close();self.assertEqual(scheduler.pending,{})
            self.assertTrue(all(not w.signals for w in(owner,entry,area,settings)))
            self.assertIsNone(combo.win95_entry_caret)

    def test_only_foreign_grab_pauses_entry_clock(self):
        import gi
        gi.require_version('Gtk','3.0')
        from win95lx.apps.entry_caret import EntryCaret
        owner=NS(win95_combo_popup=object());caret=NS(owner=owner)
        for grab,paused in((None,False),(owner.win95_combo_popup,False),(object(),True)):
            with patch('win95lx.apps.entry_caret.Gtk.grab_get_current',return_value=grab):
                self.assertEqual(EntryCaret.paused(caret),paused)
