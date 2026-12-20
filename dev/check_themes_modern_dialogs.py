#!/usr/bin/env python3
"""Real guest Themes main,three preview pages,Save/Open geometry and input checks.

Closes existing Themes-owned windows via Cancel semantics. Source and saved
settings/files must remain unchanged;other applications are left alone.
"""
from pathlib import Path
import sys,json,subprocess,shlex,time,re,hashlib,os,argparse
CODE_ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description='Control the visible guest Themes dialogs across modern modes;Cancel all edits and restore original mode. Does not accept DPI/hardware/native Windows pixels.')
parser.add_argument('--project-root',type=Path,default=CODE_ROOT)
parser.add_argument('--output',type=Path,required=True)
parser.add_argument('--expected-release',required=True)
parser.add_argument('--limit',type=int,default=21,help='Bounded subset for diagnostics;default21 includes800reference and20modern targets')
parser.add_argument('--cancel-key',choices=('escape','alt-f4'),default='escape',help='Real keyboard cancellation path for Save/Open dialogs')
a=parser.parse_args()
if not 1<=a.limit<=21:parser.error('Limit must be1..21.')
r=a.project_root.resolve();w=CODE_ROOT;p=CODE_ROOT/'dev'
if not a.output.resolve().is_relative_to(r/'private'):parser.error('Capture output must be private.')
sys.path[:0]=[str(w/'tools'),str(w/'src'),str(w/'dev')]
from qmp import QMP,select_absolute_pointer
from win95lx.display_modes import MODERN_MODES
from check_vm_storage import inspect_storage
from check_guest_resolutions import capture_region
from pixels import write
assert inspect_storage(r/'private/vm/xubuntu.qcow2',2*1024**3)['passed']
output=a.output.resolve();assert not output.exists();output.mkdir();ssh=['ssh','-o','ConnectTimeout=10','-i',str(r/'private/run/guest_ed25519'),'-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+str(r/'private/run/installed_known_hosts'),'-p','22295','developer@127.0.0.1'];password=json.loads((r/'private/run/development-credentials.json').read_bytes())['password']
def guest(code):
 command='test "$(hostname)" = win95lx-dev && export DISPLAY=:0 XAUTHORITY=/run/lightdm/root/:0 PYTHONPATH=/opt/win95lx/current/src PYTHONDONTWRITEBYTECODE=1 && python3 -B -c '+shlex.quote(code)
 result=subprocess.run(ssh+['sudo -S -p "" /bin/sh -c '+shlex.quote(command)],input=password+'\n',capture_output=True,text=True,timeout=25)
 if result.returncode:raise RuntimeError(result.stderr)
 return result.stdout
probe_code=(p/'probe_x11_focus.py').read_text()
def probe():return json.loads(guest(probe_code))
state_code="""from pathlib import Path
import json,hashlib
release=Path('/opt/win95lx/current').resolve();cfg=Path('/home/win95/.config/win95lx');themes=Path('/home/win95/.local/share/win95lx/themes')
def inventory(root):return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()for p in root.rglob('*')if p.is_file()and not p.is_symlink()}
print(json.dumps(dict(release=release.name,source=inventory(release/'src'),config=inventory(cfg),themes=inventory(themes))))
"""
before=json.loads(guest(state_code));assert before['release']==a.expected_release;(output/'before.json').write_text(json.dumps(before,indent=2)+'\n')
listing=guest("import subprocess;print(subprocess.check_output(['xrandr','--query'],text=True))");original=tuple(map(int,re.search(r'current (\d+) x (\d+)',listing).groups()));mode=original;q=QMP(r/'private/run/xubuntu.qmp');pointer=next(v for v in q.call('query-mice')if v.get('current')and v.get('absolute'));select_absolute_pointer(q,pointer['index']);rows=[];baseline={};failure=None

def event(code,down):return {'type':'key','data':{'down':down,'key':{'type':'qcode','data':code}}}
def key(*codes):
 codes=tuple({'Tab':'tab','Escape':'esc'}.get(c,c)for c in codes)
 q.call('input-send-event',{'events':[event(c,True)for c in codes]});time.sleep(.045);q.call('input-send-event',{'events':[event(c,False)for c in reversed(codes)]});time.sleep(.08)
def typing(text):
 for c in text:key({' ':'spc','.':'dot','-':'minus'}.get(c,c))
def move(x,y):q.call('input-send-event',{'events':[{'type':'abs','data':{'axis':'x','value':round(x*32767/(mode[0]-1))}},{'type':'abs','data':{'axis':'y','value':round(y*32767/(mode[1]-1))}}]});time.sleep(.04)
def click(win,x,y):
 left,top,_,_=win['rect'];target=[left+x,top+y];move(*target)
 for down in [True,False]:q.call('input-send-event',{'events':[{'type':'btn','data':{'down':down,'button':'left'}}]});time.sleep(.04)
 observed=probe();assert all(abs(a-b)<=1 for a,b in zip(observed['pointer'],target)),(target,observed)
def focused(title):
 value=probe();assert value['title']==title,value;return value

def capture(tag,title):
 move(mode[0]-2,mode[1]-2);time.sleep(.12);win=focused(title);x,y,width,height=win['rect'];assert x>=0 and y>=0 and x+width<=mode[0]and y+height<=mode[1]-28,(tag,mode,win)
 file=output/f'{mode[0]}x{mode[1]}-{tag}.png';q.call('screendump',{'filename':str(file.resolve()),'format':'png'});fw,fh,pixels=capture_region(file,win['rect'],'pixbuf');assert(fw,fh)==mode
 image=(width,height,pixels)
 if tag not in baseline:baseline[tag]=image
 ref=baseline[tag];assert ref[:2]==image[:2];different=sum(a!=b for a,b in zip(ref[2],image[2]));rows.append(dict(mode=mode,state=tag,window=win,title=title,capture=file.name,compared_pixels=width*height,differing_pixels=different));assert different==0,(tag,mode,different)
 return win

def close_owned():
 for unused in range(3):
  current=probe()
  if current['title']in('Save Theme','Open Theme'):key('esc');time.sleep(.12)
  elif current['title'].startswith('Preview ')or current['title']=='Desktop Themes':key('alt','f4');time.sleep(.12)
  else:return
 raise RuntimeError('Theme-owned windows did not close')

try:
 close_owned()
 for mode in (((800,600),)+MODERN_MODES)[:a.limit]:
  guest(f'from win95lx.display_modes import set_resolution;set_resolution({mode[0]},{mode[1]})');time.sleep(.35);move(mode[0]-2,mode[1]-2);time.sleep(.2)
  key('ctrl','esc');key('r');key('ctrl','a');typing('control themes.cpl');key('ret');time.sleep(.5);parent=capture('current-main','Desktop Themes');x,y,pw,ph=parent['rect'];assert(x,y)==((mode[0]-pw)//2,(mode[1]-28-ph)//2),(mode,parent)
  click(parent,160,45);key('end');key('up');key('ret');key('alt','p');time.sleep(.18)
  for tab in range(3):
   preview=focused('Preview Windows Default');click(preview,75,89 if tab!=2 else 121);capture('preview-'+str(tab),'Preview Windows Default')
   if tab<2:key('ctrl','tab')
  key('alt','f4');parent=focused('Desktop Themes');click(parent,160,45);key('home');key('ret');key('alt','s');time.sleep(.15);save=focused('Save Theme');typing('resolution check');key('Tab');capture('save','Save Theme');key(*(('alt','f4')if a.cancel_key=='alt-f4' else('esc',)));parent=focused('Desktop Themes')
  click(parent,160,45);key('end');key('ret');time.sleep(.15);opened=focused('Open Theme');key('Tab');capture('open','Open Theme');key(*(('alt','f4')if a.cancel_key=='alt-f4' else('esc',)));focused('Desktop Themes');key('alt','f4');print('Completed Themes dialogs',mode,len(rows),flush=True)
except BaseException as error:
 failure=repr(error)
 try:
  file=output/'failure.png';q.call('screendump',{'filename':str(file.resolve()),'format':'png'});(output/'failure-window.json').write_text(json.dumps(probe(),indent=2)+'\n')
 except Exception:pass
 raise
finally:
 try:
  try:close_owned()
  finally:
   guest(f'from win95lx.display_modes import set_resolution;set_resolution({original[0]},{original[1]})');after=json.loads(guest(state_code));(output/'after.json').write_text(json.dumps(after,indent=2)+'\n');unchanged=before==after
 finally:q.close()
 report=dict(passed=failure is None and len(rows)==6*a.limit and unchanged,completed_states=len(rows),settings_and_files_unchanged=unchanged,restored_mode=original,failure=failure,checks=rows,cancel_key=a.cancel_key,release=a.expected_release,scope='Visible guest main/named-preview/Save/Open bounds,keyboard and absolute-pointer compatibility across20modern modes+800;implementation800baseline only,no native pixel orDPI/hardware acceptance');(output/'report.json').write_text(json.dumps(report,indent=2)+'\n');assert unchanged,'Saved files/config/source changed'
