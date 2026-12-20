"""Owned held-pointer repetition. Consumers qualify timing and input separately."""
import time


class HeldRepeat:
    def __init__(self,invoke,schedule,cancel,*,delay=500,interval=100,clock=time.monotonic):
        if type(delay)is not int or type(interval)is not int or delay<=0 or interval<=0:
            raise ValueError('Invalid held-repeat timing.')
        self.invoke=invoke;self.schedule=schedule;self.cancel_source=cancel
        self.delay=delay;self.interval=interval;self.source=None
        self.command=None;self.inside=False;self.closed=False;self.generation=0
        self.clock=clock;self.entered=None

    @property
    def elapsed(self):
        return max(0.,self.clock()-self.entered)if self.command is not None and self.inside and self.entered is not None else 0.

    def stop(self):
        command=self.command;self.generation+=1;self.command=None;self.inside=False;self.entered=None
        if self.source is not None:self.cancel_source(self.source);self.source=None
        return command

    def start(self,command):
        if self.closed:return
        self.stop();self.command=command;self.inside=True;self.entered=self.clock();generation=self.generation
        try:self.invoke(command)
        except BaseException:self.stop();raise
        if self.command is not None and self.generation==generation:self.arm(self.delay)

    def arm(self,delay):
        generation=self.generation
        def tick():
            if self.closed or generation!=self.generation or self.command is None:return False
            self.source=None
            try:
                if self.inside:self.invoke(self.command)
            except BaseException:self.stop();raise
            if generation==self.generation and self.command is not None:self.arm(self.interval)
            return False
        self.source=self.schedule(delay,tick)

    def motion(self,inside):
        inside=bool(inside)if self.command is not None else False
        if inside!=self.inside:self.entered=self.clock()if inside else None
        self.inside=inside

    def close(self):self.stop();self.closed=True
