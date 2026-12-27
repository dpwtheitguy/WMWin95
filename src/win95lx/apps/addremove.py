"""Native Add/Remove sheet; registered programs work, Windows Setup is incomplete."""
import json,weakref,cairo
from pathlib import Path
from threading import Thread,Event
from gi.repository import Gtk,Gdk,GLib
from win95lx.apps.property_sheet import PropertySheet
from win95lx.shell.widgets import Painter,FACE,LIGHT,SHADOW,BLACK,NAVY
from win95lx.shell.scrollbar import VerticalScrollbar
from win95lx.explorer.webview_details import wrapped
from win95lx.control_panel.addremove_preferences import (Catalogue,SetupBackend,SetupController,SetupError,SetupCancelled,load_catalogue,GROUP_LABELS,installed_programmes)

INSTALL_REASON='Installing or removing software is unavailable until the component installer service is installed.'
GROUP_LABELS=dict(GROUP_LABELS,diagnostics='Diagnostics tools')

DISK_REASON='Startup disk creation is unavailable until the startup-media service is installed and validated.'

def default_backend():
 path=Path(__file__).resolve().parents[3]/'config/functional-profiles.json'
 if not path.is_file():path=Path(__file__).resolve().parents[3]/'assets/functional-profiles.json'
 catalogue=load_catalogue(str(path))
 from win95lx.control_panel.package_service import PackageClient,registry
 client=PackageClient()
 try:
  rows=client.request(op='catalogue')['programmes']
  managed=registry({'schema':1,'peer_uid':1000,'programmes':rows})
  catalogue=Catalogue(catalogue.components,catalogue.programmes+managed.programmes).validate()
 except (SetupError,ValueError,KeyError):client=None
 from win95lx.control_panel.setup_components import DiagnosticsBackend
 backend=DiagnosticsBackend(catalogue,package_client=client)
 return backend

def row_state(controller,members):
 values=[controller.pending.feature(c.id) for c in members]
 if not values or any(v is None for v in values):return None
 if all(values):return True
 if any(values):return 'partial'
 return False

def mutable_members(controller,group):
 # Catalogue declarations alone cannot turn unknown installation into a checkbox.
 if controller.pending is None or not controller.backend.writable:return ()
 return tuple(c for c in controller.backend.catalogue.members(group)
              if c.available and type(controller.pending.feature(c.id)) is bool
              and controller.applied is not None and type(controller.applied.feature(c.id)) is bool)

def group_label(backend,group):
 method=getattr(backend,'group_label',None)
 return method(group) if method else GROUP_LABELS.get(group,group.replace('_',' ').title())

def component_groups(backend):
 return getattr(backend,'component_groups',{'diagnostics-event-viewer':'diagnostics'})

def component_unresolved(backend):
 value=getattr(backend,'needs_observation',None)
 if type(value) is bool:return value
 pilot=getattr(backend,'pilot',None)
 return bool(pilot and (pilot.phase in ('starting','queued','downloading','installing','cancelling','indeterminate','observing') or getattr(pilot,'observed',())))

def installer_available(backend):
 return bool(getattr(backend,'package_client',None))and not getattr(backend,'read_only_reason','')

def programme_removable(backend):
 # Diagnostics writability grants no authority over unrelated registered programs.
 return not getattr(backend,'read_only_reason','')and bool(getattr(backend,'package_client',None) or getattr(backend,'programmes_writable',False))

