#!/usr/bin/env python3
"""Keyboard focus, pending edits and separately sealed native strip comparisons."""
import os,sys,argparse,json,ctypes,ctypes.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
p=argparse.ArgumentParser();p.add_argument('--size',default='800x600');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--source',default=str(ROOT/'src'));p.add_argument('--output',required=True);a=p.parse_args()
if not a.child:
 from owned_x11 import run
 run(__file__,['--source',a.source,'--output',a.output],size=a.size);sys.exit()
from owned_x11 import owns_display
assert owns_display(os.environ['DISPLAY'],a.display_pid)
sys.path.insert(0,a.source)
import gi;gi.__path__.append(str(ROOT/'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'));gi.require_foreign('cairo')
from win95lx.shell.app import Shell,Gtk
from win95lx.apps.keyboard import KeyboardWindow
from candidate_scope import inventory
assert Path(sys.modules[KeyboardWindow.__module__].__file__).resolve().is_relative_to(Path(a.source).resolve())
source_before=inventory(a.source)
from win95lx.control_panel.keyboard_preferences import KeyboardPreferences
from check_menu_seams import flush_draws
class Backend:
 def preferences(self):return KeyboardPreferences()
 def snapshot(self):raise AssertionError('No backend mutation permitted')
 def apply(self,*_):raise AssertionError('No backend mutation permitted')
shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit)
w=KeyboardWindow(shell,Backend());w.show_all();w.present();flush_draws(Gtk)
x=ctypes.CDLL(ctypes.util.find_library('X11'));t=ctypes.CDLL(ctypes.util.find_library('Xtst'));x.XOpenDisplay.restype=ctypes.c_void_p;d=x.XOpenDisplay(None);x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong];x.XFlush.argtypes=[ctypes.c_void_p]
def key(code,down):t.XTestFakeKeyEvent(d,x.XKeysymToKeycode(d,code),down,0)
def alt(code):
 key(0xffe9,1);key(code,1);key(code,0);key(0xffe9,0);x.XFlush(d);flush_draws(Gtk)
import cairo
states=[]
def record(name):
 states.append({'input':name,'tab':w.tab,'focus':w.focus_action})
 surface=cairo.ImageSurface(cairo.FORMAT_RGB24,*w.size);w.draw(w.area,cairo.Context(surface));surface.write_to_png(a.output+'.'+name+'.png')
def chord(code,ctrl=False,shift=False):
 if ctrl:key(0xffe3,1)
 if shift:key(0xffe1,1)
 key(code,1);key(code,0)
 if shift:key(0xffe1,0)
 if ctrl:key(0xffe3,0)
 x.XFlush(d);flush_draws(Gtk)
record('fresh')
modifier_rows=[]
for origin in range(3):
 for ctrl,shift,name,code in [(True,False,'CtrlLeft',0xff51),(True,False,'CtrlRight',0xff53),(True,True,'CtrlShiftLeft',0xff51),(True,True,'CtrlShiftRight',0xff53)]:
  w.action(('tab',origin));w.focus_action=('tab',origin);flush_draws(Gtk);chord(code,ctrl,shift)
  expected=max(0,min(2,origin+(-1 if code==0xff51 else 1)));modifier_rows.append({'input':'origin%d_'%origin+name,'tab':w.tab,'focus':w.focus_action,'expected':expected,'pass':w.tab==expected and w.focus_action==('tab',expected)})
for code,name in ((0xff51,'AltLeft'),(0xff53,'AltRight')):
 w.action(('tab',1));w.focus_action=('tab',1);flush_draws(Gtk);alt(code);modifier_rows.append({'input':name,'tab':w.tab,'focus':w.focus_action,'expected':1,'pass':w.tab==1 and w.focus_action==('tab',1)})
for field in (False,True):
 for code,name in ((0xff55,'CtrlPageUp'),(0xff56,'CtrlPageDown')):
  origin=0 if field else 1;w.action(('tab',origin))
  if not field:w.focus_action=('tab',origin)
  flush_draws(Gtk);chord(code,True);expected=(origin+(-1 if code==0xff55 else 1))%3
  focus_ok=w.focus_action!=('tab',w.tab) if field else w.focus_action==('tab',w.tab)
  modifier_rows.append({'input':('field_' if field else 'strip_')+name,'tab':w.tab,'focus':w.focus_action,'expected':expected,'pass':w.tab==expected and focus_ok})

Path(a.output+".modifiers.json").write_text(json.dumps(modifier_rows,indent=2)+"\n")
assert len(modifier_rows)==18 and all(r["pass"]for r in modifier_rows),modifier_rows
w.action(("tab",0));flush_draws(Gtk)

for i in range(6):chord(0xff09)
record('Tab6')
chord(0xff53);record('Right')
chord(0xff53);record('General')
chord(0xff51);record('BackLanguage')
chord(0xff51);record('Left')
chord(0xff09,True);record('CtrlTab')
chord(0xff09,True,True);record('CtrlShiftTab')
chord(0xff09);record('TabIntoPage')
chord(0xff09,False,True);record('ShiftTabBack')
passed=states[1]['focus']==('tab',0) and states[2]['tab']==1 and states[2]['focus']==('tab',1) and states[3]['focus']==('tab',2) and states[4]['focus']==('tab',1) and states[5]['focus']==('tab',0) and states[6]['focus']==('tab',1) and states[7]['focus']==('tab',0) and states[8]['focus']==('slider','delay_ms') and states[9]['focus']==('tab',0)
chord(0xff51);left_clamped=w.tab==0 and w.focus_action==('tab',0);chord(0xff53);chord(0xff53);chord(0xff53);right_clamped=w.tab==2 and w.focus_action==('tab',2);chord(0xff51);chord(0xff51);chord(0xff09);chord(0xff51);edited=w.controller.pending!=w.controller.applied;pending=w.controller.pending;chord(0xff09,True);preserved=w.controller.pending==pending;chord(0xff1b);result={'passed':passed,'states':states,'left_edge_clamped':left_clamped,'right_edge_clamped':right_clamped,'pending_edit_created':edited,'CtrlTab_preserves_pending':preserved,'cancel_applied_unchanged':w.controller.pending==w.controller.applied,'source':a.source};Path(a.output).write_text(json.dumps(result,indent=2));print(json.dumps(result));shell.destroy();assert passed and left_clamped and right_clamped and edited and preserved and result['cancel_applied_unchanged']

from pixels import read
import hashlib
comparisons=[]
for case in json.loads((ROOT/'config/keyboard-tabstrip-reference.json').read_text())['cases']:
 path=ROOT/case['reference'];assert hashlib.sha256(path.read_bytes()).hexdigest()==case['sha256']
 rw,rh,ref=read(path);aw,ah,ours=read(Path(a.output+'.'+case['state']+'.png'));rx,ry,cw,ch=case['reference_rect'];ax,ay=case['actual_origin']
 assert rx+cw<=rw and ry+ch<=rh and ax+cw<=aw and ay+ch<=ah
 diff=sum(ref[(ry+y)*rw+rx+xx]!=ours[(ay+y)*aw+ax+xx]for y in range(ch)for xx in range(cw))
 comparisons.append({'profile':case['profile'],'state':case['state'],'different_pixels':diff});assert not diff,comparisons[-1]
assert inventory(a.source)==source_before
Path(a.output+'.pixels.json').write_text(json.dumps(comparisons,indent=2)+'\n')
Path(a.output+'.source.json').write_text(json.dumps(source_before,indent=2)+'\n')
