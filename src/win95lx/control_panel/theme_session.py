"""Per-applet Themes history and independently persisted component filter.

The original measured Previous entry is the FIRST successful Apply baseline,
retains the filter, cannot be saved/deleted, and disappears on close. It is not
an undo stack or a persistent theme definition. Actual effect history and the
initial Current chooser selection remain separate concepts.
"""
from pathlib import Path
from copy import deepcopy
import json
import os
from win95lx.control_panel.theme_preferences import COMPONENTS
from win95lx.control_panel.theme_appearance import _replace_appearance_bytes, AppearanceStagingError

PREVIOUS_KEY='\x00win95lx.previous.windows.settings'
PREVIOUS_LABEL='Previous Windows settings'

class ThemeSession:
    def __init__(self,controller,path=None):
        if getattr(controller,'_applying',False):raise ValueError('A theme change is already in progress.')
        prior=getattr(controller,'session_history',None)
        if prior is not None and not prior.closed:raise ValueError('These theme settings are already open.')
        self.controller=controller;self.path=Path(path)if path is not None else controller.path.with_name('themes-ui.json')
        self.closed=False;self.previous=None;self.recovery_required=False;self.load_error=None;self._recovery_resources=[]
        self.mask=tuple(controller.applied.components)if controller.applied is not None else COMPONENTS
        try:
            raw=self._read(self.path,4096)
            if raw is not None:self.mask=self._decode_mask(raw)
        except (OSError,ValueError,UnicodeError)as error:self.load_error=error
        controller.session_history=self
        controller.themes.pop(PREVIOUS_KEY,None)
        # Native initial selection is Current even when effects/history remain.
        controller.pending=None
    @staticmethod
    def _read(path,limit=262144):
        if path.is_symlink():raise ValueError('A redirected theme settings file cannot be changed.')
        try:
            with path.open('rb')as stream:data=stream.read(limit+1)
        except FileNotFoundError:return None
        if len(data)>limit:raise ValueError('The saved theme settings are too large.')
        return data
    @staticmethod
    def _decode_mask(raw):
        def unique(pairs):
            value={}
            for k,v in pairs:
                if k in value:raise ValueError('Duplicate theme option field.')
                value[k]=v
            return value
        data=json.loads(raw,object_pairs_hook=unique)
        if not isinstance(data,dict)or set(data)!={'version','components'}or type(data['version'])is not int or data['version']!=1:raise ValueError('The saved theme options cannot be read.')
        return ThemeSession._mask(data['components'])
    @staticmethod
    def _mask(value):
        if not isinstance(value,(tuple,list))or len(value)>len(COMPONENTS)or any(not isinstance(name,str)or name not in COMPONENTS for name in value)or len(set(value))!=len(value):raise ValueError('Invalid theme component options.')
        return tuple(name for name in COMPONENTS if name in value)
    @staticmethod
    def _restore(path,raw):
        if raw is None:path.unlink(missing_ok=True)
        elif ThemeSession._read(path)!=raw:_replace_appearance_bytes(path,raw)
    def set_mask(self,value):
        if self.closed:raise ValueError('These theme settings are closed.')
        if self.recovery_required:raise ValueError('The last theme change could not be fully restored. Close and reopen these settings.')
        # Native Cancel discards unapplied filter edits. Persist on successful
        # Apply, not on every checkbox change or preset selection.
        self.mask=self._mask(value)
    def is_previous(self,key):return key==PREVIOUS_KEY
    def display_name(self,key):return PREVIOUS_LABEL if self.is_previous(key)else key
    def selected_components(self,key):
        definition=self.controller.themes[key]
        return tuple(name for name in self.mask if name in self.controller.providers and name in definition)
    def select(self,key):
        if self.closed:raise ValueError('These theme settings are closed.')
        self.controller.select(key,self.selected_components(key))
    def toggle(self,component):
        if self.controller.pending is None:raise ValueError('Select a theme before changing its components.')
        current=self.controller.pending
        if component not in self.controller.providers or component not in self.controller.themes[current.name]:raise ValueError('This component is not available for the selected theme.')
        mask=list(self.mask)
        if component in mask:mask.remove(component)
        else:mask.append(component)
        self.set_mask(mask);self.select(current.name)
    def merge_catalog(self,values):
        if self.previous is not None:values[PREVIOUS_KEY]=deepcopy(self.previous)
        return values
    def prepare_apply(self):
        if self.closed:raise ValueError('These theme settings are closed.')
        if self.recovery_required:raise ValueError('The last theme change could not be fully restored. Close and reopen these settings.')
        if self.load_error is not None:raise ValueError('The saved theme options cannot be read. Close these settings and repair the options file before applying a theme.')
        try:candidate=self.controller.capture_current()if self.previous is None else None
        except (TypeError,KeyError)as error:raise ValueError('The current theme settings cannot be read.')from error
        return candidate,self._read(self.controller.path),deepcopy(self.previous),self._read(self.path,4096),self.mask
    def commit(self,token):
        saved_mask=tuple(name for name in self.mask if name in self.controller.providers)
        raw=(json.dumps(dict(version=1,components=saved_mask),sort_keys=True)+'\n').encode()
        if token[3]!=raw:_replace_appearance_bytes(self.path,raw)
        if not self.closed and self.previous is None and token[0]is not None:
            self.previous=deepcopy(token[0]);self.controller.themes[PREVIOUS_KEY]=deepcopy(self.previous)
        self.mask=saved_mask
    def save_selection(self,selection):
        if self.is_previous(selection.name):self.controller.path.unlink(missing_ok=True);return
        value=dict(name=selection.name,components=selection.components)
        store=getattr(self.controller,'store',None)
        if store is not None and not store.is_default_directory:value['directory']=str(store.directory)
        _replace_appearance_bytes(self.controller.path,(json.dumps(value)+'\n').encode())
    @property
    def recovery_resources(self):
        return tuple(self._recovery_resources)
    def note_failure(self,error):
        seen=set()
        while error is not None and id(error)not in seen:
            seen.add(id(error))
            if isinstance(error,AppearanceStagingError)and os.path.lexists(error.temporary):
                if error.temporary not in self._recovery_resources:self._recovery_resources.append(error.temporary)
                self.recovery_required=True
            error=error.__cause__ or error.__context__
    def rollback(self,token):
        self.mask=token[4]
        self.previous=deepcopy(token[2])
        self.controller.themes.pop(PREVIOUS_KEY,None)
        if self.previous is not None:self.controller.themes[PREVIOUS_KEY]=deepcopy(self.previous)
        try:
            self._restore(self.controller.path,token[1])
            self._restore(self.path,token[3])
        except Exception as error:
            self.note_failure(error)
            self.recovery_required=True
            raise
    def close(self):
        self.closed=True
        if not getattr(self.controller,'_applying',False):self.detach()
    def detach(self):
        self.controller.themes.pop(PREVIOUS_KEY,None)
        for name in ('pending','applied'):
            value=getattr(self.controller,name)
            if value is not None and self.is_previous(value.name):setattr(self.controller,name,None)
        if getattr(self.controller,'session_history',None)is self:self.controller.session_history=None
