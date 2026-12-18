"""Pending property-sheet edits with atomic persistence and backend rollback."""
from dataclasses import asdict
from pathlib import Path
import json
import os
import tempfile

def save_preferences(value,path):
    value.validate();path.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent)
    temporary=Path(name)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as stream:
            stream.write(json.dumps(asdict(value),indent=2)+'\n')
        temporary.replace(path)
    finally:
        if temporary.exists():temporary.unlink()

class PreferenceController:
    def __init__(self,path,backend,kind,apply_session=lambda value:None):
        self.path,self.backend,self.apply_session=path,backend,apply_session
        self.applied=backend.preferences()
        if path.exists():
            try:self.applied=kind(**json.loads(path.read_text())).validate()
            except (OSError,ValueError,TypeError):pass
        self.pending=self.applied

    def cancel(self):self.pending=self.applied

    def apply(self):
        self.pending.validate();before=self.backend.snapshot()
        try:
            self.backend.apply(self.pending)
            self.apply_session(self.pending)
            save_preferences(self.pending,self.path)
        except Exception as error:
            failures=[]
            # Attempt both recovery stages even if one fails. Keep the original
            # apply error as the public exception consumed by applet handlers.
            for recover in (lambda:self.backend.restore(before),
                            lambda:self.apply_session(self.applied)):
                try:recover()
                except Exception as failure:failures.append(failure)
            if failures:
                raise error from ExceptionGroup('Settings recovery also failed',failures)
            raise
        self.applied=self.pending
