#!/usr/bin/env python3
"""Source-bound WordPad artwork/lifetime regions, including prepared fringes.

This does not accept composed GTK windows, input, arbitrary palettes or applets.
"""
import argparse
from array import array
import hashlib
import json
from pathlib import Path
import sys
import cairo
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from pixels import read
from check_asset_bundle import validate_bundle
from win95lx.control_panel.wordpad_art import load
from win95lx.control_panel.palette_icon import PaletteIcon,nearest_index
from win95lx.control_panel.system_colors import SystemColors
from win95lx.apps.theme_frame import SYSTEM_COLORS


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def run(project_root,assets,manifest,reference,output):
 project_root,assets,reference,output=map(lambda p:Path(p).resolve(),(project_root,assets,reference,output))
 if not output.is_relative_to(project_root/'private'):raise ValueError('Keep original-derived evidence private.')
 spec=json.loads(reference.read_bytes());catalogue=json.loads((assets/'wordpad-color-roles.json').read_bytes())
 if catalogue['reference_sha256']!=sha(reference):raise ValueError('WordPad asset/reference identity differs.')
 for name,expected in spec['pins'].items():
  path=(project_root/name).resolve()
  if not path.is_relative_to(project_root)or sha(path)!=expected:raise ValueError('Native WordPad pin changed: '+name)
 bundle=validate_bundle(assets,json.loads(Path(manifest).read_bytes()))
 names=tuple(sorted(spec['items']));originals=[cairo.ImageSurface.create_from_png(str(assets/spec['items'][name].get('source',name)))for name in names]
 def model():return load(assets,names,originals)
 output.mkdir(parents=True,exist_ok=False);rows=[]
 for profile in('classic','ie4','plus'):
  for group in('existing','fresh','ink','palette'):
   if group=='existing':
    sets=[(rid,[ref[k]for k in('stock','first','second')])for rid,ref in spec['references'].items()if rid.split(':')[0]==profile]
   else:sets=[(profile+':empty',spec['lifetimes']['wordpad-native-ruler.png']['profiles'][profile][group])]
   for rid,entries in sets:
    prepared=None;previous=None
    for n,entry in enumerate(entries):
     for field in('metadata','image'):
      path=(project_root/entry[field]).resolve()
      if not path.is_relative_to(project_root)or sha(path)!=entry[field+'_sha256']:raise ValueError('Native WordPad state changed.')
     meta=json.loads((project_root/entry['metadata']).read_bytes());sw,sh,pixels=read(project_root/entry['image'])
     if meta['screen']!=[800,600]or(sw,sh)!=(800,600)or meta['window']!=[80,65,600,411]or meta['bpp']!=8 or meta['dpi']!=96 or meta['lcid']!=1033 or meta['os']!=[4,0,1111]:raise ValueError('Mismatched native WordPad conditions.')
     colors={role:tuple((value>>s)&255 for s in(0,8,16))for role,value in zip(SYSTEM_COLORS,meta['colors'])}
     state=SystemColors.prepare(colors,{},previous);previous=state
     if prepared is None or group=='fresh'or(group in('ink','palette')and n==2):prepared=model()
     prepared.prepare(colors,state)
     for i,name in enumerate(names):
      source=spec['items'][name]['profiles'][profile]
      if source['reference']!=rid:continue
      x,y=source['origin'];frame=prepared.current[i]
      parts=[('main',frame.surface,0,0)]+[('fringe-'+str(k),sprite.surface,sprite.x,sprite.y)for k,sprite in enumerate(frame.extras)]
      for part,surface,dx,dy in parts:
       path=output/profile/group/rid.split(':')[1]/str(n)/(name+'.'+part+'.png');path.parent.mkdir(parents=True,exist_ok=True);surface.write_to_png(str(path))
       w,h=surface.get_width(),surface.get_height();surface.flush();actual=array('I');actual.frombytes(surface.get_data())
       if surface.get_stride()!=w*4:raise ValueError('Unexpected control stride.')
       different=0
       for yy in range(h):
        for xx in range(w):
         value=actual[yy*w+xx];rgb=(value>>16&255,value>>8&255,value&255,255)
         different+=rgb!=pixels[(y+dy+yy)*sw+x+dx+xx]
       rows.append(dict(profile=profile,group=group,reference=rid,state=n,asset=name,part=part,pixels=w*h,different_pixels=different,unqualified_lifetime=getattr(prepared.renderers[i],'unqualified_lifetime',False)))
 api_cases=0;api_mismatches=[]
 icon=spec.get('caption_icon')
 if icon is not None:
  source_path=assets/icon['source']
  if sha(source_path)!=icon['source_sha256']:raise ValueError('Caption source changed.')
  original=cairo.ImageSurface.create_from_png(str(source_path))
  for profile,entry in icon['api'].items():
   path=project_root/entry['path']
   if sha(path)!=entry['sha256']:raise ValueError('Native palette API input changed.')
   data=json.loads(path.read_bytes())
   for case in data['cases']:
    palette=[tuple(c[:3])for c in data['default_entries']];palette[9]=tuple(case['face']);api_cases+=1
    if nearest_index(data['source_rgb'],palette)!=case['index']:api_mismatches.append(dict(profile=profile,case=case))
  for profile,groups in icon['profiles'].items():
   for group,entries in groups.items():
    model=None;previous=None
    for n,entry in enumerate(entries):
     for field in('metadata','image'):
      path=project_root/entry[field]
      if sha(path)!=entry[field+'_sha256']:raise ValueError('Native caption icon state changed.')
     meta=json.loads((project_root/entry['metadata']).read_bytes());sw,sh,pixels=read(project_root/entry['image'])
     if meta['screen']!=[800,600]or(sw,sh)!=(800,600)or meta['window']!=[80,65,600,411]or meta['bpp']!=8 or meta['dpi']!=96 or meta['lcid']!=1033 or meta['os']!=[4,0,1111]or meta['system_metrics'][-2:]!=[16,16]:raise ValueError('Mismatched native caption icon conditions.')
     colors={role:tuple((v>>s)&255 for s in(0,8,16))for role,v in zip(SYSTEM_COLORS,meta['colors'])};state=SystemColors.prepare(colors,{},previous);previous=state
     if entry['new_window']:model=PaletteIcon(original)
     sprite=model.prepare(state);surface=cairo.ImageSurface(cairo.FORMAT_RGB24,16,16);cr=cairo.Context(surface)
     cr.set_source_rgb(*(v/255 for v in state.brushes['ActiveTitle']));cr.paint();cr.set_source_surface(sprite.surface);cr.paint();surface.flush();actual=array('I');actual.frombytes(surface.get_data())
     x,y=icon['origin'];different=0
     for yy in range(16):
      for xx in range(16):
       v=actual[yy*16+xx];different+=(v>>16&255,v>>8&255,v&255,255)!=pixels[(y+yy)*sw+x+xx]
     path=output/profile/'caption-icon'/group/(str(n)+'.png');path.parent.mkdir(parents=True,exist_ok=True);surface.write_to_png(str(path))
     rows.append(dict(profile=profile,group=group,reference='caption-icon',state=n,asset=icon['source'],part='caption-icon',pixels=256,different_pixels=different,unqualified_lifetime=not model.qualified))
 result=dict(passed=not api_mismatches and not any(r['different_pixels']or r['unqualified_lifetime']for r in rows),api_cases=api_cases,api_mismatches=api_mismatches,comparisons=len(rows),pixels=sum(r['pixels']for r in rows),different_pixels=sum(r['different_pixels']for r in rows),rows=rows,assets=bundle,reference_sha256=sha(reference),validator_sha256=sha(Path(__file__)),source_sha256={name:sha(ROOT/name)for name in('src/win95lx/control_panel/wordpad_art.py','src/win95lx/control_panel/property_frames.py','src/win95lx/apps/theme_frame.py','src/win95lx/control_panel/system_colors.py','src/win95lx/control_panel/palette_icon.py')},scope=__doc__)
 (output/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project-root',type=Path,default=ROOT);p.add_argument('--assets',type=Path,required=True);p.add_argument('--asset-manifest',type=Path,required=True);p.add_argument('--reference',type=Path,default=ROOT/'config/wordpad-color-role-reference.json');p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run(a.project_root,a.assets,a.asset_manifest,a.reference,a.output);print(json.dumps({k:r[k]for k in('passed','comparisons','pixels','different_pixels')}));return int(not r['passed'])

if __name__=='__main__':raise SystemExit(main())
