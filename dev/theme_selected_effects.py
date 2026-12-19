"""Independent selected-target assertions for the owned Themes GUI fixture.

Not an applet/runtime module. Empty match dictionaries are never an oracle.
Audio playback, full animation timing and unqualified wallpaper/native pixels
remain explicitly outside these checks.
"""
from copy import deepcopy
from pathlib import Path
import hashlib,json,struct,sys

def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def require(condition,message):
 if not condition:raise AssertionError(message)
def surface_signature(surface):
 require(surface is not None,'missing mapped Cairo surface');surface.flush();data=bytes(surface.get_data());stride=surface.get_stride();w,h=surface.get_width(),surface.get_height();packed=bytearray(b''.join(data[y*stride:y*stride+w*4]for y in range(h)))
 import cairo
 if surface.get_format()==cairo.FORMAT_RGB24:packed[3 if sys.byteorder=='little'else 0::4]=b'\xff'*(w*h)
 return (w,h,bytes(packed))
def pixbuf_signature(p):
 require(p is not None,'actual GDK cursor image unavailable');w,h=p.get_width(),p.get_height();raw=p.get_pixels();s=p.get_rowstride();c=p.get_n_channels();return(w,h,bytes(v for y in range(h)for x in range(w)for v in tuple(raw[y*s+x*c:y*s+x*c+3])+(raw[y*s+x*c+3]if c==4 else 255,)))
def before_effects(shell,controller):
 from win95lx.control_panel.theme_appearance import appearance
 result={'current':deepcopy(controller.capture_current()),'color_intent':deepcopy(appearance.color_intent),'color_state':appearance.color_state}
 if 'screensaver'in controller.providers:
  from dataclasses import asdict
  host=controller.providers['screensaver'].host
  result['screensaver_host']={'apply_generation':host.apply_generation,'pending':asdict(host.pending)}
 return result

def _colors(value):
 require(type(value)is dict,'colors target must be dictionary');out={}
 for role,rgb in value.items():
  require(isinstance(rgb,(list,tuple))and len(rgb)==3 and all(type(v)is int and 0<=v<=255 for v in rgb),'invalid target color');out[role]=list(rgb)
 return out