class ComponentList:
 def _appearance_changed(self):
  from win95lx.control_panel.list_focus import prepare
  from win95lx.control_panel.theme_appearance import appearance
  candidate=prepare(appearance.color_state,dotted=getattr(self.shell,'control_panel_profile','ie4')=='plus')
  super()._appearance_changed()
  self._list_focus=candidate
 def draw_list(self,p,rect,rows,selection,scroll,*,components=False):
  x,y,w,h=rect;visible=max(1,(h-4)//(18 if components else 13));row_height=18 if components else 13
  maximum=max(0,len(rows)-visible);scroll=max(0,min(scroll,maximum));self.list_max=maximum;self.list_visible=visible
  gutter=16 if maximum else 0;client=(x+2,y+2,w-4-gutter,h-4)
  p.fill(x+2,y+2,w-4,h-4,'Window');p.cr.save();p.cr.rectangle(*client);p.cr.clip()
  if not rows and not components:
   self.hit(client,('select',-1))
   prepared=getattr(self,'_list_focus',None)
   if prepared is not None and self.focus_action==('select',-1)and self.caption_active:
    prepared.draw(p,'',0,0,(x+2,y+2,w-4,row_height),(x+2,y+2),empty=True)
  for offset,row in enumerate(rows[scroll:scroll+visible+1]):
   ident,label,state,enabled,reason=row;yy=y+2+offset*row_height;selected=scroll+offset==selection
   if selected:p.fill(x+2,yy,w-4-gutter,row_height,'Hilight')
   color='HilightText' if selected else 'WindowText'
   tx=x+3 if components else x+4
   clipped_height=max(0,min(row_height,y+h-2-yy))
   if components:
    tx=x+36;key='partial' if state=='partial' else 'checked' if state is True else 'unchecked'
    p.image(self.checks[key],x+4,yy+3)
    if not enabled and state is None:p.fill(x+5,yy+4,9,9,'ButtonFace')
    icon=self.shell.small_images.get(4)
    if icon:p.image(icon,x+18,yy+1)
    if clipped_height and enabled:self.hit((x+2,yy,16,clipped_height),('toggle',ident))
    elif clipped_height and reason:self.disabled.append(((x+2,yy,16,clipped_height),reason))
   p.text(label,tx,yy+(2 if components else 0),color)
   if not components and selected and self.focus_action and self.focus_action[0]=='select' and self.caption_active:
    prepared=getattr(self,'_list_focus',None)
    if prepared is not None:
     prepared.draw(p,label,tx,yy,(x+2,yy,w-4-gutter,row_height),(x+2,y+2))
    else:self.legacy_list_focus(p,label,tx,yy,x,y,w,gutter,row_height)
   clipped_height=max(0,min(row_height,y+h-2-yy))
   if clipped_height:self.hit((x+18 if components else x+2,yy,w-20-gutter if components else w-4-gutter,clipped_height),('select',scroll+offset))
  p.cr.restore()
  if maximum:
   thumb=max(16,round(max(0,h-4-32)*visible/max(1,len(rows))))
   bar=VerticalScrollbar(h-4,maximum,thumb=thumb);bx,by=x+w-18,y+2;bar.draw(p,bx,by,scroll,track='window')
   self.hit((bx,by,16,16),('scroll',-1));self.hit((bx,by+bar.height-16,16,16),('scroll',1))
   top=bar.thumb_top(scroll);self.hit((bx,by+top,16,thumb),('list-thumb',))
   if top>16:self.hit((bx,by+16,16,top-16),('scroll',-visible))
   if top+thumb<bar.height-16:self.hit((bx,by+top+thumb,16,bar.height-16-top-thumb),('scroll',visible))
   self.scroll_geometry=(by,bar)
  return scroll
 def legacy_list_focus(self,p,label,tx,yy,x,y,w,gutter,row_height):
    # Retain the prior unqualified fallback for other palette modes; native
    # truecolor/middle-index operation evidence is still required.
    focus=(255,255,0)
    p.fill(x+2,yy,w-4-gutter,1,focus);p.fill(x+2,yy+row_height-1,w-4-gutter,1,focus)
    p.fill(x+2,yy,1,row_height,focus);p.fill(x+w-3-gutter,yy,1,row_height,focus)
    # Native XOR turns white glyph pixels on the focus outline black.
    p.cr.save();p.cr.rectangle(x+2,yy,w-4-gutter,1);p.cr.rectangle(x+2,yy+row_height-1,w-4-gutter,1)
    p.cr.rectangle(x+2,yy,1,row_height);p.cr.rectangle(x+w-3-gutter,yy,1,row_height);p.cr.clip()
    p.text(label,tx,yy,BLACK);p.cr.restore()
 def press(self,area,event):
  if event.button==1:
   for rect,action in reversed(self.hits):
    if action[0]=='list-thumb' and self.contains(rect,event.x,event.y):
     self.list_drag=event.y-rect[1];return True
  return super().press(area,event)
 def motion(self,area,event):
  if getattr(self,'list_drag',None) is not None:
   by,bar=self.scroll_geometry;self.scroll=bar.value_at(event.y-by-self.list_drag);self.area.queue_draw();return True
  return super().motion(area,event)
 def release(self,area,event):
  if getattr(self,'list_drag',None) is not None:self.list_drag=None;self.area.queue_draw();return True
  return super().release(area,event)
 def focus_order(self):
  order=[]
  for action in super().focus_order():
   if action[0] in ('toggle','list-thumb'):continue
   if action[0]=='select':
    action=('select',self.selection)
   if action not in order:order.append(action)
  return order
 def text_block(self,p,text,rect,color='WindowText'):
  x,y,w,h=rect;p.fill(x,y,w,h,'ButtonFace');p.cr.save();p.cr.rectangle(x,y,w,h);p.cr.clip()
  for n,line in enumerate(wrapped(text,p.font,w)):p.text(line,x,y+n*13,color)
  p.cr.restore()
 def load_art(self):
  self.layouts=json.loads((self.assets/'addremove-native-layout.json').read_text())
  self.checks={s:cairo.ImageSurface.create_from_png(str(self.assets/f'addremove-check-{s}.png')) for s in ('checked','unchecked','partial')}
 def wheel(self,area,event):
  self.action(('scroll',1 if event.direction==Gdk.ScrollDirection.DOWN else -1));return True
 def key_list(self,event):
  name=Gdk.keyval_name(event.keyval)
  if self.focus_action and self.focus_action[0]=='select' and name in ('Up','Down','Home','End','space'):
   if name=='space':
    rows=self.rows()
    if rows and rows[self.selection][3]:self.action(('toggle',rows[self.selection][0]))
   else:
    count=len(self.rows());target=0 if name=='Home' else count-1 if name=='End' else self.selection+(-1 if name=='Up' else 1)
    self.action(('select',max(0,min(max(0,count-1),target))))
   return True
  return False

class AddRemoveWindow(ComponentList,PropertySheet):
 title='Add/Remove Programs Properties';asset_prefix='addremove';size=(367,443)
 tabs=('install','windows-setup','startup-disk');tab_rects=((9,29,86,23),(95,29,87,23),(182,29,70,23))
 buttons=((121,410,75,23),(202,410,75,23),(283,410,75,23))
 def __init__(self,shell,backend=None,on_components_changed=None,on_component_set_changed=None):
  self.on_component_set_changed=on_component_set_changed if on_component_set_changed is not None else getattr(shell,'component_set_changed',None)
  self.on_components_changed=on_components_changed if on_components_changed is not None else getattr(shell,'components_changed',None)
  self.controller=SetupController(SetupBackend(Catalogue(())));self.loading=True;self.busy=False;self.alive=True;self.generation=0;self.load_error='';self.children=[];self.selection=-1;self.scroll=0;self.cancel_event=Event();self.list_max=0;self.list_visible=1
  super().__init__(shell)
  profile=getattr(shell,'control_panel_profile','ie4')
  if profile not in ('classic','ie4','plus'):raise ValueError('Unknown Control Panel reference profile.')
  inactive=self.assets/f'addremove-{profile}-inactive-caption.png'
  self.inactive_caption=cairo.ImageSurface.create_from_png(str(inactive))if inactive.is_file()else None
  self.load_art();self.area.connect('scroll-event',self.wheel);self.connect('destroy',self.closed);self.focus_action=('install',)
  owner=weakref.ref(self);generation=self.generation
  def worker():
   controller=None;error=None
   try:controller=SetupController(backend or (shell.component_setup_backend()if hasattr(shell,'component_setup_backend')else default_backend()));controller.load()
   except Exception as caught:
    error=caught
    print('Add/Remove inventory load failed: '+str(caught),flush=True)
   def done():
    window=owner()
    if window is None or not window.alive or window.generation!=generation:return False
    window.loading=False;window.load_error=str(error) if error else ''
    if controller is not None:
     window.controller=controller
     if getattr(controller.backend,'component_set_supported',False) and window.on_component_set_changed:
      window.on_component_set_changed(controller.backend.actual_components)
     state=getattr(controller.backend,'component_state',None)
     if hasattr(controller.backend,'component_state') and window.on_components_changed:
      try:window.on_components_changed(state)
      except Exception as caught:window.load_error='Runtime capability refresh failed: '+str(caught)
    window.area.queue_draw()
    if error is None and component_unresolved(window.controller.backend):window.component_change('observe')
    return False
   GLib.idle_add(done)
  Thread(target=worker,daemon=True).start()
 def load_frames(self):
  profile=getattr(self.shell,'control_panel_profile','ie4')
  if profile not in ('classic','ie4','plus'):raise ValueError('Unknown Control Panel reference profile.')
  names=tuple(f'addremove-{profile}-{tab}-frame.png'for tab in self.tabs)
  if not all((self.assets/name).is_file()for name in names):return super().load_frames()
  self._frame_names=names
  return [cairo.ImageSurface.create_from_png(str(self.assets/name))for name in names]
 def closed(self,*_):
  self.alive=False;self.generation+=1;self.cancel_event.set()
  for child in tuple(self.children):child.destroy()
  # Shared prompts run nested loops and are not in the property sheet list.
  for child in tuple(Gtk.Window.list_toplevels()):
   if child is not self and child.get_visible() and child.get_transient_for() is self:
    if isinstance(child,Gtk.Dialog):child.response(Gtk.ResponseType.CANCEL);child.hide()
    else:child.destroy()
 def error(self,error):
  if getattr(error,'kind',None)!='dependency_blocked':return super().error(error)
  from win95lx.apps.dialogs import message_box
  response=message_box(self,self.title,str(error),Gtk.MessageType.ERROR,(('OK',Gtk.ResponseType.OK),('Details...',Gtk.ResponseType.HELP)),Gtk.ResponseType.OK)
  if response==Gtk.ResponseType.HELP:
   details=getattr(error,'details',{})
   if isinstance(details,dict) and set(details)=={'requested','also_removed','protected'}:
    sections=[]
    for key,label in (('requested','Requested program packages'),('also_removed','Additional packages that would be removed'),('protected','Required base system components')):
     if details[key]:sections.append(label+':\n'+', '.join(details[key]))
    text='\n\n'.join(sections)
   else:text=str(details)
   message_box(self,'Software Change Details',text or str(error),Gtk.MessageType.INFO)

 def draw(self,area,cr):
  result=super().draw(area,cr)
  if not self.caption_active and self.inactive_caption:Painter(cr,self.shell.font).image(self.inactive_caption,0,0)
  if self.tab==0 and self.focus_action and self.focus_action[0]=='select':
   # APPWIZ has no default pushbutton while the program ListBox owns focus.
   from win95lx.shell.command_button import draw_command_button
   painter=Painter(cr,self.shell.font)
   draw_command_button(painter,'OK',self.buttons[0],enabled=not self.busy)
   draw_command_button(painter,'&Install...',(246,110,96,23),default=self.caption_active,enabled=installer_available(self.controller.backend) and not self.busy and not self.loading and self.controller.applied is not None)
  return result
 def help(self):
  if self.load_error:
   from win95lx.apps.dialogs import message_box
   message_box(self,self.title,'Installed software could not be read.\n\n'+self.load_error,Gtk.MessageType.ERROR);return
  super().help()
 def rows(self):
  if self.loading or self.controller.pending is None:return ()
  if self.tab==0:return tuple((p.id,p.label,None,False,'') for p in installed_programmes(self.controller.pending))
  catalogue=self.controller.backend.catalogue
  return tuple((g,group_label(self.controller.backend,g),row_state(self.controller,catalogue.members(g)),bool(mutable_members(self.controller,g)) and row_state(self.controller,catalogue.members(g)) is not None,'Choose Details to inspect available and unavailable settings; unknown installation state cannot be changed.') for g in catalogue.groups)
 def button(self,p,label,rect,action,enabled=True,reason=None):
  return super().button(p,label,rect,action,enabled and (not self.busy or action==('cancel',)),reason)
 def draw_content(self,p):
  rows=self.rows();self.selection=min(self.selection,max(-1,len(rows)-1))
  if self.tab==0:
   package_client=getattr(self.controller.backend,'package_client',None)
   self.button(p,'&Install...',(246,110,96,23),('install',),installer_available(self.controller.backend) and not self.loading and self.controller.applied is not None,'Reading installed software information...' if self.loading else 'Installed software information is unavailable. Reopen this window to refresh.' if self.controller.applied is None else getattr(self.controller.backend,'read_only_reason','')or INSTALL_REASON)
   self.scroll=self.draw_list(p,(24,222,318,121),rows,self.selection,self.scroll)
   builtin=bool(rows and self.selection>=0 and (rows[self.selection][0]=='desktop-enhancements' or rows[self.selection][0] in component_groups(self.controller.backend)))
   removable=bool(rows and self.selection>=0 and programme_removable(self.controller.backend) and not builtin)
   self.button(p,'Add/&Remove...',(246,366,96,23),('programme',),builtin or removable,INSTALL_REASON)
   if self.loading or self.load_error:self.text_block(p,'Reading installed programs...' if self.loading else 'Installed software information is unavailable.',(28,226,302,40))
  elif self.tab==1:
   self.scroll=self.draw_list(p,(24,123,320,94),rows,self.selection,self.scroll,components=True)
   self.text_block(p,'Not available',(230,227,85,13))
   free=self.controller.pending.free_bytes if self.controller.pending else 0;self.text_block(p,f'{free/1048576:.1f} MB' if free else 'Not available',(230,243,85,13))
   description='Choose a component and click Details.'
   if rows and self.selection>=0:
    group=rows[self.selection][0]
    description=('Install or remove the Standard Calculator. Scientific mode remains unimplemented.' if group=='accessories' and getattr(self.controller.backend,'component_set_supported',False) else 'Install or remove Event Viewer. Event collection and stored logs are preserved.' if group=='diagnostics' else GROUP_LABELS.get(group,rows[self.selection][1])+'. Compatibility settings remain unavailable until their runtime bindings are validated.')
   if self.loading:description='Reading component information...'
   if self.load_error:description='Component information is unavailable. Reopen this window to try again.'
   self.text_block(p,description,(33,277,300,49));self.text_block(p,f'{len(self.controller.backend.catalogue.members(rows[self.selection][0])) if rows else 0} components listed',(33,334,204,15))
   self.button(p,'&Details...',(253,327,80,23),('details',),bool(rows))
   self.button(p,'&Have Disk...',(261,366,80,23),('have-disk',),False,'Installing unregistered components from disks is unavailable; only registered components are supported.')
  else:self.button(p,'&Create Disk...',(237,149,105,23),('create-disk',),False,DISK_REASON)
 def tab_changed(self):self.selection=-1 if self.tab==0 else 0;self.scroll=0;self.focus_action=('install',) if self.tab==0 else ('select',0) if self.tab==1 else ('ok',)
 def action(self,action):
  kind=action[0]
  if self.busy:
   if kind=='cancel':
    status=getattr(self,'component_operation',None)
    if status is not None:status.close_request()
    else:self.cancel_event.set()
   return
  if kind=='select':
   self.selection=action[1];self.focus_action=('select',self.selection);self.scroll=max(0,min(self.scroll,self.selection));self.scroll=max(self.scroll,self.selection-self.list_visible+1)
  elif kind=='scroll':self.scroll=max(0,min(self.list_max,self.scroll+action[1]))
  elif kind=='toggle':
   members=mutable_members(self.controller,action[1])
   if not members or row_state(self.controller,self.controller.backend.catalogue.members(action[1])) is None:return
   value=not all(self.controller.pending.feature(c.id) for c in members)
   try:
    for c in members:self.controller.set_feature(c.id,value)
   except (SetupError,ValueError) as error:self.error(error)
   self.selection=list(self.controller.backend.catalogue.groups).index(action[1]);self.focus_action=('select',self.selection)
  elif kind=='install':
   if self.loading or self.controller.applied is None or not installer_available(self.controller.backend):return
   from win95lx.apps.package_dialog import PackageDialog
   installed={p.id for p in self.controller.applied.programmes if p.installed}
   programmes=tuple(sorted((p for p in self.controller.backend.catalogue.programmes if not p.builtin and p.id not in installed and p.id not in component_groups(self.controller.backend)),key=lambda p:(p.label.casefold(),p.id)))
   from win95lx.control_panel.addremove_preferences import Programme
   programmes=programmes+(Programme('local-package','From a package file...',(),True),)
   def choose(ident):
    if ident!='local-package':self.package_change(ident,True);return
    from win95lx.apps.dialogs import choose_file
    path=choose_file(self,None,(('Debian packages (*.deb)',('*.deb','*.DEB')),('All Files (*.*)',('*',))))
    if path is not None:
     from win95lx.apps.setup import open_setup
     open_setup(self.shell,path,owner=self)
   child=PackageDialog(self,programmes,choose);self.children.append(child);child.connect('destroy',lambda w:self.children.remove(w)if w in self.children else None);child.show_all()
  elif kind=='programme':
   rows=self.rows()
   if rows and self.selection>=0 and rows[self.selection][0]=='desktop-enhancements':
    from win95lx.apps.desktop_enhancements import DesktopEnhancementsWindow
    try:child=DesktopEnhancementsWindow(self.shell)
    except (OSError,ValueError)as error:self.error(error);return
    self.children.append(child)
    child.set_transient_for(self)
    child.connect('destroy',lambda w:self.children.remove(w)if w in self.children else None)
    child.show_all();return
   elif rows and self.selection>=0:
    if rows[self.selection][0] in component_groups(self.controller.backend):self.show_component_group(component_groups(self.controller.backend)[rows[self.selection][0]]);return
    if not programme_removable(self.controller.backend):return
    if getattr(self.controller.backend,'package_client',None):self.package_change(rows[self.selection][0],False);return
    try:self.controller.set_programme(rows[self.selection][0],False)
    except (SetupError,ValueError) as error:self.error(error)
  elif kind=='details':
   rows=self.rows()
   if rows:
    child=ComponentDetails(self,rows[self.selection][0]);self.children.append(child);child.connect('destroy',lambda w:self.children.remove(w) if w in self.children else None);child.show_all()
  elif kind in ('ok','apply'):
   if self.loading or self.controller.pending==self.controller.applied:
    if kind=='ok':self.destroy()
    return
   self.component_change(kind);return
  else:return super().action(action)
  self.area.queue_draw()
 def key(self,window,event):
  if self.key_list(event):return True
  return super().key(window,event)

 def show_diagnostics(self):return self.show_component_group('diagnostics')

 def show_component_group(self,group):
  groups=self.controller.backend.catalogue.groups
  if group not in groups:self.error('This component group is not registered in Windows Setup.');return
  self.tab=1;self.tab_changed();self.selection=groups.index(group);self.scroll=self.selection;self.focus_action=('select',self.selection);self.area.queue_draw()

 def component_change(self,kind):
  """Prepare without mutation; confirm actual changes, then execute off-thread."""
  if getattr(self.controller.backend,'component_set_supported',False):return self.component_set_change(kind)
  from win95lx.apps.package_dialog import PackageDialog
  from win95lx.apps.dialogs import message_box
  backend=self.controller.backend;controller=self.controller
  publish=self.on_components_changed;prepare_change=getattr(self.shell,'prepare_component_change',None)
  self.busy=True;self.cancel_event.clear();owner=weakref.ref(self)
  if kind=='observe':controller.applied=controller.pending=None;self.area.queue_draw()
  root=self.shell;root_stopped=Event()
  stop_handler=root.connect('destroy',lambda *_:(root_stopped.set(),self.cancel_event.set()))
  def can_cancel():
   value=getattr(backend,'last_status',None);pilot=getattr(backend,'pilot',None)
   return not (value is not None and value.state=='installing' or pilot is not None and pilot.phase=='installing')
  class Progress(PackageDialog):
   def close_request(status):
    if can_cancel() and status.cancel:status.cancel()
    return True
   def draw(status,area,cr):
    result=super().draw(area,cr);p=Painter(cr,status.owner.shell.font)
    p.fill(14,137,312,17,FACE);p.text('Cancelling...' if status.phase=='cancelling' else 'Preparing...' if status.phase=='preparing' else 'Checking status...' if status.phase=='observing' else 'Updating components...',14,137)
    status.hits=[(r,a) for r,a in status.hits if a!=('cancel',)]
    status.button(p,'Cancel',(247,198,75,23),('cancel',),status.phase!='cancelling' and can_cancel(),False)
    return result
  status=Progress(self);self.component_operation=status;self.children.append(status)
  status.connect('destroy',lambda child:self.children.remove(child) if child in self.children else None)
  def cancel():
   if not can_cancel():return
   if status.phase=='observing':self.destroy();return
   self.cancel_event.set();status.phase='cancelling';status.message='Cancellation requested. Waiting for the component service...';status.area.queue_draw()
  status.cancel=cancel;status.message='Preparing the selected component changes...';status.show_all()
  def progress():
   current=owner()
   if current is None or not current.alive or not current.busy or status not in current.children:return False
   value=getattr(backend,'last_status',None)
   if status.phase in ('updating','observing') and value is not None:
    status.message=value.message+(' This stage cannot be cancelled.' if not can_cancel() else '');status.area.queue_draw()
   return True
  GLib.timeout_add(100,progress)
  def discard():
   method=getattr(backend,'discard_prepared',None)
   if method:method()
  def finish(error=None,applied=False,result=None):
   # Terminal publication belongs to Root, even after the property sheet dies.
   if root_stopped.is_set():return False
   root.disconnect(stop_handler)
   callback_error=None
   if publish:
    try:publish(getattr(backend,'component_state',None))
    except Exception as caught:callback_error=caught
   current=owner()
   if current is None or not current.alive:return False
   if status in current.children:status.destroy()
   current.busy=False;current.component_operation=None
   observed=getattr(error,'observed',None) if error else None
   if applied and result is not None:controller.applied=controller.pending=result
   if observed is not None:controller.applied=controller.pending=observed
   if applied or observed is not None:current.load_error=''
   if callback_error:current.error('Component state was checked, but runtime capability refresh failed: '+str(callback_error))
   if error:
    if hasattr(error,'observed') and observed is None:
     controller.applied=controller.pending=None;current.load_error='Component state could not be verified. Reopen this window to refresh.'
    current.error(error)
   elif applied and kind=='ok':current.destroy();return False
   if current.alive:current.area.queue_draw()
   return False
  def uncertain():
   if root_stopped.is_set():return False
   if publish:publish(None)
   current=owner()
   if current is not None and current.alive and status in current.children:
    controller.applied=controller.pending=None;current.load_error='Component installation is unresolved. Waiting for the existing operation.'
    current.area.queue_draw()
    status.phase='observing';status.message='The result is not yet known. Checking the existing operation; no installation is being started again.';status.area.queue_draw()
   return False
  def execute():
   error=None;result=None
   try:
    if kind=='observe':result=backend.resume_pending(self.cancel_event)
    elif self.cancel_event.is_set():discard();GLib.idle_add(finish);return
    else:controller.apply(self.cancel_event);result=controller.applied
   except Exception as caught:error=caught
   if error is not None and component_unresolved(backend):
    GLib.idle_add(uncertain)
    # Retain the operation observer after owner death; never retry Start.
    while not root_stopped.is_set() and component_unresolved(backend):
     try:
      result=backend.resume_pending(self.cancel_event);error=None;break
     except Exception as caught:
      error=caught
      if component_unresolved(backend):root_stopped.wait(.5)
   GLib.idle_add(finish,error,error is None,result)
  def prepared(review,error):
   current=owner()
   if current is None or not current.alive:discard();finish();return False
   if error:discard();finish(error);return False
   if self.cancel_event.is_set():discard();finish();return False
   status.hide()
   readiness=getattr(self.shell,'can_prepare_components',None)
   try:reason=readiness(review.install) if readiness else ''
   except Exception as caught:reason=str(caught)
   if reason:discard();finish(SetupError(reason));return False
   changes=getattr(review,'changes',())
   lines=[' '.join(str(part) for part in change) if isinstance(change,(tuple,list)) else str(change) for change in changes]
   text='Apply these component changes?\n\n'+('\n'.join(lines) if lines else 'No package changes are required.')+'\n\nEvent collection and stored logs will be preserved.'
   response=message_box(self,self.title,text,Gtk.MessageType.QUESTION,(('Yes',Gtk.ResponseType.YES),('No',Gtk.ResponseType.NO)),Gtk.ResponseType.NO)
   if response!=Gtk.ResponseType.YES or self.cancel_event.is_set():discard();finish();return False
   try:
    if prepare_change:prepare_change(review.install)
   except Exception as caught:discard();finish(caught);return False
   status.phase='updating';status.message='Applying the confirmed component changes. The resulting installation will be verified.';status.show_all();Thread(target=execute,daemon=True).start();return False
  def prepare():
   review=None;error=None
   try:
    method=getattr(backend,'prepare',None)
    if method:review=method(controller.pending,controller.applied,self.cancel_event)
    else:raise SetupError('This backend does not support reviewed component installation.')
   except Exception as caught:error=caught
   GLib.idle_add(prepared,review,error)
  if kind=='observe':
   status.phase='observing';status.message='Another component operation is active. Checking its actual result...';Thread(target=execute,daemon=True).start()
  else:Thread(target=prepare,daemon=True).start()

 def component_set_change(self,kind):
  """Private non-atomic UI: one native confirmation and permit per actual job."""
  from win95lx.apps.package_dialog import PackageDialog
  from win95lx.apps.dialogs import message_box
  import time
  backend=self.controller.backend;controller=self.controller;publish=self.on_component_set_changed
  if publish is None:self.error('The component-set launch service is unavailable. No software has been changed.');return
  self.busy=True;self.cancel_event.clear();owner=weakref.ref(self);root_stopped=Event();root=self.shell
  stop_handler=root.connect('destroy',lambda *_:(root_stopped.set(),self.cancel_event.set()))
  desired={k:v for k,v in controller.pending.features if v!=controller.applied.feature(k)}
  class Progress(PackageDialog):
   def close_request(status):
    if backend.can_cancel:status.cancel()
    return True
   def draw(status,area,cr):
    result=super().draw(area,cr);p=Painter(cr,status.owner.shell.font);p.fill(14,137,312,17,FACE)
    p.text('Checking status...' if status.phase=='observing' else 'Updating components...' if status.phase=='updating' else 'Preparing...',14,137)
    status.hits=[(r,a)for r,a in status.hits if a!=('cancel',)];status.button(p,'Cancel',(247,198,75,23),('cancel',),backend.can_cancel,False);return result
  status=Progress(self);self.component_operation=status;self.children.append(status)
  status.connect('destroy',lambda child:self.children.remove(child)if child in self.children else None)
  def cancel():
   if status.phase=='observing':self.destroy()
   else:self.cancel_event.set()
  status.cancel=cancel;status.message='Preparing selected components. Each package change is confirmed separately.';status.show_all()
  def actual(error=False):
   current=owner()
   if current is not None and current.alive:
    controller.applied=backend.cached
    controller.pending=backend.cached if error else backend.cached.with_changes(tuple(desired.items()))
    current.area.queue_draw()
  def finish(error=None,complete=False,preserve_pending=False):
   if root_stopped.is_set():return False
   root.disconnect(stop_handler);current=owner()
   if current is None or not current.alive:return False
   if status in current.children:status.destroy()
   current.component_operation=None;current.busy=False
   if error:
    if backend.cached is not None:actual(not preserve_pending)
    else:controller.applied=controller.pending=None;current.load_error='Component state is unresolved. Reopen to refresh.'
    if backend.completed:message_box(current,self.title,f'{backend.completed} component change(s) already completed. These changes remain applied; they were not rolled back.',Gtk.MessageType.INFO)
    current.error(error)
   elif complete and kind=='ok':current.destroy();return False
   if current.alive:current.area.queue_draw()
   return False
  def uncertain():
   if root_stopped.is_set():return False
   publish(None);current=owner()
   if current is not None and current.alive:
    controller.applied=controller.pending=None;status.phase='observing';status.message='Checking the existing job. It will not be started again.';status.area.queue_draw();current.area.queue_draw()
   return False
  def step_finished(error=None):
   if root_stopped.is_set():return False
   try:
    if backend.needs_publication:backend.publish_step(publish);actual(error is not None)
   except Exception as caught:finish(caught);return False
   if error:finish(error);return False
   current=owner()
   if current is None or not current.alive or self.cancel_event.is_set():finish();return False
   Thread(target=next_review,daemon=True).start();return False
  def observe(review,permit):
   error=None;notified=False
   try:backend.start_step(review,permit)
   except Exception as caught:
    if not backend.needs_observation:GLib.idle_add(step_finished,caught);return
    GLib.idle_add(uncertain);notified=True
   while not root_stopped.is_set() and backend.needs_observation:
    try:backend.observe_step(self.cancel_event)
    except Exception as caught:
     if backend.needs_publication:error=caught;break
     if not backend.needs_observation:error=caught;break
     if not notified:GLib.idle_add(uncertain);notified=True
    time.sleep(backend.poll_interval)
   GLib.idle_add(step_finished,error)
  def reviewed(review,error=None):
   current=owner()
   if root_stopped.is_set():return False
   if error:finish(error);return False
   if review is None:finish(complete=True);return False
   if current is None or not current.alive or self.cancel_event.is_set():backend.discard_review();finish();return False
   status.hide();lines=[' '.join(change)for change in review.changes]
   text=f'Step {review.index} of {review.total}: {review.label}\n\n'+'\n'.join(lines)+'\n\nEach component is changed separately. Completed changes are not automatically undone.'
   response=message_box(self,self.title,text,Gtk.MessageType.QUESTION,(('Yes',Gtk.ResponseType.YES),('No',Gtk.ResponseType.NO)),Gtk.ResponseType.NO)
   if response!=Gtk.ResponseType.YES or not self.alive or self.cancel_event.is_set():backend.discard_review();finish();return False
   try:permit=backend.permit(review)
   except Exception as caught:backend.discard_review();finish(caught,preserve_pending=True);return False
   status.phase='updating';status.message=f'Changing {review.label}. Waiting for verified package state.';status.show_all();Thread(target=observe,args=(review,permit),daemon=True).start();return False
  def next_review():
   try:review=backend.next_review();GLib.idle_add(reviewed,review)
   except Exception as caught:GLib.idle_add(reviewed,None,caught)
  def begin():
   try:backend.begin(controller.pending,controller.applied)
   except Exception as caught:GLib.idle_add(finish,caught);return
   next_review()
  def progress():
   current=owner()
   if current is None or not current.alive or not current.busy:return False
   if backend.last_status is not None and status.phase=='updating':status.message=backend.last_status.message+(' This stage cannot be cancelled.'if not backend.can_cancel else '');status.area.queue_draw()
   return True
  GLib.timeout_add(100,progress);Thread(target=begin,daemon=True).start()

 def package_change(self,ident,install):
  """Prepare off-thread, confirm the actual plan, then observe the guest job."""
  if self.busy or self.loading:return
  if ident in component_groups(self.controller.backend):self.show_component_group(component_groups(self.controller.backend)[ident]);return
  if self.controller.pending!=self.controller.applied:self.error('Apply or cancel your component changes before installing or removing a program.');return
  from win95lx.apps.package_dialog import PackageDialog
  from win95lx.apps.dialogs import message_box
  import time
  client=self.controller.backend.package_client
  self.busy=True;self.cancel_event.clear();status=PackageDialog(self);self.children.append(status)
  status.connect('destroy',lambda w:self.children.remove(w)if w in self.children else None)
  status.cancel=lambda:(self.cancel_event.set(),setattr(status,'phase','cancelling'),status.area.queue_draw())
  status.show_all();owner=weakref.ref(self)
  def refresh(error=None):
   window=owner()
   if window is None or not window.alive:return False
   if status in window.children:status.destroy()
   window.busy=False
   if error:window.error(error)
   if hasattr(window.shell,'schedule_installed_refresh'):window.shell.schedule_installed_refresh()
   window.controller.backend.cached=None
   window.loading=True
   def reload():
    failure=None
    try:window.controller.load(True)
    except Exception as caught:failure=caught
    def ready():
     if window.alive:window.loading=False;window.load_error=str(failure or '');window.area.queue_draw()
     return False
    GLib.idle_add(ready)
   Thread(target=reload,daemon=True).start();return False
  def run(plan):
   error=None
   try:
    if self.cancel_event.is_set():GLib.idle_add(refresh);return
    job=client.request(op='start',token=plan['token'])['job'];cancel_sent=False
    while True:
     state=client.request(op='poll',job=job)
     def update(value=state):
      if self.alive and status in self.children:status.phase=value['state'];status.message=value['message'];status.area.queue_draw()
      return False
     GLib.idle_add(update)
     if state['state']in ('done','cancelled','failed'):
      if state['state']=='failed':error=state['message']
      break
     if self.cancel_event.is_set()and not cancel_sent:client.request(op='cancel',job=job);cancel_sent=True
     time.sleep(.15)
   except Exception as caught:error=caught
   GLib.idle_add(refresh,error)
  def prepared(plan,error):
   if not self.alive:return False
   if error:refresh(error);return False
   if self.cancel_event.is_set():refresh();return False
   status.hide()
   label=next(p.label for p in self.controller.backend.catalogue.programmes if p.id==ident)
   verb='install'if install else 'remove'
   count=len(plan['changes']);suffix='s' if count!=1 else ''
   response=message_box(self,self.title,f'Do you want to {verb} {label}?\n\nThis will change {count} software component{suffix}.',Gtk.MessageType.QUESTION,(('Yes',Gtk.ResponseType.YES),('No',Gtk.ResponseType.NO)),Gtk.ResponseType.NO)
   if response!=Gtk.ResponseType.YES:refresh();return False
   status.show_all();Thread(target=run,args=(plan,),daemon=True).start();return False
  def prepare():
   plan=None;error=None
   try:plan=client.request(op='plan',programme=ident,install=install)
   except Exception as caught:error=caught
   GLib.idle_add(prepared,plan,error)
  Thread(target=prepare,daemon=True).start()

class ComponentDetails(ComponentList,PropertySheet):
 asset_prefix='addremove';tabs=('details',);size=(347,379);buttons=((177,342,75,23),(258,342,75,23));tab_rects=()
 def __init__(self,parent,group):
  self.parent=parent;self.group=group;self.title=group_label(parent.controller.backend,group);self.selection=0;self.scroll=0;self.list_max=0;self.list_visible=1
  self.controller=SetupController(parent.controller.backend);self.controller.applied=self.controller.pending=parent.controller.pending
  super().__init__(parent.shell);self.set_transient_for(parent);self.set_modal(True);self.load_art();self.area.connect('scroll-event',self.wheel);self.focus_action=('select',0)
 def rows(self):
  return tuple((c.id,c.label,self.controller.pending.feature(c.id),c in mutable_members(self.controller,self.group),c.reason or INSTALL_REASON) for c in self.controller.backend.catalogue.members(self.group))
 def draw(self,area,cr):
  result=super().draw(area,cr);self.hits=[(r,a) for r,a in self.hits if a[0] not in ('help','caption')];self.hits.insert(0,((3,3,self.size[0]-24,20),('caption',)))
  p=Painter(cr,self.shell.font);p.fill(3,3,self.size[0]-24,17,NAVY if self.caption_active else SHADOW);p.cr.save();p.cr.rectangle(4,3,self.size[0]-26,17);p.cr.clip();p.text(self.title,5,4,LIGHT,bold=True);p.cr.restore();return result
 def draw_content(self,p):
  rows=self.rows();self.selection=min(self.selection,max(0,len(rows)-1));self.scroll=self.draw_list(p,(14,92,318,94),rows,self.selection,self.scroll,components=True)
  self.text_block(p,'Not available',(221,196,84,13));free=self.controller.pending.free_bytes;self.text_block(p,f'{free/1048576:.1f} MB' if free else 'Not available',(221,212,84,13))
  text='No registered components.'
  if rows:
   c=self.controller.backend.catalogue.members(self.group)[self.selection];state=self.controller.pending.feature(c.id);text=c.description+' '+(c.reason if not c.available else INSTALL_REASON if not self.controller.backend.writable else '')
   if state is None:text+=' Current global setting is not exposed; no selection is being simulated.'
  self.text_block(p,text,(23,251,299,42));self.text_block(p,f'{len(rows)} components listed',(23,303,206,15))
  self.button(p,'&Details...',(246,298,75,23),('more',),False,'No further component level is implemented.')
 def action(self,action):
  kind=action[0]
  if kind=='select':self.selection=action[1];self.focus_action=('select',self.selection);self.scroll=max(0,min(self.scroll,self.selection));self.scroll=max(self.scroll,self.selection-self.list_visible+1)
  elif kind=='scroll':self.scroll=max(0,min(self.list_max,self.scroll+action[1]))
  elif kind=='toggle':
   if not any(c.id==action[1] for c in mutable_members(self.controller,self.group)):return
   try:self.controller.set_feature(action[1],not self.controller.pending.feature(action[1]))
   except (SetupError,ValueError) as error:self.error(error)
  elif kind=='ok':self.parent.controller.pending=self.controller.pending;self.parent.area.queue_draw();self.destroy();return
  else:return super().action(action)
  self.area.queue_draw()
 def key(self,window,event):
  if self.key_list(event):return True
  return super().key(window,event)
