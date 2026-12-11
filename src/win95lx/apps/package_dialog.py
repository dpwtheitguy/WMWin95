"""Classic shared-control program chooser and asynchronous operation status."""
from gi.repository import Gtk,Gdk
from win95lx.shell.widgets import Painter,FACE,LIGHT,NAVY,BLACK,SHADOW
from win95lx.shell.command_button import draw_command_button

class PackageDialog(Gtk.Window):
 def __init__(self,parent,programmes=(),on_choose=None):
  super().__init__(title='Install Program'if on_choose else 'Add/Remove Programs')
  self.owner=parent;self.programmes=tuple(programmes);self.on_choose=on_choose;self.selection=0;self.scroll=0;self.message='Select the program you want to install.'if on_choose else 'Preparing installation...';self.phase='preparing';self.hits=[];self.pressed=None;self.cancel=None;self.focus=('list',) if on_choose else ('cancel',)
  self.set_transient_for(parent);self.set_modal(True);self.set_decorated(False);self.set_resizable(False);self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
  self.area=Gtk.DrawingArea();self.area.set_size_request(340,230);self.add(self.area);self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|Gdk.EventMask.SCROLL_MASK)
  self.area.connect('draw',self.draw);self.area.connect('button-press-event',self.press);self.area.connect('button-release-event',self.release);self.area.connect('scroll-event',self.wheel);self.connect('key-press-event',self.key);self.connect('delete-event',lambda *_:self.close_request()or True)
  self.connect('map-event',lambda *_:self.get_window().focus(Gdk.CURRENT_TIME))
 def close_request(self):
  if self.on_choose:self.destroy()
  elif self.cancel and self.phase not in ('installing','cancelling'):self.cancel()
  return True
 def draw(self,area,cr):
  p=Painter(cr,self.owner.shell.font);p.fill(0,0,340,230,FACE);p.bevel(0,0,340,230);p.fill(3,3,334,18,NAVY);p.text(self.get_title(),6,5,LIGHT,bold=True);self.hits=[]
  from win95lx.explorer.webview_details import wrapped
  for i,line in enumerate(wrapped(self.message,self.owner.shell.font,312)[:5]):p.text(line,14,32+13*i)
  if self.on_choose:
   p.bevel(14,65,312,121,True);p.fill(16,67,308,117,LIGHT)
   self.scroll=max(0,min(self.scroll,max(0,len(self.programmes)-8)))
   for index,row in enumerate(self.programmes[self.scroll:self.scroll+8],self.scroll):
    y=68+(index-self.scroll)*14;selected=index==self.selection
    if selected:p.fill(17,y,306,14,NAVY)
    cr.save();cr.rectangle(17,y,306,14);cr.clip();p.text(row.label,19,y,LIGHT if selected else BLACK);cr.restore();self.hits.append(((17,y,306,14),('select',index)))
   self.button(p,'&Install',(164,198,75,23),('install',),bool(self.programmes),True)
  else:
   p.text({'preparing':'Preparing...', 'queued':'Preparing...', 'downloading':'Copying files...', 'installing':'Updating programs...', 'cancelling':'Cancelling...'}.get(self.phase,''),14,137)
  self.button(p,'Cancel',(247,198,75,23),('cancel',),self.on_choose is not None or self.phase in ('preparing','queued','downloading'),False)
  return False
 def button(self,p,label,rect,action,enabled,default):
  draw_command_button(p,label,rect,enabled=enabled,default=default,pressed=self.pressed==action,focused=self.focus==action)
  if enabled:self.hits.append((rect,action))
 def press(self,area,event):
  if event.button!=1:return False
  self.pressed=next((a for r,a in reversed(self.hits)if r[0]<=event.x<r[0]+r[2]and r[1]<=event.y<r[1]+r[3]),None);self.area.queue_draw();return True
 def release(self,area,event):
  if event.button!=1:return False
  action=self.pressed;self.pressed=None
  if action and any(a==action and r[0]<=event.x<r[0]+r[2]and r[1]<=event.y<r[1]+r[3]for r,a in self.hits):self.action(action)
  self.area.queue_draw();return True
 def action(self,action):
  self.focus=('list',)if action[0]=='select'else action
  if action[0]=='select':self.selection=action[1]
  elif action[0]=='cancel':self.close_request()
  elif action[0]=='install'and self.programmes:
   callback=self.on_choose;ident=self.programmes[self.selection].id;self.destroy();callback(ident)
  self.area.queue_draw()
 def wheel(self,area,event):
  if not self.on_choose:return False
  self.scroll+=-1 if event.direction==Gdk.ScrollDirection.UP else 1;self.area.queue_draw();return True
 def key(self,window,event):
  if event.keyval==Gdk.KEY_Escape:self.close_request();return True
  if event.keyval in (Gdk.KEY_Tab,Gdk.KEY_ISO_Left_Tab):
   order=[('list',),('install',),('cancel',)]if self.on_choose else [('cancel',)]
   index=order.index(self.focus)if self.focus in order else 0
   backwards=bool(event.state&Gdk.ModifierType.SHIFT_MASK)or event.keyval==Gdk.KEY_ISO_Left_Tab
   self.focus=order[(index+(-1 if backwards else 1))%len(order)];self.area.queue_draw();return True
  if event.keyval==Gdk.KEY_space and self.focus!=('list',):self.action(self.focus);return True
  if event.keyval in (Gdk.KEY_Return,Gdk.KEY_KP_Enter) and self.focus==('cancel',):self.close_request();return True
  if self.on_choose:
   if event.keyval in (Gdk.KEY_Return,Gdk.KEY_KP_Enter):self.action(('cancel',)if self.focus==('cancel',)else ('install',));return True
   if self.focus==('list',) and event.keyval in (Gdk.KEY_Up,Gdk.KEY_Down,Gdk.KEY_Home,Gdk.KEY_End):
    if event.keyval==Gdk.KEY_Home:self.selection=0
    elif event.keyval==Gdk.KEY_End:self.selection=max(0,len(self.programmes)-1)
    else:self.selection=max(0,min(len(self.programmes)-1,self.selection+(-1 if event.keyval==Gdk.KEY_Up else 1)))
    self.scroll=max(0,min(self.scroll,self.selection));self.scroll=max(self.scroll,self.selection-7);self.area.queue_draw();return True
  return False