def assert_selected(shell,controller,target,selected,before,*,pump=None):
 from win95lx.control_panel.theme_appearance import appearance
 selected=tuple(selected);require(selected and len(set(selected))==len(selected),'selected mask empty/duplicate')
 require(all(k in controller.providers and k in target for k in selected),'selected provider/target unavailable')
 receipt={}
 if 'colors'in selected:
  from win95lx.control_panel.system_colors import SystemColors
  expected=_colors(target['colors']);require(appearance.color_intent==expected,'colors: target intent not installed')
  require(json.loads(controller.providers['colors'].path.read_text())==expected,'colors: durable intent not installed')
  predicted=SystemColors.prepare(expected,appearance.tiles,before['color_state'])
  actual=appearance.color_state;require(actual is not None,'colors: active palette missing')
  require(dict(actual.effective)==dict(predicted.effective)and dict(actual.display)==dict(predicted.display)and dict(actual.indices)==dict(predicted.indices),'colors: active palette/brush realization stale')
  raster=sample_palette(shell,predicted,pump)if pump else {'checked':False,'reason':'actual GDK raster callback required'}
  require(raster['checked'],'colors: no actual palette raster observation')
  receipt['colors']={'target_changed':expected!=before['color_intent'],'intent_and_durable':True,'palette_raster':raster,'palette_rule':'shared measured SystemColors recipe; separate native equivalence gate'}
 if 'icons'in selected:
  import cairo
  from win95lx.control_panel.theme_icons import ROLES
  value=target['icons'];require(shell.theme_icon_values==value,'icons: selected assignments not installed');saved=json.loads(controller.providers['icons'].path.read_text());require(saved['icons']==value,'icons: durable assignments stale');count=0
  for role,pair in value.items():
   for size,file in pair.items():
    expected=cairo.ImageSurface.create_from_png(str(file));mapping=shell.images if size=='large'else shell.small_images;require(surface_signature(mapping.get(ROLES[role]))==surface_signature(expected),'icons: live %s/%s surface differs from target PNG %s'%(role,size,digest(file)));count+=1
  receipt['icons']={'target_changed':value!=before['current'].get('icons'),'mapped_surfaces':count,'both_sizes':True}
 if 'pointers'in selected:
  from gi.repository import Gdk,GdkPixbuf
  value=target['pointers'];scheme=value['scheme']if isinstance(value,dict)else value;overrides=deepcopy(value.get('overrides',{}))if isinstance(value,dict)else{}
  prefs=shell.mouse_preferences;require(prefs.scheme==scheme and prefs.overrides==overrides,'pointers: resolved scheme/overrides stale');saved=json.loads(controller.providers['pointers'].path.read_text());require(saved['scheme']==scheme and saved['overrides']==overrides,'pointers: durable selection stale')
  if 'arrow'in overrides:
   paths=[Path(overrides['arrow'])];raw=paths[0].read_bytes();specs=[(paths[0],(int.from_bytes(raw[10:12],'little'),int.from_bytes(raw[12:14],'little')))]
  else:
   specs=[(Path(shell.assets)/f['file'],tuple(f['hotspot']))for f in shell.pointer_library.definition(scheme,'arrow')['frames']];paths=[path for path,hotspot in specs]
  frames={}
  for path,hotspot in specs:frames.setdefault(pixbuf_signature(GdkPixbuf.Pixbuf.new_from_file(str(path))),set()).add(hotspot)
  checked=[];valid_bindings={(str(path),hotspot)for path,hotspot in specs};cached=[cursor for key,cursor in shell.cursors.items()if key[0]=='arrow'and(key[1],tuple(key[2]))in valid_bindings]
  require(cached,'pointers: no target artwork bound to actual GDK cursor cache')
  for label,window in [('root',Gdk.get_default_root_window()),('shell',shell.get_window())]:
   cursor=window.get_cursor();require(cursor is not None,'pointers: %s GDK cursor missing'%label);require(cursor in cached,'pointers: %s GDK cursor object not bound to target artwork'%label);checked.append(label)
  server=sample_cursor(shell,frames,pump)
  receipt['pointers']={'target_changed':{'scheme':scheme,'overrides':overrides}!=before['current'].get('pointers'),'actual_gdk':checked,'actual_server':server,'animation':'one observed frame belongs to target timeline; timing/sequence not accepted'}
 if 'sounds'in selected:
  from win95lx.control_panel.sound_preferences import BUILTINS,sound_path,wave_details
  from win95lx.sound import preferences
  value=target['sounds'];factory={**BUILTINS,**json.loads((Path(shell.assets)/'sound-library.json').read_text())['schemes']};scheme=value['scheme']if isinstance(value,dict)else value;events=deepcopy(value['events']if isinstance(value,dict)else factory[scheme]);provider=controller.providers['sounds'];applied=provider.controller.applied;backend=provider.controller.backend.preferences();runtime=preferences()
  for label,prefs in [('controller',applied),('backend',backend),('event runtime',runtime)]:require(prefs.scheme==scheme and prefs.events==events,'sounds: %s scheme/events stale'%label)
  files={str(sound_path(v,Path(shell.assets)))for v in events.values()if v}
  for file in files:wave_details(Path(file))
  receipt['sounds']={'target_changed':{'scheme':scheme,'events':events}!=before['current'].get('sounds'),'controller_backend_runtime_match':True,'wav_validated':len(files),'playback':'not exercised'}
 if 'wallpaper'in selected:
  from gi.repository import GdkPixbuf
  import cairo
  provider=controller.providers['wallpaper'];definition=provider._definition(target['wallpaper']);actual=Path(provider._actual_file());require(provider.export_current()==definition,'wallpaper: original association differs from selected source/placement');require(actual.is_file(),'wallpaper: committed file absent');descriptor=json.loads(provider.descriptor_path.read_text());require(descriptor['definition']==definition and descriptor['applied_file']==str(actual)and descriptor['applied_sha256']==digest(actual),'wallpaper: durable original/effective association stale')
  wall=shell.wallpaper;require(wall.mode==definition['mode']and list(wall.pattern_rows)==list(definition['pattern_rows']),'wallpaper: live placement/pattern stale');image=shell.wallpaper_images.get(wall.name);require(image is not None,'wallpaper: actual shell image cache absent')
  pb=GdkPixbuf.Pixbuf.new_from_file(str(actual));expected=GdkPixbuf.Pixbuf.new_from_file(str(actual));w,h=expected.get_width(),expected.get_height();expected_surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);from gi.repository import Gdk
  cr=cairo.Context(expected_surface);Gdk.cairo_set_source_pixbuf(cr,expected,0,0);cr.paint();require(surface_signature(image)==surface_signature(expected_surface),'wallpaper: effective file is not installed in shell image cache')
  native=target['wallpaper'].get('native_256');qualified=False
  if native and (w,h)==(800,600)and shell.display_preferences.palette==1 and shell.display_preferences.dpi==96:
   expected_file=(Path(shell.assets)/native['file']).resolve();require(actual==expected_file and digest(actual)==digest(expected_file),'wallpaper: wrong prepared 800 target file')
   from win95lx.control_panel.theme_appearance import DEFAULT_COLORS
   qualified=appearance.color_intent==DEFAULT_COLORS
  crop=sample_wallpaper(shell,expected,qualified,pump)if pump else {'checked':False,'reason':'no GDK pump'}
  receipt['wallpaper']={'target_changed':definition!=before['current'].get('wallpaper'),'original_and_effective_cache':True,'file_sha256':digest(actual),'crop':crop,'native_limit':'only prepared800 + recorded stock colors; generic/changed palette not native-pixel qualified'}
 if 'screensaver'in selected:
  receipt['screensaver']=assert_screensaver(shell,controller,target['screensaver'],before,pump)
 if 'fonts'in selected or 'metrics'in selected:
  old=before['current'];actual_fonts=appearance.values['fonts'];expected_fonts=deepcopy(old['fonts']);preset=target['fonts']
  if 'fonts'in selected:
   expected_fonts=deepcopy(preset)
   if 'metrics'not in selected:
    for role in expected_fonts:
     if role!='icon':
      for field in ('height','width'):expected_fonts[role][field]=old['fonts'][role][field]
  elif 'metrics'in selected:
   for role in expected_fonts:
    if role!='icon':
     for field in ('height','width'):expected_fonts[role][field]=preset[role][field]
  require(actual_fonts==expected_fonts,'fonts/metrics: actual owned LOGFONT fields differ')
  if 'fonts'in selected:receipt['fonts']={'target_changed':expected_fonts!=old['fonts'],'owned_logfont_fields':True,'glyph_raster':'separate qualified-font gate'}
  if 'metrics'in selected:
   expected_metrics=deepcopy(target['metrics'])
   for field in ('icon_spacing_x','icon_spacing_y','icon_wrap'):expected_metrics[field]=old['metrics'][field]
   require(appearance.values['metrics']==expected_metrics,'metrics: actual owned sizes differ');receipt['metrics']={'target_changed':expected_metrics!=old['metrics'],'owned_metric_fields':True,'geometry':'separate native frame gates'}
 require(set(receipt)==set(selected),'selected component oracle omitted: '+str(set(selected)-set(receipt)))
 return receipt

