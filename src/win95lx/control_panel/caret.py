"""Event-driven caret phase; no timer exists for an inactive edit control."""


class CaretClock:
    def __init__(self,active,interval,repaint,schedule,cancel):
        self.is_active=active;self.read_interval=interval;self.repaint=repaint
        self.schedule=schedule;self.cancel=cancel
        self.active=False;self.visible=False;self.interval=0
        self.source=None;self.generation=0;self.closed=False

    def stop(self):
        self.generation+=1
        if self.source is not None:self.cancel(self.source);self.source=None

    def refresh(self,*,reset=False):
        if self.closed:return
        active=bool(self.is_active())
        interval=max(0,int(self.read_interval()))if active else 0
        if not reset and(active,interval)==(self.active,self.interval):return
        self.stop();old=self.visible
        self.active=active;self.interval=interval;self.visible=active
        if old!=self.visible:self.repaint()
        if active and interval:self.arm()

    def arm(self):
        generation=self.generation
        def tick():
            if self.closed or generation!=self.generation:return False
            self.source=None
            if not self.is_active():self.refresh();return False
            self.visible=not self.visible;self.repaint();self.arm()
            return False
        self.source=self.schedule(self.interval,tick)

    def close(self):
        if self.closed:return
        self.stop();self.closed=True;self.active=False;self.visible=False
