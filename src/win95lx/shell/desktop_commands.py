"""Desktop context effects; filesystem transfers reuse Explorer's existing engine."""
import json
from pathlib import Path
from win95lx.shell.desktop_context import Row,rows
from win95lx.shell.desktop_icons import write_positions,DESKTOP_CELL_SIZE

class DesktopCommands:
 def __init__(self,shell):
  self.automatic_error='';self._automatic_busy=False;self._automatic_notice=0;self._automatic_closed=False
  self.shell=shell;self.path=Path.home()/'.config/win95lx/desktop-view.json';self.auto=False
  try:
   saved=json.loads(self.path.read_text());self.auto=saved.get('auto_arrange')is True
  except(OSError,ValueError,AttributeError):pass
  if hasattr(shell,'connect'):shell.connect('destroy',self._close_automatic)
 def _close_automatic(self,*_args):
  self._automatic_closed=True
  if self._automatic_notice:
   from gi.repository import GLib
   notice=self._automatic_notice;self._automatic_notice=0;GLib.source_remove(notice)
 def _queue_automatic_notice(self,message):
  if self._automatic_closed or self._automatic_notice or not hasattr(self.shell,'get_realized'):return
  from gi.repository import GLib
  def notify():
   self._automatic_notice=0
   if not self._automatic_closed and self.automatic_error==message:self.error('Auto Arrange',message)
   return False
  self._automatic_notice=GLib.idle_add(notify)
 def automatic_arrange(self):
  if not self.auto or self._automatic_closed or self.automatic_error or self._automatic_busy:return False
  self._automatic_busy=True
  try:self.arrange()
  except(OSError,ValueError,RuntimeError)as error:
   detail=getattr(error,'strerror',None)or str(error)
   self.automatic_error='Cannot save icon positions: '+detail+'. Auto Arrange is paused for this session; the saved setting is unchanged. Correct the storage or access problem, then choose Arrange Icons > by Name or clear and select Auto Arrange to try again.'
   self._queue_automatic_notice(self.automatic_error)
  finally:self._automatic_busy=False
  return False
 def items(self,profile='ie4'):
  values=rows(profile,paste=bool(self.shell.file_clipboard.sources),paste_shortcut=bool(self.shell.file_clipboard.sources),auto_arrange=self.auto)
  if self.automatic_error:
   values=tuple(Row(r.label,r.command,r.enabled,tuple(Row(c.label,c.command,c.enabled,c.children,c.checked,self.automatic_error)if c is not None and c.command=='auto-arrange'else c for c in r.children),r.checked,r.reason)if r is not None and r.label=='Arrange &Icons'else r for r in values)
  active=(Row('View As &Web Page','active-web',False,reason='Active Desktop HTML desktop rendering is not implemented.'),Row('&Customize my Desktop...','active-customize',False,reason='Display Properties Web customization is not implemented.'),Row('&Update Now','active-update',False,reason='Active Desktop subscribed content refresh is not implemented.'))
  new=(Row('&Folder','new-folder'),Row('&Shortcut','new-shortcut',False,reason='The native desktop shortcut creation wizard is not implemented.'),None,Row('&Wave Sound','new-wave',False,reason='Sound Recorder document creation is not implemented.'),Row('&Text Document','new-text'),Row('&Rich Text Document','new-wordpad'),Row('&Bitmap Image','new-bitmap',False,reason='Paint document creation is not implemented.'))
  return tuple(Row(r.label,r.command,r.enabled,active if r.children and r.label=='&Active Desktop'else new if r.children and r.label in('&New','Ne&w')else r.children,r.checked,r.reason)if r else None for r in values)
 def arrange(self,mode='name',line_up=False,*,persist=True):
  shell=self.shell;width,height=shell.get_size();pitch_x,pitch_y=DESKTOP_CELL_SIZE;count=max(1,(height-28-2)//pitch_y)
  names=[('computer','My Computer',None),('recycle','Recycle Bin',None)]+[(f'file:{name}',name,shell.desktop_folder/name)for name,_ in shell.desktop_files]
  def key(item):
   kind,name,path=item
   if path is None:return (0,0 if kind=='computer'else 1,'')
   try:stat=path.lstat()
   except OSError:stat=None
   value=path.suffix.casefold()if mode=='type'else(stat.st_size if stat else 0)if mode=='size'else(stat.st_mtime if stat else 0)if mode=='date'else name.casefold()
   return (1,value,name.casefold())
  positions=dict(shell.desktop_icons.positions);occupied=set()
  ordered=names if line_up else sorted(names,key=key)
  columns=max(1,width//pitch_x,(len(ordered)+count-1)//count)
  available={(col,row)for col in range(columns)for row in range(count)}if line_up else set()
  for index,(kind,_name,_path)in enumerate(ordered):
   if line_up:
    old=positions.get(kind,shell.desktop_file_defaults.get(kind,(0,2)));desired=(max(0,round(old[0]/pitch_x)),max(0,min(count-1,round((old[1]-2)/pitch_y))))
    cell=min(available,key=lambda cell:(abs(cell[0]-desired[0])+abs(cell[1]-desired[1]),cell));available.remove(cell)
   else:cell=(index//count,index%count)
   occupied.add(cell);positions[kind]=(cell[0]*pitch_x,2+cell[1]*pitch_y)
  if persist and positions!=shell.desktop_icons.positions:write_positions(shell.desktop_icons.path,positions);shell.desktop_icons.positions=positions;shell.area.queue_draw()
  return positions
 def activate(self,command):
  shell=self.shell
  try:
   if command.startswith('sort-'):self.arrange(command[5:]);self.automatic_error=''
   elif command=='line-up':self.arrange(line_up=True);self.automatic_error=''
   elif command=='auto-arrange':
    import os,uuid
    proposed=not self.auto
    positions=self.arrange(persist=False)if proposed else shell.desktop_icons.positions
    changed=positions!=shell.desktop_icons.positions
    self.path.parent.mkdir(parents=True,exist_ok=True)
    token=uuid.uuid4().hex;temporary=self.path.with_name(self.path.name+'.auto-'+token+'.tmp')
    position_path=shell.desktop_icons.path;backup=position_path.with_name(position_path.name+'.auto-'+token+'.bak')
    had_positions=position_path.exists()or position_path.is_symlink();backed_up=False;positions_committed=False;rollback_failed=False
    helper_temporary=position_path.with_suffix('.tmp');had_helper_temporary=helper_temporary.exists()
    try:
     # Stage preferences first. Failed staging must not move any icons.
     temporary.write_text(json.dumps({'auto_arrange':proposed})+'\n')
     if changed:
      position_path.parent.mkdir(parents=True,exist_ok=True)
      if had_positions:os.link(position_path,backup,follow_symlinks=False);backed_up=True
      write_positions(position_path,positions);positions_committed=True
     try:temporary.replace(self.path)
     except OSError as error:
      if positions_committed:
       try:
        if backed_up:backup.replace(position_path)
        else:position_path.unlink()
       except OSError as rollback:
        rollback_failed=True
        raise OSError('Auto Arrange was not saved, and previous icon positions could not be restored. Recovery copy: '+str(backup)if backed_up else 'Auto Arrange was not saved, and the newly written positions could not be removed: '+str(rollback))from error
      raise
     # Publish only after both durable file updates succeed.
     self.auto=proposed;self.automatic_error=''
     if changed:shell.desktop_icons.positions=positions;shell.area.queue_draw()
    finally:
     temporary.unlink(missing_ok=True)
     if backed_up and not rollback_failed:backup.unlink(missing_ok=True)
     if not had_helper_temporary:helper_temporary.unlink(missing_ok=True)
   elif command=='properties':shell.open('display')
   elif command=='refresh':shell.action(('desktop-refresh',))
   elif command=='new-folder':shell.action(('desktop-new-folder',))
   elif command in('paste','paste-shortcut'):
    destination=shell.desktop_folder.relative_to(shell._drive.view.root)
    if command=='paste':
     from win95lx.explorer.file_operations import FileClipboard
     remaining=shell.transfer_files(shell.file_clipboard.sources,destination,copy=not shell.file_clipboard.move)
     if shell.file_clipboard.move:shell.file_clipboard=FileClipboard(remaining,True)
    else:
     from win95lx.explorer.namespace import create_file_shortcut
     for source in shell.file_clipboard.sources:create_file_shortcut(shell.desktop_folder,shell._drive.view.resolve(source))
    shell.refresh_desktop_files()
   elif command in('new-text','new-wordpad'):
    stem,suffix,payload=('New Text Document','.txt',b'')if command=='new-text'else('New Rich Text Document','.rtf',b'{\\rtf1\\ansi\\deff0\n}')
    for index in range(1,10001):
     name=stem+(''if index==1 else f' ({index})')+suffix
     try:
      with(shell.desktop_folder/name).open('xb')as stream:stream.write(payload)
      break
     except FileExistsError:continue
    else:raise OSError('A new document name could not be allocated.')
    shell.refresh_desktop_files();shell.state.selection='file:'+name;shell.area.queue_draw()
   elif command=='capabilities':
    self.error('Desktop menu capabilities','Active Desktop HTML rendering and subscribed refresh, desktop shortcut wizard, Sound Recorder and Paint document creation remain incomplete. New Folder uses the existing name dialog; native inline rename remains to implement.'+('\n\n'+self.automatic_error if self.automatic_error else''))
   else:raise ValueError('This desktop command is not available.')
  except(OSError,ValueError,RuntimeError)as error:self.error('Desktop',str(error))
 def error(self,title,text):
  # End desktop tracking before a nested modal loop can receive more input.
  popup=getattr(self.shell,'desktop_context_popup',None)
  if popup is not None:
   popup.popdown();popup.destroy()
   if getattr(self.shell,'desktop_context_popup',None)is popup:self.shell.desktop_context_popup=None
  gesture=getattr(self.shell,'desktop_gesture',None)
  if gesture is not None:gesture._end()
  if hasattr(self.shell,'pending_desktop_context'):self.shell.pending_desktop_context=None
  from win95lx.apps.dialogs import message_box
  from gi.repository import Gtk
  message_box(self.shell,title,text,Gtk.MessageType.ERROR)

def open_menu(shell,event):
 from gi.repository import Gtk
 from win95lx.shell.desktop_context import gtk_menu
 commands=getattr(shell,'desktop_context_commands',None)
 if commands is None:commands=DesktopCommands(shell);shell.desktop_context_commands=commands
 previous=getattr(shell,'desktop_context_popup',None)
 if previous is not None:previous.destroy()
 menu=gtk_menu(shell.font,commands.items(getattr(shell,'desktop_menu_profile','ie4')),118 if getattr(shell,'desktop_menu_profile','ie4')=='classic'else 121,commands.activate)
 shell.desktop_context_popup=menu;menu.attach_to_widget(shell,None)
 closed=[False]
 owner_hook=shell.connect('destroy',lambda *_:menu.destroy())
 def close(_menu):
  if closed[0]:return
  closed[0]=True
  if getattr(shell,'desktop_context_popup',None)is menu:shell.desktop_context_popup=None
  if shell.handler_is_connected(owner_hook):shell.disconnect(owner_hook)
  menu.destroy()
 menu.connect('selection-done',close);menu.connect('destroy',close)
 menu.connect('key-press-event',lambda _menu,key:(menu.popdown(),commands.activate('capabilities'),True)[-1]if key.keyval==0xffbe else False)
 from win95lx.shell.start_context import cursor_popup_origin
 def position(*_args):
  width=118 if getattr(shell,'desktop_menu_profile','ie4')=='classic'else 121
  height=6+sum(9 if row is None else 17 for row in commands.items(getattr(shell,'desktop_menu_profile','ie4')))
  x,y=cursor_popup_origin(event.x_root,event.y_root,width,height,*shell.get_size())
  return x,y,False
 menu.popup(None,None,position,None,event.button,event.time)
 return menu