def sample_palette(shell,predicted,pump):
 import cairo
 from gi.repository import Gtk,Gdk
 from win95lx.shell.widgets import Painter
 from win95lx.assets.live_regions import tagged_context,present
 from win95lx.control_panel.display_preferences import color_surface
 from win95lx.control_panel.theme_appearance import appearance
 roles=('ButtonFace','Window','ActiveTitle','Hilight');width,height=128,16;win=Gtk.Window(type=Gtk.WindowType.POPUP);win.set_accept_focus(False);win.set_decorated(False);area=Gtk.DrawingArea();area.set_size_request(width,height);win.add(area);win.move(5,35)
 def draw(_area,cr):
  frame=cairo.ImageSurface(cairo.FORMAT_RGB24,width,height);ctx=tagged_context(cairo.Context(frame),width,height,appearance.color_state);p=Painter(ctx,shell.font)
  for i,role in enumerate(roles):p.fill(i*32,0,32,16,role)
  cr.set_source_surface(present(frame,color_surface(frame,shell.display_preferences.palette),shell.display_preferences.palette,ctx),0,0);cr.paint();return False
 area.connect('draw',draw)
 try:
  win.show_all();pump(.1);x,y=win.get_position();pb=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),x,y,width,height);raw=pb.get_pixels();stride=pb.get_rowstride();channels=pb.get_n_channels();points=0
  for i,role in enumerate(roles):
   require(role in predicted.indices,'colors: selected raster role unqualified '+role);tile=predicted.indices[role]
   for yy in range(8):
    for xx in range(8):
     index=tile[((yy+4)%8)*8+xx];logical=predicted.palette[index if index<10 else index-236];expected=tuple(((v>>2)<<2)|(3 if(v>>2)&1 else 0)for v in logical);off=(yy+4)*stride+(i*32+8+xx)*channels;require(tuple(raw[off:off+3])==expected,'colors: real GDK palette raster stale '+role);points+=1
  return {'checked':True,'roles':list(roles),'pixels':points,'scope':'actual fixture role swatches via shared painter; not whole desktop/native equivalence'}
 finally:win.destroy();pump(.04)

