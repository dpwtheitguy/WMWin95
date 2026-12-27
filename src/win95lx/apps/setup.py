"""Classic Setup wizard for local DEBs. Original-VM visual acceptance pending."""
import cairo
from pathlib import Path
from threading import Thread
from gi.repository import Gtk,Gdk,GLib,GdkPixbuf
from win95lx.shell.widgets import Painter,FACE,LIGHT,NAVY,BLACK,SHADOW
from win95lx.shell.command_button import draw_command_button,parse_label
from win95lx.shell.scrollbar import VerticalScrollbar
from win95lx.explorer.webview_details import wrapped
from win95lx.control_panel.deb_package import inspect_deb,installed_version
from win95lx.control_panel.setup_wizard import SetupWizard
from win95lx.control_panel.package_service import PackageClient

class Setup(Gtk.Window):
 size=(503,362)
 def __init__(self,shell,path,client=None):
  super().__init__(title='Setup');self.shell=shell;self.assets=self.dialog_assets=shell.assets;self.path=Path(path);self.client=client or PackageClient();self.model=None;self.alive=True;self.working=False;self.message='Reading package information...';self.failure='';self.plan=None;self.job=None;self.scroll=0;self.hits=[];self.pressed=None;self.focus='next';self.drag=None;self.poll_timer=None;self.cancel_requested=False;self.advanced=False;self.reinstall=False;self.installed=None;self.maintenance="remove"
  self.backdrop=Gtk.Window(title='Setup Background');self.backdrop.set_decorated(False);self.backdrop.set_skip_taskbar_hint(True);self.backdrop.set_skip_pager_hint(True);self.backdrop.set_transient_for(shell);self.backdrop.set_resizable(False)
  self.backdrop.move(0,0);self.backdrop.set_default_size(shell.width,max(362,shell.height-28));background=Gtk.DrawingArea();self.backdrop.add(background)
  def background_draw(area,cr):
   # Setup presentation, not a claim that every Windows installer used one skin.
   gradient=cairo.LinearGradient(0,0,0,area.get_allocated_height());gradient.add_color_stop_rgb(0,0,0,1);gradient.add_color_stop_rgb(1,0,0,0);cr.set_source(gradient);cr.paint()
   cr.select_font_face('Times New Roman',cairo.FONT_SLANT_ITALIC,cairo.FONT_WEIGHT_BOLD);cr.set_font_size(32);title=(self.model.package.package+' Setup')if self.model else'Setup';cr.set_source_rgb(0,0,0);cr.move_to(10,50);cr.show_text(title);cr.set_source_rgb(1,1,1);cr.move_to(8,48);cr.show_text(title);return False
  background.connect('draw',background_draw);background.add_events(Gdk.EventMask.BUTTON_PRESS_MASK);background.connect('button-press-event',lambda *_:self.present()or True);self.backdrop.connect('delete-event',lambda *_:self.cancel()or True)
  self.backdrop.show_all()
  self.set_decorated(False);self.set_resizable(False);self.set_transient_for(self.backdrop);self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
  icon=self.assets/'setup-package-32.png'
  if icon.is_file():self.set_icon(GdkPixbuf.Pixbuf.new_from_file(str(icon)))
  small=self.assets/'setup-package-16.png'
  if small.is_file():shell.small_images['setup']=cairo.ImageSurface.create_from_png(str(small))
  self.radio_images={name:cairo.ImageSurface.create_from_png(str(self.assets/f'accessibility-radio-{name}.png'))for name in ('checked','unchecked')}
  self.check_images={name:cairo.ImageSurface.create_from_png(str(self.assets/f'accessibility-check-{name}.png'))for name in ('checked','unchecked')}
  self.area=Gtk.DrawingArea();self.area.set_size_request(*self.size);self.add(self.area);self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|Gdk.EventMask.POINTER_MOTION_MASK|Gdk.EventMask.SCROLL_MASK)
  for signal,fn in [('draw',self.draw),('button-press-event',self.press),('button-release-event',self.release),('motion-notify-event',self.motion),('scroll-event',self.wheel)]:self.area.connect(signal,fn)
  self.connect('key-press-event',self.key);self.connect('delete-event',lambda *_:self.cancel()or True);self.connect('destroy',self.closed);self.connect('map-event',lambda *_:self.get_window().focus(Gdk.CURRENT_TIME))
  def inspect():
   info=inspect_deb(self.path);return info,installed_version(info.package)
  self.async_call(inspect,self.inspected)
 def async_call(self,fn,done):
  self.working=True
  def work():
   try:result,error=fn(),None
   except Exception as exc:result,error=None,str(exc)
   def deliver():
    if not self.alive:
     if isinstance(result,dict)and result.get('token'):Thread(target=lambda:self.discard(result['token']),daemon=True).start()
     return False
    self.working=False;done(result,error);self.area.queue_draw();return False
   GLib.idle_add(deliver)
  Thread(target=work,daemon=True).start()
 def inspected(self,info,error):
  if error:self.failure=error;self.focus='cancel';return
  info,self.installed=info
  self.model=SetupWizard(info);self.set_title(info.package+' Setup');self.backdrop.queue_draw()
 def discard(self,token):
  try:self.client.request(op='local-discard',token=token)
  except Exception:pass
 def closed(self,*_):
  self.alive=False
  self.backdrop.destroy()
  if self.poll_timer:GLib.source_remove(self.poll_timer);self.poll_timer=None
  if self.plan and not self.job:Thread(target=lambda:self.discard(self.plan['token']),daemon=True).start()
 def cancel(self):
  if self.model and self.model.busy and not self.job:return True
  if self.job and self.model and self.model.busy:
   if self.working:self.cancel_requested=True;return True
   if not self.model.can_cancel:return True
   self.model.request_cancel();self.async_call(lambda:self.client.request(op='cancel',job=self.job),self.polled);return True
  self.destroy();return True
 def next(self):
  if self.working or not self.model:return
  self.failure='';self.scroll=0
  if self.model.page=='welcome':self.model.next()
  elif self.model.page=='information':
   self.model.next();self.message='Checking required components...'
   removing=bool(self.installed and self.maintenance=='remove')
   request={'op':'local-remove-plan','path':str(self.path)}if removing else{'op':'local-plan','path':str(self.path),'reinstall':bool(self.reinstall or self.installed)}
   self.async_call(lambda:self.client.request(**request),self.planned)
  elif self.model.page=='ready'and self.model.can_install:
   token=self.model.start();self.async_call(lambda:self.client.request(op='start'if self.plan.get('service')=='registered'else'local-start',token=token),self.started)
  elif self.model.page=='finished':self.destroy()
  self.area.queue_draw()
 def planned(self,result,error):
  if error:self.failure=error;return
  if result['package']['sha256']!=self.model.package.sha256:
   Thread(target=lambda:self.discard(result['token']),daemon=True).start();self.failure='The package changed after it was opened. Close Setup and open the file again.';return
  self.plan=result;self.model.reviewed(result['token'])
 def started(self,result,error):
  if error:self.model.completed('failed',error);self.failure=error;return
  self.job=result['job'];self.poll_timer=GLib.timeout_add(250,self.poll)
 def poll(self):
  if not self.alive or not self.model.busy:self.poll_timer=None;return False
  if not self.working:self.async_call(lambda:self.client.request(op='poll',job=self.job),self.polled)
  return True
 def polled(self,result,error):
  if error:
   self.failure='Setup cannot read the installation status. It will keep checking. '+error;return
  self.failure='';self.message=result['message'];phase=result['state']
  if phase in ('done','failed','cancelled'):
   refresh=getattr(self.shell,'schedule_installed_refresh',None)
   if refresh:refresh()
   self.model.completed(phase,self.message)
   if phase=='cancelled':self.destroy();return
   self.focus='next'
  else:
   self.model.progress(phase)
   if self.cancel_requested and self.model.can_cancel:
    self.cancel_requested=False;GLib.idle_add(lambda:self.cancel()and False)
   # A cancellation request is only final when acknowledged by the service.
   if self.model.page!='cancelling':self.model.page='installing'
 def lines(self):
  if self.failure:return ('Setup could not continue.',self.failure)
  if not self.model:return ('Setup',self.message)
  m=self.model;p=m.package
  if m.page=='welcome'and self.installed:return ('Program already installed',p.package+' '+self.installed+' is already installed.\n\nSetup can remove the program or reinstall its files.\n\nClick Next to choose what you want to do.')
  if m.page=='welcome':return ('Welcome to Setup','This wizard will install '+p.package+' on your computer.\n\nClose other programs before you continue.\n\nTo continue, click Next.')
  if m.page=='information'and self.installed and not self.advanced:return ('Change or remove program',p.package+' '+self.installed+' is installed.\n\nChoose an option below. Removing the program keeps your personal documents. Reinstalling restores packaged files and repeats package setup scripts.')
  if m.page=='information'and self.advanced:return ('Advanced Setup Options','Reinstall program files even if this version is already installed.\n\nThis repeats package setup scripts and restores packaged files. Your personal documents are kept.\n\nAPT and Debian package details are available here; normal installation needs no command-line flags.\n\nAdditional upgrade and core-system options are not yet supported.')
  if m.page=='information':return ('Program information',f'Program: {p.package}\nVersion: {p.version}\nComputer: {p.architecture}\nPublisher: {p.maintainer or "Not specified"}\n\n{p.description}\n\nThis information was supplied by the package publisher.')
  if m.page=='ready':
   if self.working:return ('Preparing installation',self.message)
   changes=self.plan['changes']if self.plan else[]
   rows=[('Remove 'if c['operation']=='remove'else'Reinstall 'if c['operation']=='reinstall'else'Install ')+c['package']+' '+c['new_version']for c in changes]
   removing=bool(self.plan and self.plan.get('operation')=='remove')
   summary='Setup will make the following changes:\n\n'+'\n'.join(rows)if rows else'No package changes are needed.'
   return ('Ready to remove'if removing else'Ready to install',summary+'\n\nClick '+('Remove'if removing else'Install')+' to continue, or Back to review the program.')
  if m.page=='finished':return ('Setup finished'if not self.failure else'Setup did not finish',m.result)
  return (('Removing 'if self.plan and self.plan.get('operation')=='remove'else'Installing ')+p.package,self.message+'\n\nPlease wait. Cancellation is unavailable while program files are being installed.'if m.database_changes_started else self.message)
 def draw(self,area,cr):
  p=Painter(cr,self.shell.font);w,h=self.size;p.fill(0,0,w,h,FACE);p.bevel(0,0,w,h);p.fill(3,3,w-6,18,NAVY);cr.save();cr.rectangle(6,4,w-30,16);cr.clip();p.text(self.get_title(),7,5,LIGHT,bold=True);cr.restore();p.caption_button('close',w-20,5);self.hits=[]
  p.fill(12,32,120,272,NAVY);icon=self.shell.images.get('setup-package')
  if icon:p.image(icon,56,65)
  p.text('Setup',45,112,LIGHT,bold=True)
  title,text=self.lines();cr.save();cr.rectangle(147,35,326,18);cr.clip();p.text(title,147,37,BLACK,bold=True);cr.restore()
  lines=wrapped(text,self.shell.font,325);visible=15 if self.model and self.model.page=='information'and self.advanced else 17;maximum=max(0,len(lines)-visible);self.scroll=max(0,min(self.scroll,maximum))
  cr.save();cr.rectangle(147,61,326,235);cr.clip()
  for n,line in enumerate(lines[self.scroll:self.scroll+visible]):p.text(line,147,62+n*13)
  cr.restore()
  if maximum:
   bar=VerticalScrollbar(236,maximum,thumb=max(16,round(204*visible/len(lines))));bar.draw(p,478,60,self.scroll);self.hits.extend([((478,60,16,16),'up'),((478,280,16,16),'down')])
  if self.model and self.model.page=='information':
   draw_command_button(p,'&Advanced...'if not self.advanced else'&Program Info',(147,328,90,23),enabled=not self.working,focused=self.focus=='advanced',pressed=self.pressed=='advanced')
   if not self.working:self.hits.append(((147,328,90,23),'advanced'))
   if self.installed and not self.advanced:
    for name,label,y in [('remove','Remove this program',210),('reinstall','Reinstall program files',237)]:
     p.image(self.radio_images['checked'if self.maintenance==name else'unchecked'],149,y);p.text(label,168,y+1);self.hits.append(((147,y-2,326,23),'maintenance-'+name))
   if self.advanced:
    p.image(self.check_images['checked'if self.reinstall else'unchecked'],149,278)
    p.text('Reinstall installed program files',168,278)
    self.hits.append(((147,275,326,23),'reinstall'))
  p.fill(10,314,w-20,1,SHADOW);p.fill(10,315,w-20,1,LIGHT)
  m=self.model;finished=m and m.page=='finished';ready=m and m.page=='ready';back=bool(m and m.can_back and not self.working);forward=bool(m and not self.working and (m.page in ('welcome','information','finished')or m.can_install))
  for label,rect,action,enabled in [('< &Back',(247,328,75,23),'back',back),('&Finish'if finished else'&Remove'if ready and self.plan and self.plan.get('operation')=='remove'else'&Install'if ready else'&Next >',(322,328,75,23),'next',forward),('Cancel',(410,328,75,23),'cancel',not finished and (not self.working or bool(self.job)) and (not m or m.can_cancel))]:
   draw_command_button(p,label,rect,enabled=enabled,default=action=='next'and forward,focused=self.focus==action,pressed=self.pressed==action)
   if enabled:self.hits.append((rect,action))
  return False
 def act(self,action):
  self.focus=action
  if action.startswith('maintenance-'):self.maintenance=action.split('-',1)[1]
  elif action=='advanced':self.advanced=not self.advanced;self.scroll=0
  elif action=='reinstall':self.reinstall=not self.reinstall
  elif action=='next':self.next()
  elif action=='back'and self.model:
   if self.plan:
    token=self.plan['token'];Thread(target=lambda:self.discard(token),daemon=True).start();self.plan=None
   self.model.back();self.failure='';self.scroll=0
  elif action=='cancel':self.cancel()
  elif action in ('up','down'):self.scroll+=-1 if action=='up'else 1
  self.area.queue_draw()
 def press(self,area,event):
  if event.button!=1:return False
  if event.y<22:
   if event.x>self.size[0]-23:self.cancel()
   else:
    x,y=self.get_position();self.drag=(event.x_root-x,event.y_root-y)
   return True
  self.pressed=next((a for (x,y,w,h),a in self.hits if x<=event.x<x+w and y<=event.y<y+h),None);self.area.queue_draw();return True
 def release(self,area,event):
  if event.button!=1:return False
  self.drag=None;action=self.pressed;self.pressed=None
  if action and any(a==action and x<=event.x<x+w and y<=event.y<y+h for (x,y,w,h),a in self.hits):self.act(action)
  self.area.queue_draw();return True
 def motion(self,area,event):
  if self.drag:self.move(max(0,int(event.x_root-self.drag[0])),max(0,int(event.y_root-self.drag[1])))
  return True
 def wheel(self,area,event):self.scroll+=-3 if event.direction==Gdk.ScrollDirection.UP else 3;self.area.queue_draw();return True
 def key(self,window,event):
  key=event.keyval;enabled=[a for _,a in self.hits if a in ('advanced','reinstall','maintenance-remove','maintenance-reinstall','back','next','cancel')]
  if key==Gdk.KEY_Escape:self.cancel();return True
  if key in (Gdk.KEY_Tab,Gdk.KEY_ISO_Left_Tab):
   if enabled:
    index=enabled.index(self.focus)if self.focus in enabled else -1;step=-1 if key==Gdk.KEY_ISO_Left_Tab or event.state&Gdk.ModifierType.SHIFT_MASK else 1;self.focus=enabled[(index+step)%len(enabled)];self.area.queue_draw()
   return True
  if key in (Gdk.KEY_Return,Gdk.KEY_KP_Enter,Gdk.KEY_space):
   action=self.focus if self.focus in enabled else'next'
   if action in enabled:self.act(action)
   return True
  if event.state&Gdk.ModifierType.MOD1_MASK:
   action={Gdk.KEY_a:'advanced',Gdk.KEY_r:'reinstall',Gdk.KEY_b:'back',Gdk.KEY_n:'next',Gdk.KEY_i:'next',Gdk.KEY_f:'next',Gdk.KEY_F4:'cancel'}.get(key)
   if action in enabled:self.act(action);return True
  if key in (Gdk.KEY_Page_Down,Gdk.KEY_Page_Up,Gdk.KEY_Up,Gdk.KEY_Down):
   self.scroll+=(-1 if key in (Gdk.KEY_Page_Up,Gdk.KEY_Up)else 1)*(15 if key in (Gdk.KEY_Page_Up,Gdk.KEY_Page_Down)else 1);self.area.queue_draw();return True
  return False

def open_setup(shell,path,owner=None):
 existing=shell.accessory_windows.get('setup')
 if existing is not None:existing.present();return existing
 window=Setup(shell,path);shell.accessory_windows['setup']=window
 window.connect('destroy',shell.accessory_closed,'setup')
 if owner is not None:
  def restore(*_):
   def focus():
    if owner.get_realized():owner.present()
    return False
   GLib.idle_add(focus)
  window.connect('destroy',restore)
 window.connect('notify::is-active',lambda *_:shell.area.queue_draw());shell.area.queue_draw();window.show_all();window.present();return window
