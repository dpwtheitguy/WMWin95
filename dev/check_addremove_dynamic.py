#!/usr/bin/env python3
"""Controlled native program labels; fixture rendering never installs software."""
import argparse,json,os,sys,time,tempfile,hashlib
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools'),str(ROOT/'dev')]
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--large',action='store_true');p.add_argument('--profile',choices=('classic','ie4','plus'),default='ie4');args=p.parse_args()
 import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo');import cairo
 from gi.repository import Gtk,Gdk
 from win95lx.shell.app import Shell
 from win95lx.apps.addremove import AddRemoveWindow
 from win95lx.control_panel.addremove_preferences import Catalogue,Programme,SetupBackend
 from check_menu_seams import flush_draws
 from pixels import read,write
 display=Gdk.Display.get_default()
 if os.environ.get('WAYLAND_DISPLAY')or os.environ.get('GDK_BACKEND')!='x11'or not display or display.get_name().split('.')[0]in (':0',':1'):raise RuntimeError('Isolated X11 only.')
 labels=['Microsoft Chat 2.0','Microsoft FrontPage Express','Microsoft Internet Explorer 4.0','Microsoft Music Control','Microsoft NetMeeting 2.1','Microsoft NetShow Player 2.0','Microsoft Outlook Express','Microsoft Wallet','Microsoft Web Publishing Wizard 1.51','RealPlayer 4.0','VDOLive Player']
 if args.profile=='plus':labels.insert(9,'Microsoft® Plus! for Windows® 95')
 if args.profile=='classic':labels=[]
 args.output.mkdir(parents=True,exist_ok=False);reports=[]
 with tempfile.TemporaryDirectory()as home,patch('pathlib.Path.home',return_value=Path(home)):
  shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.control_panel_profile=args.profile;shell.show_all();flush_draws(Gtk)
  backend=SetupBackend(Catalogue((),tuple(Programme('native-'+str(i),label,(),True)for i,label in enumerate(labels))));backend.package_client=object()
  window=AddRemoveWindow(shell,backend);window.show_all()
  while window.loading:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.002)
  try:
   for name,selection,scroll,focus in ([('initial',-1,0,('install',))]if args.large and args.profile=='classic'else [('last-focused',len(labels)-1,len(labels)-9,('select',len(labels)-1))]if args.large else [('initial',-1,0,('install',))] if args.profile=='classic' else [('initial',-1,0,('install',)),('first-focused',0,0,('select',0)),*([('first-unfocused',0,0,('programme',))]if args.profile=='ie4'else []),('last-focused',len(labels)-1,len(labels)-9,('select',len(labels)-1))]):
    window.selection=selection;window.scroll=scroll;window.focus_action=focus;flush_draws(Gtk);window.caption_active=name!='last-inactive'
    surface=cairo.ImageSurface(cairo.FORMAT_RGB24,*window.size);window.draw(window.area,cairo.Context(surface));actual=args.output/(name+'.png');surface.write_to_png(str(actual))
    entry=json.loads((ROOT/'config/addremove-dynamic-references.json').read_text())['profiles'][args.profile]['large_states'if args.large else'states'][name]
    reference=ROOT/entry['source']
    if hashlib.sha256(reference.read_bytes()).hexdigest()!=entry['sha256']:raise ValueError('Native reference changed.')
    rw,rh,rp=read(reference);aw,ah,ap=read(actual)
    ox,oy=entry['rect'][:2]
    rp=[rp[(y+oy)*rw+x+ox]for y in range(443)for x in range(367)];rw=367
    pairs=[(x,y,rp[y*rw+x],ap[y*aw+x])for y in range(443)for x in range(367)if rp[y*rw+x]!=ap[y*aw+x]]
    # Native pointer is in the content on focused states; count it, never mask it.
    write(args.output/(name+'-diff.png'),367,443,[(255,0,255,255)if rp[y*rw+x]!=ap[y*aw+x]else ap[y*aw+x]for y in range(443)for x in range(367)])
    reports.append({'state':name,'reference':str(reference.relative_to(ROOT)),'reference_sha256':hashlib.sha256(reference.read_bytes()).hexdigest(),'differing_pixels':len(pairs),'bounds':[min(t[0]for t in pairs),min(t[1]for t in pairs),max(t[0]for t in pairs)+1,max(t[1]for t in pairs)+1]if pairs else None})
   (args.output/'report.json').write_text(json.dumps({'scope':'Controlled-label full sheet; not real package installation or all profiles.','profile':args.profile,'viewport':[display.get_default_screen().get_width(),display.get_default_screen().get_height()],'comparisons':reports},indent=2)+'\n');print(json.dumps(reports))
  finally:window.destroy();shell.destroy()
 if any(r['differing_pixels']for r in reports):raise SystemExit(1)
if __name__=='__main__':main()