def sample_wallpaper(shell,pixbuf,qualified,pump):
 from gi.repository import Gdk
 screen=shell.get_screen();sw,sh=screen.get_width(),screen.get_height();x,y=sw-10,sh-50;root=Gdk.get_default_root_window();pb=Gdk.pixbuf_get_from_window(root,x,y,8,8)
 require(pb is not None,'wallpaper: desktop crop unavailable')
 if not qualified:return {'checked':False,'captured':True,'reason':'current size/palette state not in prepared native pixel qualification'}
 # Caller must ensure this physical crop is uncovered; root fixture positions
 # its591x451 sheet away from lower-right sample. Refuse visible overlap.
 from gi.repository import Gtk
 for win in Gtk.Window.list_toplevels():
  if win is shell or not win.get_visible()or not win.get_window():continue
  wx,wy=win.get_position();ww,wh=win.get_size();require(not(wx<x+8 and x<wx+ww and wy<y+8 and y<wy+wh),'wallpaper: proposed qualified crop covered by another window')
 raw=pb.get_pixels();rs=pb.get_rowstride();c=pb.get_n_channels();source=pixbuf.get_pixels();ss=pixbuf.get_rowstride();sc=pixbuf.get_n_channels();ox=(sw-pixbuf.get_width())//2;oy=(sh-pixbuf.get_height())//2
 for yy in range(8):
  for xx in range(8):require(tuple(raw[yy*rs+xx*c:yy*rs+xx*c+3])==tuple(source[(y+yy-oy)*ss+(x+xx-ox)*sc:(y+yy-oy)*ss+(x+xx-ox)*sc+3]),'wallpaper: actual qualified desktop crop differs from target source/placement')
 return {'checked':True,'rect':[x,y,8,8],'pixels':64,'source':'independent committed prepared source pixels + centered placement'}


