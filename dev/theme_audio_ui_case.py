"""Real GTK preview input case; launched only by check_theme_audio.py."""
from pathlib import Path
import os,sys,time,json,ctypes,hashlib,traceback

def run(a):
 assert os.getuid()==os.geteuid()!=0
 if a.expected_uid is not None:assert os.getuid()==a.expected_uid
 sys.path.insert(0,str(a.source))
 import gi
 gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk,GdkX11,GLib
 from win95lx.shell.app import Shell
 from win95lx.apps.desktop_themes import DesktopThemesWindow,controller_for
 from win95lx.apps.theme_previews import ThemePreviews
 from win95lx.control_panel.sound_preferences import wave_details
 from theme_audio_fixture import AudioGraph
 def fatal(*exc):traceback.print_exception(*exc);os._exit(90)
 sys.excepthook=fatal
 x=ctypes.CDLL('libX11.so.6');xt=ctypes.CDLL('libXtst.so.6');D=ctypes.c_void_p;I=ctypes.c_int;U=ctypes.c_ulong
 x.XOpenDisplay.argtypes=[ctypes.c_char_p];x.XOpenDisplay.restype=D;d=x.XOpenDisplay(None);assert d
 x.XSync.argtypes=[D,I];x.XGetInputFocus.argtypes=[D,ctypes.POINTER(U),ctypes.POINTER(I)];x.XKeysymToKeycode.argtypes=[D,U];x.XKeysymToKeycode.restype=ctypes.c_ubyte
 x.XQueryPointer.argtypes=[D,U,ctypes.POINTER(U),ctypes.POINTER(U),ctypes.POINTER(I),ctypes.POINTER(I),ctypes.POINTER(I),ctypes.POINTER(I),ctypes.POINTER(ctypes.c_uint)]
 xt.XTestFakeMotionEvent.argtypes=[D,I,I,I,U];xt.XTestFakeButtonEvent.argtypes=[D,I,I,U];xt.XTestFakeKeyEvent.argtypes=[D,I,I,U]
 def focus():
  n=U();r=I();x.XGetInputFocus(d,ctypes.byref(n),ctypes.byref(r));return n.value
 def pump(sec=.055):
  end=time.monotonic()+sec
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.002)
  Gdk.Display.get_default().sync()
 def key(name):
  code=x.XKeysymToKeycode(d,Gdk.keyval_from_name(name));assert code;xt.XTestFakeKeyEvent(d,code,1,0);xt.XTestFakeKeyEvent(d,code,0,0);x.XSync(d,0);pump()
 def chord(name,modifier='Alt_L'):
  code=x.XKeysymToKeycode(d,Gdk.keyval_from_name(modifier));xt.XTestFakeKeyEvent(d,code,1,0);key(name);xt.XTestFakeKeyEvent(d,code,0,0);x.XSync(d,0);pump()
 def move(px,py):
  xt.XTestFakeMotionEvent(d,-1,int(px),int(py),0);x.XSync(d,0);pump(.015)
  root=Gdk.get_default_root_window().get_xid();rr,cc=U(),U();rx,ry,wx,wy=I(),I(),I(),I();mask=ctypes.c_uint();assert x.XQueryPointer(d,root,ctypes.byref(rr),ctypes.byref(cc),ctypes.byref(rx),ctypes.byref(ry),ctypes.byref(wx),ctypes.byref(wy),ctypes.byref(mask));assert(rx.value,ry.value)==(int(px),int(py))
 def click(px,py):
  move(px,py);xt.XTestFakeButtonEvent(d,1,1,0);xt.XTestFakeButtonEvent(d,1,0,0);x.XSync(d,0);pump()
 def at(w,px,py):
  wx,wy=w.get_position();click(wx+px,wy+py)
 def hit(w,*action):
  rect=next(rect for rect,act in w.hits if act==action);at(w,rect[0]+rect[2]//2,rect[1]+rect[3]//2+w.body_offset)
 captures=[]
 def capture(w,name):
  pump(.07);assert w.get_mapped() and focus()==w.get_window().get_xid(),(name,focus())
  width,height=w.get_size();wx,wy=w.get_position();assert wx>=0 and wy>=0 and wx+width<=Gdk.get_default_root_window().get_width()and wy+height<=Gdk.get_default_root_window().get_height()
  move(1,1);pb=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),wx,wy,width,height);file=a.output/(name+'.png');pb.savev(str(file),'png',[],[])
  captures.append({'name':name,'window':w.get_window().get_xid(),'rect':[wx,wy,width,height],'focus':focus(),'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
 graph=AudioGraph(a.output/'audio');shell=parent=preview=None;rows=[]
 try:
  graph.__enter__();shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump(.25)
  c=controller_for(shell);parent=DesktopThemesWindow(shell,c);parent.show_all();parent.present();pump(.2);initial=c.capture_current()
  def select_nature():
   hit(parent,'theme');assert parent.popup_window;key('Home')
   index=parent.names.index('Nature (high color)')
   for _ in range(index):key('Down')
   key('Return');assert c.pending.name=='Nature (high color)'
  select_nature()
  target=a.assets/'sound-plus-na_start.wav';assert target.is_file();source_hash=hashlib.sha256(target.read_bytes()).hexdigest()
  def open_preview():
   hit(parent,'previews');w=parent.previews_window;assert isinstance(w,ThemePreviews);pump(.12);at(w,80,39);at(w,80,90);key('End');assert w.tab==1 and w.row.label=='Start Windows' and w.row.path==target,(w.tab,w.row)
   return w
  def playing(w,name,keyboard=False):
   graph.record(wave_details(target)['sample_rate'])
   if keyboard:
    key('Tab');key('Tab');assert w.focus=='play';key('space')
   else:at(w,123,295)
   p=w.player.process;assert p is not None and p.poll()is None and w.play_timer
   graph.link(p);pump(.16);assert p.poll()is None;capture(w,name+'-playing');return p
  for action in ['natural','stop','keyboard','row','tab','ctrl-tab','close','owner','held-owner']:
   preview=open_preview();capture(preview,action+'-before');process=playing(preview,action,action=='keyboard')
   if action=='natural':
    end=time.monotonic()+10
    while process.poll()is None:
     assert time.monotonic()<end;pump(.02)
    pump(.15);assert process.returncode==0 and not preview.play_timer and not preview.player.playing;capture(preview,'natural-completed');analysis=graph.finish(target)
   else:
    if action=='stop':at(preview,123,295)
    elif action=='keyboard':key('space')
    elif action=='row':chord('s');key('Home');assert preview.row.label=='Asterisk'
    elif action=='tab':at(preview,30,39);assert preview.tab==0
    elif action=='ctrl-tab':chord('Tab','Control_L');assert preview.tab==2
    elif action=='close':at(preview,215,378)
    elif action in ('owner','held-owner'):
     if action=='held-owner':
      wx,wy=preview.get_position();move(wx+123,wy+295);xt.XTestFakeButtonEvent(d,1,1,0);x.XSync(d,0);pump();assert preview.pressed=='play'
     parent.destroy();pump()
     if action=='held-owner':xt.XTestFakeButtonEvent(d,1,0,0);x.XSync(d,0);pump();assert Gtk.grab_get_current()is None
    assert process.poll()is not None and not preview.player.playing and not preview.play_timer
    if action in ('close','owner','held-owner'):assert not preview.get_visible()
    else:capture(preview,action+'-after')
    if action=='close':assert focus()==parent.get_window().get_xid()
    analysis=graph.finish(target,.2)
   rows.append({'case':action,'actual_input':action not in ('owner','held-owner'),'owner_destroy_direct':action in ('owner','held-owner'),'process_exit':process.returncode,'player_pid':process.pid,'player_command':process.args,'timer_cleared':not preview.play_timer,'actual_capture':analysis})
   if preview.get_visible():at(preview,215,378)
   if action in ('owner','held-owner'):
    parent=DesktopThemesWindow(shell,c);parent.show_all();parent.present();pump(.15);assert c.pending is None;select_nature()
   assert c.capture_current()==initial and c.pending.name=='Nature (high color)'
  preview=open_preview();chord('s');key('Home');key('Down');assert preview.row.label=='Close program'and preview.row.path is None
  assert preview.play_reason and preview.player.process is None;at(preview,123,295);assert preview.player.process is None and not preview.play_timer;capture(preview,'unassigned-disabled');rows.append({'case':'unassigned','actual_input':True,'no_child':True});at(preview,215,378)
  preview=open_preview();dialogs=[];seen=[]
  def dismiss_error():
   found=[w for w in Gtk.Window.list_toplevels()if isinstance(w,Gtk.Dialog)and w.get_visible()and w.get_transient_for()==preview]
   if not found:return True
   assert len(found)==1;dialog=found[0];capture(dialog,'service-failure-native-dialog');seen.append(True);key('Return');return False
  os.environ['PIPEWIRE_REMOTE']='win95lx-qa-unavailable';GLib.timeout_add(150,dismiss_error);at(preview,123,295)
  end=time.monotonic()+5
  while not seen:assert time.monotonic()<end;pump(.02)
  pump(.12);assert len(seen)==1 and preview.play_timer==0 and not preview.player.playing and focus()==preview.get_window().get_xid()
  failed=preview.player.process;assert failed is not None and failed.poll()!=0
  os.environ['PIPEWIRE_REMOTE']=graph.env['PIPEWIRE_REMOTE'];process=playing(preview,'service-retry')
  end=time.monotonic()+10
  while process.poll()is None:assert time.monotonic()<end;pump(.02)
  pump(.15);assert process.returncode==0 and preview.play_timer==0;analysis=graph.finish(target);capture(preview,'service-retry-completed');rows.append({'case':'service-error-retry','actual_input':True,'native_error_dialogs':len(seen),'failed_process_exit':failed.returncode,'retry_exit':process.returncode,'actual_capture':analysis})
  at(preview,215,378);assert c.capture_current()==initial and hashlib.sha256(target.read_bytes()).hexdigest()==source_hash
  modules={n:str(Path(m.__file__).resolve())for n,m in sys.modules.items()if n.startswith('win95lx')and getattr(m,'__file__',None)};assert all(Path(path).is_relative_to(a.source)for path in modules.values())
  result={'uid':os.getuid(),'result':'pass','size':a.size,'cases':rows,'captures':captures,'modules':modules,'no_theme_apply':True,'current_preferences_unchanged':True,'private_audio_only':True,'source_sha256':source_hash,'scope':'Nine physical GTK flows and two direct owner-teardown flows (one with held input). Real pw-play/captured samples; no native pixel or physical speaker acceptance.'}
  (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'result':'pass','cases':len(rows),'captures':len(captures)}))
 finally:
  if preview is not None and preview.get_visible():preview.destroy();pump()
  if parent is not None and parent.get_visible():parent.destroy();pump()
  if shell is not None:shell.destroy();pump()
  graph.__exit__(None,None,None)
