#!/usr/bin/env python3
"""Physical-input and role-color sample for migrated shared GTK dialog routes.

Owned display only. Expected system-role colors, not native Windows pixel parity.
"""
import sys,json,time,ctypes as C
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch

def run(a):
 sys.path.insert(0,str(a.source))
 import gi;gi.require_version('Gtk','3.0');gi.require_version('GdkX11','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk,GLib,GdkX11
 from win95lx.shell.app import Shell
 from win95lx.apps import dialogs
 from win95lx.apps.gtk_controls import TextPromptDialog,NoticeDialog
 from win95lx.control_panel.theme_appearance import appearance,DEFAULT_COLORS
 x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;d=x.XOpenDisplay(None)
 x.XFlush.argtypes=[C.c_void_p];x.XStringToKeysym.argtypes=[C.c_char_p];x.XStringToKeysym.restype=C.c_ulong;x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint;x.XGetInputFocus.argtypes=[C.c_void_p,C.POINTER(C.c_ulong),C.POINTER(C.c_int)];x.XCloseDisplay.argtypes=[C.c_void_p]
 t.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
 t.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];t.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
 def pump(delay=.06):
  end=time.monotonic()+delay
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.003)
 def key(*names):
  codes=[x.XKeysymToKeycode(d,x.XStringToKeysym(n.encode()))for n in names]
  for code in codes:t.XTestFakeKeyEvent(d,code,1,0)
  for code in reversed(codes):t.XTestFakeKeyEvent(d,code,0,0)
  x.XFlush(d);pump()
 rows=[]
 def check(label,ok,**detail):
  rows.append(dict(name=label,passed=bool(ok),**detail));(a.output/'progress.json').write_text(json.dumps(rows,indent=2));assert ok,(label,detail)
 def sample(owner,widget,role,tag):
  alloc=widget.get_allocation();xx,yy=widget.translate_coordinates(owner,max(4,alloc.width-10),max(4,alloc.height//2));ox,oy=owner.get_position()
  pb=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),ox+xx,oy+yy,1,1);actual=list(pb.get_pixels()[:3]);expected=list(appearance.display_color(role));check(tag,actual==expected,actual=actual,expected=expected)
 def capture(owner,name):
  xx,yy=owner.get_position();w,h=owner.get_size();root=Gdk.get_default_root_window();pb=Gdk.pixbuf_get_from_window(root,xx,yy,min(w,root.get_width()-xx),min(h,root.get_height()-yy));pb.savev(str(a.output/(name+'.png')),'png',[],[])
 def focused(owner):
  value=C.c_ulong();revert=C.c_int();x.XGetInputFocus(d,C.byref(value),C.byref(revert));return value.value==owner.get_window().get_xid()
 shell=None;old=deepcopy(appearance.values['colors']);errors=[]
 try:
  with patch('win95lx.shell.app.is_development_guest',return_value=False):shell=Shell(a.assets)
  shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump()
  themes=json.loads((a.assets/'themes-library.json').read_text())['themes'];custom=deepcopy(DEFAULT_COLORS);custom.update(ButtonFace=[83,103,121],Window=[241,229,183],ButtonText=[231,207,178],WindowText=[43,31,59],ActiveTitle=[72,29,81],TitleText=[211,245,215])
  cases=[('Windows Default',themes['Windows Default']['colors']),('Nature',themes['Nature (high color)']['colors']),('Sports',themes['Sports (256 color)']['colors']),('Custom',custom)]
  for index,(theme,colors)in enumerate(cases):
   baseline=len(appearance.listeners)
   def driver(kind,cancel=False,pointer=False):
    def act():
     try:
      cls=TextPromptDialog if kind=='name'else NoticeDialog
      dialog=next(w for w in Gtk.Window.list_toplevels()if isinstance(w,cls))
      check(theme+'-'+kind+'-actual-focus',focused(dialog))
      if kind=='name':key('Control_L','a');key('n');check(theme+'-name-typing',dialog.entry.get_text()=='n')
      appearance.update('colors',colors);pump()
      if kind=='name':
       check(theme+'-pending-edit-retained',dialog.entry.get_text()=='n');sample(dialog,dialog.entry,'Window',theme+'-entry-color')
      sample(dialog,dialog.get_widget_for_response(Gtk.ResponseType.CANCEL if kind=='name'else Gtk.ResponseType.NO),'ButtonFace',theme+'-'+kind+'-button-color')
      capture(dialog,f'{index:02d}-{kind}'+('-pointer'if pointer else'-cancel'if cancel else''))
      if pointer:
       button=dialog.get_widget_for_response(Gtk.ResponseType.CANCEL if kind=='name'else Gtk.ResponseType.YES);rect=button.get_allocation();px,py=button.translate_coordinates(dialog,rect.width//2,rect.height//2);ox,oy=dialog.get_position()
       t.XTestFakeMotionEvent(d,-1,ox+px,oy+py,0);t.XTestFakeButtonEvent(d,1,1,0);x.XFlush(d);pump();t.XTestFakeButtonEvent(d,1,0,0);x.XFlush(d);pump()
      else:key('Escape'if cancel else'Return')
     except Exception as error:
      errors.append(repr(error))
      for w in Gtk.Window.list_toplevels():
       if isinstance(w,(TextPromptDialog,NoticeDialog)):w.response(Gtk.ResponseType.CANCEL)
     return False
    return act
   GLib.timeout_add(180,driver('name'));value=dialogs.name_dialog(shell,'Rename','Original name');check(theme+'-name-accepted',value=='n'and not errors)
   check(theme+'-name-listener-cleanup',len(appearance.listeners)==baseline)
   GLib.timeout_add(180,driver('name',True));value=dialogs.name_dialog(shell,'Rename','Original name');check(theme+'-name-cancelled',value is None and not errors)
   with patch.object(dialogs,'dialog_art',return_value=None),patch('win95lx.sound.notify'):
    GLib.timeout_add(180,driver('notice'));response=dialogs.message_box(shell,'Confirm','Keep the existing file?',Gtk.MessageType.QUESTION,dialogs.YES_NO,Gtk.ResponseType.NO)
   check(theme+'-safe-default-no',response==Gtk.ResponseType.NO and not errors)
   GLib.timeout_add(180,driver('name',True,True));value=dialogs.name_dialog(shell,'Rename','Original name');check(theme+'-pointer-cancel',value is None and not errors)
   with patch.object(dialogs,'dialog_art',return_value=None),patch('win95lx.sound.notify'):
    GLib.timeout_add(180,driver('notice',False,True));response=dialogs.message_box(shell,'Confirm','Keep the existing file?',Gtk.MessageType.QUESTION,dialogs.YES_NO,Gtk.ResponseType.NO)
   check(theme+'-pointer-yes',response==Gtk.ResponseType.YES and not errors)
   check(theme+'-all-listeners-cleaned',len(appearance.listeners)==baseline)
   check(theme+'-parent-focus-restored',focused(shell))
  callback=lambda *_:None
  with patch.object(dialogs,'dialog_art',return_value=('native-sentinel',)),patch.object(dialogs,'native_prompt',return_value=Gtk.ResponseType.NO)as native:
   value=dialogs.message_box(shell,'Native route','Preserve original artwork path',Gtk.MessageType.QUESTION,dialogs.YES_NO,Gtk.ResponseType.NO,return_focus=callback)
  check('native-art-dispatch-preserved',value==Gtk.ResponseType.NO and native.call_args.kwargs.get('return_focus')is callback)
  root=Gdk.get_default_root_window();check('actual-requested-resolution',(root.get_width(),root.get_height())==tuple(map(int,a.size.split('x'))))
  (a.output/'result.json').write_text(json.dumps(dict(passed=True,rows=rows,size=a.size,actual_depth=root.get_visual().get_depth(),scope=__doc__),indent=2))
 finally:
  for w in Gtk.Window.list_toplevels():
   if isinstance(w,(TextPromptDialog,NoticeDialog)):w.destroy()
  if shell:shell.destroy()
  appearance.update('colors',old);pump();x.XCloseDisplay(d)
