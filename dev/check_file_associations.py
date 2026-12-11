#!/usr/bin/env python3
"""Common-dialog icon regression, on an explicit owned X11 display."""
import argparse,json,os,sys,tempfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev')]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
if os.environ.get('GDK_BACKEND')!='x11'or os.environ.get('WAYLAND_DISPLAY')or os.environ.get('DISPLAY','').split('.')[0]in ('',':0',':1'):raise RuntimeError('Explicit owned X11 required')
import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk,GdkPixbuf
from win95lx.shell.app import Shell
from win95lx.apps.dialogs import FileDialog
from win95lx.explorer.namespace import write_shortcut,Shortcut
from check_menu_seams import flush_draws
args.output.mkdir(parents=True,exist_ok=False)
with tempfile.TemporaryDirectory()as home,patch('pathlib.Path.home',return_value=Path(home)):
 root=Path(home);(root/'Hello.deb').write_text('icon fixture only');(root/'Vim.DEB').write_text('icon fixture');(root/'note.txt').touch();(root/'Folder').mkdir();link=write_shortcut(root,'C',Shortcut('namespace','drive'))
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.show_all();flush_draws(Gtk)
 dialog=FileDialog(shell,root,(('All Files (*.*)',('*',)),));dialog.show_all();flush_draws(Gtk)
 rows={row[0]:row[3] for row in dialog.files}
 expected=GdkPixbuf.Pixbuf.new_from_file(str(shell.assets/'setup-package-16.png'))
 def pixels(pix):return(bytes(pix.get_pixels()),pix.get_width(),pix.get_height(),pix.get_rowstride())
 assert pixels(rows['Hello.deb'])==pixels(expected);assert pixels(rows['Vim.DEB'])==pixels(expected)
 assert pixels(rows[link.name])!=pixels(rows['note.txt']);assert pixels(rows['Folder'])!=pixels(rows['note.txt'])
 Gdk.pixbuf_get_from_window(dialog.get_window(),0,0,*dialog.get_size()).savev(str(args.output/'picker.png'),'png',[],[])
 (args.output/'report.json').write_text(json.dumps({'status':'pass','deb_original_asset_exact':True,'uppercase_deb':True,'shortcut_distinct_from_notepad':True,'folder_preserved':True,'viewport':[shell.width,shell.height]},indent=2)+'\n')
 print('Common file picker associations passed');dialog.destroy();shell.destroy()
