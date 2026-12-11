#!/usr/bin/env python3
"""Private original Add/Remove frames, measured HWNDs and checklist glyphs."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from pixels import read,write
from resources import extract
from win95lx.assets.dialog_template import parse_dialog
from stage_network_assets import parse_win16_dialog

def stage(output):
 output.mkdir(parents=True,exist_ok=True);base=ROOT/'private/reference-tools/addremove-native-20261126';detail=ROOT/'private/reference-tools/addremove-details-native-20261126';records=[];layouts={}
 profiles=json.loads((ROOT/'config/addremove-reference-profiles.json').read_text())
 for name,meta,source in [('install',base/'metadata/addrem-0.JSN',base/'install.png'),('windows-setup',base/'metadata/addrem-1.JSN',base/'windows-setup.png'),('startup-disk',base/'metadata/addrem-2.JSN',ROOT/'private/screenshots/cpl-20261126/ie4-run2/addremove-startup-disk.png'),('details',detail/'metadata/ardetail-0.JSN',detail/'details.png')]:
  data=json.loads(meta.read_text());x,y=data['origin'];w,h=data['size']
  # Fresh startup HWND metadata is correct, but its host screenshot was occluded
  # by the Win16 Details child. Use independently archived unobscured native page.
  if name!='details':
   state=profiles['profiles']['ie4']['states'][name];source=ROOT/state['source'];x,y,w,h=state['rect']
   if hashlib.sha256(source.read_bytes()).hexdigest()!=state['sha256']:raise ValueError('Native main-page reference changed.')
  sw,sh,p=read(source)

  if data['dpi']!=[96,96] or x<0 or y<0 or x+w>sw or y+h>sh:raise ValueError('Unexpected native Add/Remove geometry')
  dest=output/f'addremove-{name}-frame.png';write(dest,w,h,[p[(y+yy)*sw+x+xx] for yy in range(h) for xx in range(w)])
  layouts[name]=data;records.append({'type':'NATIVE_SCREEN_CAPTURE','profile':'OSR2.5 IE4 Desktop Update,96dpi,256colors','source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'metadata':str(meta.relative_to(ROOT)),'metadata_sha256':hashlib.sha256(meta.read_bytes()).hexdigest(),'rectangle':[x,y,w,h],'output':dest.name})
 # Exposed native ListBox trough, independent of the page's white client.
 nw,nh,np=read(output/'addremove-windows-setup-frame.png');track=(329,180,12,16)
 tx,ty,tw,th=track;colors={np[(ty+yy)*nw+tx+xx] for yy in range(th) for xx in range(tw)}
 if colors!={(255,255,255,255)}:raise ValueError('Native ListBox track no longer uniformly white')
 (output/'addremove-track-measurement.json').write_text(json.dumps({'source':'addremove-windows-setup-frame.png','rectangle':track,'pixels':tw*th,'rgba':[255,255,255,255],'source_sha256':hashlib.sha256((output/'addremove-windows-setup-frame.png').read_bytes()).hexdigest()},indent=2)+'\n')
 # Owner-drawn Windows Setup uses11px checkbox glyphs, not the13px stock BUTTON.
 w,h,p=read(output/'addremove-windows-setup-frame.png')
 for state,y in [('checked',128),('partial',146),('unchecked',182)]:
  dest=f'addremove-check-{state}.png';write(output/dest,11,11,[p[(y+yy)*w+28+xx] for yy in range(11) for xx in range(11)])
  records.append({'type':'MEASURED_OWNERDRAW_CHECKBOX','source':'addremove-windows-setup-frame.png','rectangle':[28,y,11,11],'output':dest})
 dialogs=[]
 for file,ids in [('appwiz.cpl',(101,)),('setupx.dll',(379,378,4202))]:
  path=ROOT/'private/cabsets/windows95'/file
  for kind,ident,lang,data,fmt in extract(path.read_bytes()):
   if kind==5 and ident in ids:
    parsed=(parse_dialog if fmt=='PE' else parse_win16_dialog)(data);dialogs.append({'source':file,'id':ident,'format':fmt,'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'resource_sha256':hashlib.sha256(data).hexdigest(),**parsed})
 for profile,definition in profiles['profiles'].items():
  for tab,state in definition['states'].items():
   source=ROOT/state['source']
   if hashlib.sha256(source.read_bytes()).hexdigest()!=state['sha256']:raise ValueError('Native Add/Remove reference changed.')
   sw,sh,p=read(source);x,y,w,h=state['rect']
   if (w,h)!=(367,443) or x<0 or y<0 or x+w>sw or y+h>sh:raise ValueError('Invalid native profile frame.')
   dest=f'addremove-{profile}-{tab}-frame.png';write(output/dest,w,h,[p[(y+yy)*sw+x+xx]for yy in range(h)for xx in range(w)])
   records.append({'type':'NATIVE_PROFILE_FRAME','profile':profile,'source':state['source'],'source_sha256':state['sha256'],'rectangle':state['rect'],'output':dest})
  state=definition['inactive_caption'];source=ROOT/state['source']
  if hashlib.sha256(source.read_bytes()).hexdigest()!=state['sha256']:raise ValueError('Native inactive reference changed.')
  sw,sh,p=read(source);x,y,w,h=state['rect'];dest=f'addremove-{profile}-inactive-caption.png'
  write(output/dest,w,22,[p[(y+yy)*sw+x+xx]for yy in range(22)for xx in range(w)])
  records.append({'type':'NATIVE_INACTIVE_CAPTION','profile':profile,'source':state['source'],'source_sha256':state['sha256'],'rectangle':[x,y,w,22],'output':dest})
 for name in ('functional-profiles.json','addremove-programmes.json'):
  data=(ROOT/'config'/name).read_bytes();(output/name).write_bytes(data)
  records.append({'type':'CONFIGURATION','source':'config/'+name,'sha256':hashlib.sha256(data).hexdigest(),'output':name})
 (output/'addremove-native-layout.json').write_text(json.dumps(layouts,indent=2)+'\n');(output/'addremove-native-dialogs.json').write_text(json.dumps(dialogs,indent=2)+'\n');(output/'addremove-assets-provenance.json').write_text(json.dumps(records,indent=2)+'\n')
 return records
if __name__=='__main__':print(json.dumps({'staged':len(stage(ROOT/'private/shell-assets'))}))
