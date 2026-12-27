"""Independent, cached desktop feature switches; no package queries on input."""
from dataclasses import dataclass, asdict
from pathlib import Path
import json
from win95lx.control_panel.theme_appearance import _replace_appearance_bytes


@dataclass(frozen=True)
class Enhancements:
    ie4: bool = True
    plus: bool = True
    def validate(self):
        if type(self.ie4)is not bool or type(self.plus)is not bool:
            raise ValueError('Desktop component settings must be checked or unchecked.')
        return self


def read(path):
    path=Path(path)
    if path.is_symlink():raise ValueError('Desktop component settings cannot be redirected.')
    try:
        with path.open('rb')as stream:raw=stream.read(4097)
    except FileNotFoundError:return None,Enhancements()
    if len(raw)>4096:raise ValueError('Desktop component settings are too large.')
    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result:raise ValueError('Duplicate desktop component setting.')
            result[key]=value
        return result
    value=json.loads(raw,object_pairs_hook=unique)
    if not isinstance(value,dict)or set(value)!={'schema','ie4','plus'}or type(value['schema'])is not int or value['schema']!=1:
        raise ValueError('Desktop component settings are invalid.')
    return raw,Enhancements(value['ie4'],value['plus']).validate()


class EnhancementController:
    def __init__(self,path,apply_session,writer=_replace_appearance_bytes):
        self.path=Path(path);self.raw,self.applied=read(self.path)
        self.pending=self.applied;self.apply_session=apply_session;self.writer=writer
    def cancel(self):self.pending=self.applied
    def apply(self):
        self.pending.validate()
        if self.pending==self.applied:return
        if read(self.path)[0]!=self.raw:raise ValueError('Desktop components changed. Reopen these settings before applying.')
        undo=self.apply_session(self.pending,self.applied)
        try:
            raw=(json.dumps(dict(schema=1,**asdict(self.pending)),indent=2)+'\n').encode()
            self.writer(self.path,raw)
        except Exception as error:
            try:undo()
            except Exception as recovery:raise RuntimeError('Desktop settings could not be saved or completely restored.')from recovery
            raise error
        self.raw=raw;self.applied=self.pending


def window_profile(window,ie4):
    """Keep per-window IE4 presentation choices while classic is active."""
    prior=getattr(window,'ie4',True)
    if prior and not ie4:
        window.ie4_view=(window.toolbar,window.address_bar,window.web_view)
    window.ie4=ie4
    if not ie4:window.toolbar=window.address_bar=window.web_view=False
    elif not prior:
        window.toolbar,window.address_bar,window.web_view=getattr(window,'ie4_view',(True,True,True))


def classic_file_rows(rows):
    result=[]
    for row in rows:
        if row is not None and row.command in ('computer','offline'):continue
        if row is None and(not result or result[-1]is None):continue
        result.append(row)
    if result and result[-1]is None:result.pop()
    return tuple(result)


def activate(shell,value):
    from win95lx.control_panel import catalog
    shell.enhancements=value
    shell.state.ie4=value.ie4
    shell.state.start_open=False
    if shell.state.menu_index==1 and not value.ie4:shell.state.menu_index=0
    shell.control_panel_profile='ie4'if value.ie4 else'classic'
    shell.desktop_menu_profile=shell.control_panel_profile
    shell._cpl_entries=tuple(row for row in catalog.entries()if value.plus or row[2]!='themes')
    for window in shell.state.windows:
        window_profile(window,value.ie4)
        if window.kind in ('computer','control','printers')and hasattr(shell,'_drive'):
            from win95lx.shell.namespace_details import prepare
            prepare(shell,window)
    shell.popup=None
    if hasattr(shell,'menu_path'):shell.menu_path.clear()
    selected=getattr(shell,'item_selection',None)
    if not value.plus and selected and selected[1]=='Desktop Themes':shell.item_selection=None
    if hasattr(shell,'area'):shell.area.queue_draw()


def apply_to_shell(shell,value,before):
    """Restore factory theme transactionally before publishing a Plus removal."""
    snapshots=[];controller=None;theme_bytes=None;selection=getattr(shell,'item_selection',None)
    if before.plus and not value.plus:
        if 'themes'in shell.accessory_windows:
            raise ValueError('Close Desktop Themes before removing Plus! Desktop Themes. Pending theme edits have been kept.')
        from win95lx.apps.desktop_themes import controller_for
        controller=controller_for(shell)
        controller.select('Windows Default')
        # Default includes the eight existing providers when available.
        snapshots=[(provider,provider.snapshot())for name,provider in controller.providers.items()if name in controller.pending.components]
        theme_bytes=controller.path.read_bytes()if controller.path.exists()else None
    def undo():
        errors=[]
        for provider,snapshot in reversed(snapshots):
            try:provider.restore(snapshot)
            except Exception as error:errors.append(error)
        if controller is not None:
            if theme_bytes is None:controller.path.unlink(missing_ok=True)
            else:_replace_appearance_bytes(controller.path,theme_bytes)
        activate(shell,before)
        shell.item_selection=selection
        if errors:raise RuntimeError('Some previous theme components could not be restored.')from errors[0]
    try:
        if controller is not None:
            controller.apply()
            # Plus removal is a factory reset, unlike native Themes Apply
            # which deliberately preserves manually chosen icon spacing.
            controller.providers['metrics'].apply(controller.themes['Windows Default']['metrics'])
        activate(shell,value)
    except Exception:
        undo();raise
    return undo
