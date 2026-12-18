#!/usr/bin/env python3
"""Compare the complete internal control menu with separately captured native states.

Pure Cairo rendering only. Physical input and running-guest acceptance are separate.
Never updates references or changes a desktop setting.
"""
import argparse
import hashlib
import inspect
import json
from pathlib import Path
import sys
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[1]

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--src',type=Path,default=ROOT/'src')
 parser.add_argument('--references',type=Path,default=ROOT/'config/system-menu-reference.json')
 parser.add_argument('--output',type=Path,required=True)
 args=parser.parse_args()
 if not args.output.resolve().is_relative_to(ROOT/'private'):parser.error('Keep captures under private/.')
 sys.path[:0]=[str(args.src.resolve()),str(ROOT/'tools')]
 import cairo
 from win95lx.assets.bitmap import BitmapFont
 from win95lx.shell.widgets import Painter
 from win95lx.shell.start_context import SystemContext
 from win95lx.shell import system_menu
 from pixels import read
 config=json.loads(args.references.read_text())
 if config.get('schema')!=1 or not config.get('cases'):raise ValueError('Invalid native menu reference configuration.')
 args.output.mkdir(parents=True,exist_ok=False)
 font_path=ROOT/config['font']['path']
 if hashlib.sha256(font_path.read_bytes()).hexdigest()!=config['font']['sha256']:raise ValueError('Menu font input changed; qualify it before reuse.')
 font=BitmapFont(font_path.read_bytes());results=[]
 for case in config['cases']:
  reference=ROOT/case['reference'];raw=reference.read_bytes()
  if hashlib.sha256(raw).hexdigest()!=case['sha256']:raise ValueError('Native capture hash mismatch: '+case['id'])
  rw,rh,pixels=read(reference);x,y,w,h=case['rect']
  if (rw,rh)!=(800,600) or min(x,y)<0 or x+w>rw or y+h>rh:raise ValueError('Invalid native framebuffer/region.')
  maximized=case['maximized'];keyboard=case['keyboard']
  if type(maximized)is not bool or type(keyboard)is not bool:raise ValueError('Record the actual input and window state.')
  win=SimpleNamespace(x=0 if maximized else 100,y=0 if maximized else 65,
                      restored_bounds=(100,65,512,460) if maximized else None)
  rows=[(label,('system-command',win,command) if enabled else None)
        for command,label,_,enabled in system_menu.options(resizable=True,minimizable=True,maximized=maximized)]
  rows.insert(-1,None)
  width=getattr(system_menu,'EXPLORER_MENU_WIDTH',system_menu.MENU_WIDTH)
  kwargs={'keyboard':keyboard} if 'keyboard' in inspect.signature(SystemContext).parameters else {}
  context=SystemContext(win,rows,width,rw,rh,**kwargs)
  # Explicit selection overrides represent captured navigation/hover states.
  # Initial-open cases retain the constructor's actual selection behavior.
  if 'selected_index' in case:
   selected=case['selected_index']
   if selected is not None and (type(selected)is not int or not 0<=selected<len(rows) or rows[selected] is None):raise ValueError('Invalid captured selection.')
   context.selected=None if selected is None else list(context.entries())[selected][0]
  surface=cairo.ImageSurface(cairo.FORMAT_RGB24,rw,rh)
  context.draw(Painter(cairo.Context(surface),font))
  output=args.output/(case['id']+'.png');surface.write_to_png(str(output));aw,ah,actual=read(output)
  differing=sum(actual[yy*aw+xx]!=pixels[yy*rw+xx]
                for yy in range(y,y+h) for xx in range(x,x+w))
  geometry=[context.x,context.y,context.width,context.height]
  results.append({'id':case['id'],'profile':case['profile'],'reference_sha256':case['sha256'],
                  'reference_rect':case['rect'],'actual_rect':geometry,'geometry_equal':geometry==case['rect'],
                  'pixels_compared':w*h,'pixels_different':differing})
 source={rel:hashlib.sha256((args.src/rel).read_bytes()).hexdigest() for rel in
         ('win95lx/shell/start_context.py','win95lx/shell/system_menu.py')}
 passed=all(r['geometry_equal'] and r['pixels_different']==0 for r in results)
 (args.output/'report.json').write_text(json.dumps({'status':'pass' if passed else 'fail','source':source,
   'cases':results,'scope':'Whole popup raster and absolute placement at default 96dpi; no running-window, physical-input or custom-theme acceptance.'},indent=2)+'\n')
 print(json.dumps({'status':'pass' if passed else 'fail','cases':len(results),'pixels_different':sum(r['pixels_different'] for r in results)}))
 if not passed:raise SystemExit(1)

if __name__=='__main__':main()
