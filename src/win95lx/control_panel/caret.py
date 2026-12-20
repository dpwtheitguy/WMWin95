"""Event-driven caret phase; no timer exists for an inactive edit control."""


class CaretClock:
    def __init__(self,active,interval,repaint,schedule,cancel,paused=lambda:False):
        self.is_active=active;self.read_interval=interval;self.repaint=repaint
        self.schedule=schedule;self.cancel=cancel;self.is_paused=paused;self.paused=False
        self.active=False;self.visible=False;self.interval=0
        self.source=None;self.generation=0;self.closed=False

    def stop(self):
        self.generation+=1
        if self.source is not None:self.cancel(self.source);self.source=None

    def refresh(self,*,reset=False):
        if self.closed:return
        active=bool(self.is_active())
        paused=active and bool(self.is_paused())
        interval=max(0,int(self.read_interval()))if active else 0
        if not reset and(active,interval,paused)==(self.active,self.interval,self.paused):return
        self.stop();old=self.visible
        previous_active=self.active;was_paused=self.paused
        self.active=active;self.interval=interval;self.paused=paused
        # Native menu loops freeze the current phase without losing edit focus.
        if not active:self.visible=False
        elif reset or not previous_active or not paused and not was_paused:self.visible=True
        if old!=self.visible:self.repaint()
        if active and interval and not paused:self.arm()

    def arm(self):
        generation=self.generation
        def tick():
            if self.closed or generation!=self.generation:return False
            self.source=None
            if not self.is_active()or self.is_paused():self.refresh();return False
            self.visible=not self.visible;self.repaint();self.arm()
            return False
        self.source=self.schedule(self.interval,tick)

    def close(self):
        if self.closed:return
        self.stop();self.closed=True;self.active=False;self.visible=False
