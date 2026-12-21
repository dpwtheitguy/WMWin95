"""Let an owned reference capture restore its checkpoint on TERM/INT.

Use around the capture's existing try/finally, and call begin_restore() at the
start of that finally. This does not create/load checkpoints or prove recovery.
SIGKILL, host failure and a hung recovery call still need journal-based recovery.
"""
import signal


class CaptureInterrupted(RuntimeError):
    def __init__(self, signum):
        self.signum = signum
        super().__init__('Reference capture interrupted by ' + signal.Signals(signum).name)


class RestorationSignals:
    def __init__(self):
        self.previous = None
        self.interrupted_by = None

    def __enter__(self):
        if self.previous is not None:
            raise RuntimeError('Reference signal guard is already active.')
        self.interrupted_by = None
        installed = {}
        try:
            for sig in (signal.SIGTERM, signal.SIGINT):
                old = signal.signal(sig, self.interrupted)
                installed[sig] = old
        except BaseException:
            for sig, old in installed.items():
                signal.signal(sig, old)
            raise
        self.previous = installed
        return self

    def interrupted(self, signum, _frame):
        if self.interrupted_by is not None:
            return
        self.interrupted_by = signum
        raise CaptureInterrupted(signum)

    def begin_restore(self):
        if self.previous is None:
            raise RuntimeError('Reference signal guard is not active.')
        self.interrupted_by = self.interrupted_by or 0
        # A second ordinary interruption must not cut loadvm/media verification
        # in half. The owner's independent watchdog remains the hard bound.
        for sig in self.previous:
            signal.signal(sig, signal.SIG_IGN)

    def close(self):
        if self.previous is not None:
            previous = self.previous
            self.previous = None
            for sig, old in previous.items():
                signal.signal(sig, old)

    def __exit__(self, *_):
        self.close()