def sample_cursor(shell,frames,pump):
 import ctypes as C
 from gi.repository import Gdk
 require(pump is not None,'pointers: GDK pump required for actual server observation')
 class Cursor(C.Structure):
  _fields_=[('x',C.c_short),('y',C.c_short),('width',C.c_ushort),('height',C.c_ushort),('xhot',C.c_ushort),('yhot',C.c_ushort),('serial',C.c_ulong),('pixels',C.POINTER(C.c_ulong)),('atom',C.c_ulong),('name',C.c_char_p)]
 x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');fix=C.CDLL('libXfixes.so.3');x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;d=x.XOpenDisplay(None);require(d,'pointers: cannot open owned X display');x.XCloseDisplay.argtypes=[C.c_void_p];x.XSync.argtypes=[C.c_void_p,C.c_int];x.XFree.argtypes=[C.c_void_p];t.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];fix.XFixesGetCursorImage.argtypes=[C.c_void_p];fix.XFixesGetCursorImage.restype=C.POINTER(Cursor)
 pointer=Gdk.Display.get_default().get_default_seat().get_pointer();_,oldx,oldy=pointer.get_position();screen=shell.get_screen();px,py=screen.get_width()-2,screen.get_height()-50
 try:
  require(t.XTestFakeMotionEvent(d,-1,px,py,0),'pointers: root observation motion failed');x.XSync(d,0);pump(.04);image=fix.XFixesGetCursorImage(d);require(image,'pointers: XFixes cursor unavailable')
  try:
   q=image.contents;require(0<q.width<=256 and 0<q.height<=256,'pointers: invalid server cursor size');raw=bytearray()
   for i in range(q.width*q.height):
    v=q.pixels[i];raw.extend(((v>>16)&255,(v>>8)&255,v&255,(v>>24)&255))
   # XFixes is premultiplied ARGB; normalize target PNG frames likewise.
   normalized=set()
   for (w,h,b),hotspots in frames.items():
    rgba=bytearray(b)
    for i in range(0,len(rgba),4):
     alpha=rgba[i+3]
     for j in range(3):rgba[i+j]=(rgba[i+j]*alpha+127)//255
    for hotspot in hotspots:normalized.add((w,h,bytes(rgba),hotspot))
   require((q.width,q.height,bytes(raw),(q.xhot,q.yhot))in normalized,'pointers: actual server cursor pixels not target timeline');return {'pixels_checked':q.width*q.height,'hotspot':[q.xhot,q.yhot],'coordinate':[px,py],'source':'owned XFixes current cursor, premultiplied normalized'}
  finally:x.XFree(image)
 finally:
  t.XTestFakeMotionEvent(d,-1,oldx,oldy,0);x.XSync(d,0);pump(.04);x.XCloseDisplay(d)


def assert_screensaver(shell,controller,target,before,pump):
 """Real Apply/idle configuration only; never launch or simulate a saver."""
 import time,math
 from dataclasses import asdict
 from win95lx.apps.screensaver_host import ScreenSaverHost,X11Idle,SaverTasks
 from win95lx.apps.screensaver_ownership import SaverOwnership
 from win95lx.control_panel.screensaver_preferences import ScreenSaverPreferences,ScreenSaverIdle
 from win95lx.control_panel.screensaver_runtime import WineScreenSaverRuntime,ScreenSaverCatalog
 require(type(target)is dict and set(target)in ({'saver'},{'saver','wait_minutes'}),'screensaver: malformed selected target')
 old=before['current'].get('screensaver');require(old is not None,'screensaver: no before-provider readback')
 value=ScreenSaverPreferences(target['saver'],target.get('wait_minutes',old['wait_minutes'])).validate();expected=asdict(value)
 provider=controller.providers.get('screensaver');require(provider is not None,'screensaver: provider absent, cannot accept eighth component')
 host=provider.host
 require(type(host)is ScreenSaverHost and type(host.catalog)is ScreenSaverCatalog,'screensaver: real host/catalog required')
 require(type(host.runtime)is WineScreenSaverRuntime and type(host.idle_runtime)is WineScreenSaverRuntime,'screensaver: real Wine backends required')
 require(type(host.idle)is ScreenSaverIdle and type(host.tasks)is SaverTasks and type(host.ownership)is SaverOwnership,'screensaver: real scheduler/tasks/ownership required')
 require(host.tasks.runtime is host.runtime and host.idle.runtime is host.idle_runtime and host.runtime is not host.idle_runtime,'screensaver: foreground/idle runtime routing incorrect')
 require(host.runtime.catalog is host.catalog and host.idle_runtime.catalog is host.catalog,'screensaver: foreground/idle catalogue routing differs')
 require(asdict(host.applied)==expected,'screensaver: host applied target stale')
 require(json.loads(host.path.read_text())==expected,'screensaver: durable selected config stale')
 require(asdict(host.pending)==before['screensaver_host']['pending'],'screensaver: independent Display pending selection consumed')
 if expected!=old:require(host.apply_generation>before['screensaver_host']['apply_generation'],'screensaver: changed target did not schedule a new generation')
 deadline=time.monotonic()+20
 while (asdict(host.idle.preferences)!=expected or (value.saver and host.idle.last_idle is None)):
  if time.monotonic()>deadline:raise AssertionError('screensaver: real idle scheduler did not converge/read XSS')
  require(not host.error,'screensaver: runtime error '+host.error);require(pump is not None,'screensaver: real GLib pump required');pump(.02)
 require(not host.error,'screensaver: runtime error '+host.error)
 require(host.idle_source is not None and not host.closed and not host.idle.closed,'screensaver: natural idle routing disabled')
 require(host.idle.process is None and host.runtime._process is None and host.idle_runtime._process is None,'screensaver: Apply unexpectedly launched a presentation')
 reader=X11Idle()
 try:idle_seconds=reader.seconds()
 finally:reader.close()
 require(isinstance(idle_seconds,(int,float))and math.isfinite(idle_seconds)and 0<=idle_seconds<value.wait_minutes*60,'screensaver: invalid/unsafe actual XSS idle measurement')
 require(type(host.ownership.state.ready)is bool and host.ownership.state.ready,'screensaver: actual ownership preflight not ready')
 files={};marker=None
 if value.saver:
  catalog_path=Path(shell.assets)/'screensavers/catalog.json';document=json.loads(catalog_path.read_text());require(value.saver in document['presentations'],'screensaver: selected catalog ID absent');row=document['presentations'][value.saver]
  require(host.catalog.resolve(value.saver)==row,'screensaver: host catalogue target differs from installed catalogue');host.catalog.validate(value.saver);host.catalog.profile(value.saver,validate=True)
  for name,expected_hash in row['files'].items():
   source=Path(shell.assets)/'screensavers'/row['directory']/name;require(digest(source)==expected_hash,'screensaver: original catalogue file changed '+name);installed=host.runtime._destination(value.saver)/name;require(installed.is_file()and digest(installed)==expected_hash,'screensaver: prepared program/data binding stale '+name);files[name]=expected_hash
  for label,runtime in [('foreground',host.runtime),('idle',host.idle_runtime)]:
   available,reason=runtime.availability(value.saver,'fullscreen');require(available,'screensaver: '+label+' unavailable '+reason);require(runtime.ready(value.saver),'screensaver: '+label+' actual prefix/fingerprint not prepared')
  marker_path=host.runtime._marker(value.saver);marker={'sha256':digest(marker_path),'fingerprint':json.loads(marker_path.read_text())['fingerprint']}
 return {'target_changed':expected!=old,'catalog_id':value.saver,'wait_minutes':value.wait_minutes,'actual_json':True,'catalog_files':files,'prepared_marker':marker,'apply_generation':host.apply_generation,'idle_preferences':asdict(host.idle.preferences),'natural_idle_seconds':host.idle.last_idle,'independent_xss_seconds':idle_seconds,'ownership':{'ready':host.ownership.state.ready,'active':host.ownership.state.active,'external_inhibited':host.ownership.state.external_inhibited,'mode':host.ownership.state.mode},'routing':'actual distinct foreground/idle Wine runtime instances; natural timer + XSS observed','rendering':'NOT tested here; original presentation fullscreen/configure/preview require separate per-program Wine gates'}
