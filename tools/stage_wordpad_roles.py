"""Prepare WordPad control roles from independent original coordinate vectors."""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import argparse,hashlib,json,os,sys,tempfile,zlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from pixels import read
from win95lx.control_panel.theme_preferences import native_256_component
from win95lx.control_panel.system_colors import SystemColors
from win95lx.apps.theme_frame import SYSTEM_COLORS
from win95lx.control_panel.palette_icon import PaletteIcon,nearest_index
import cairo
from array import array

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def checked(root,name,expected):
 path=root/name
 if digest(path)!=expected:raise ValueError('WordPad reference changed: '+name)
 return path

def lifetime_planes(root,spec,originals,planes,capture):
 """Derive birth/XOR coordinates from independent fresh-window vectors.

 Also check causal born-green/live-red/born-red and born-custom/live-default/
 born-default captures. These distinguish cached indices from logical RGB.
 """
 result={}
 for asset,item in spec.get('lifetimes',{}).items():
  w,h,original=originals[asset];profile_planes=[]
  extras=item.get('extras',[])
  if not isinstance(extras,list)or len(extras)>8:raise ValueError('Invalid WordPad fringe set.')
  for extra in extras:
   if not isinstance(extra,dict)or set(extra)!={'rect','birth_role'}:raise ValueError('Invalid WordPad fringe operation.')
   rect=extra['rect'];role=extra['birth_role']
   if not isinstance(rect,list)or len(rect)!=4 or any(type(v)is not int for v in rect)or type(role)is not int or not 0<=role<25:raise ValueError('Invalid WordPad fringe geometry.')
   x,y,rw,rh=rect
   if min(x,y)<0 or min(rw,rh)<1 or x+rw>w or y+rh>h+16 or rw*rh>4096:raise ValueError('WordPad fringe escaped its control.')
  if set(item['profiles'])!={'classic','ie4','plus'}:raise ValueError('Missing WordPad lifetime profile.')
  for profile,groups in item['profiles'].items():
   if extras and set(groups)!={'existing','fresh','ink','palette'}:raise ValueError('Missing WordPad fringe lifetime sequence.')
   loaded={};extra_crops={}
   for group,entries in groups.items():
    states=[];previous=None
    for n,entry in enumerate(entries):
     meta=json.loads(checked(root,entry['metadata'],entry['metadata_sha256']).read_bytes())
     sw,sh,pixels=capture(entry['image'],entry['image_sha256'])
     if meta['screen']!=[800,600]or(sw,sh)!=(800,600)or meta['window']!=[80,65,600,411]or meta['bpp']!=8 or meta['dpi']!=96 or meta['lcid']!=1033 or meta['os']!=[4,0,1111]:raise ValueError('Mismatched WordPad lifetime conditions.')
     colors={role:tuple((value>>shift)&255 for shift in(0,8,16))for role,value in zip(SYSTEM_COLORS,meta['colors'])}
     if len(meta['colors'])!=25:raise ValueError('Incomplete WordPad lifetime colors.')
     state=SystemColors.prepare(colors,{},previous);previous=state
     x,y=spec['items'][asset]['profiles'][profile]['origin']
     crop=[pixel for yy in range(y,y+h)for pixel in pixels[yy*sw+x:yy*sw+x+w]]
     fringe=[]
     for extra in extras:
      ex,ey,ew,eh=extra['rect']
      if x+ex+ew>680 or y+ey+eh>476:raise ValueError('WordPad fringe escaped native window.')
      fringe.append([pixel for yy in range(y+ey,y+ey+eh)for pixel in pixels[yy*sw+x+ex:yy*sw+x+ex+ew]])
     extra_crops[group,n]=fringe
     states.append((colors,state,crop))
    if len(states)!=3:raise ValueError('Incomplete WordPad lifetime sequence.')
    loaded[group]=states
   fresh=loaded['fresh'];birth=bytearray([254])*len(original);xor=bytearray(birth)
   def physical(state,index):
    if not(index<10 or index>=246):raise ValueError('Unqualified WordPad middle palette index.')
    return tuple(native_256_component(c)for c in state.palette[index if index<10 else index-236])+(255,)
   def role_index(state,role):
    tile=state.indices.get(SYSTEM_COLORS[role])
    if tile is None or len(set(tile))!=1:raise ValueError('Unqualified WordPad lifetime brush.')
    return tile[0]
   pairs={(physical(a[1],role_index(a[1],role)),physical(b[1],role_index(b[1],role))):role for role in range(25)for a,b in[(fresh[1],fresh[2])]}
   if len(pairs)!=25:raise ValueError('Ambiguous WordPad lifetime vectors.')
   for i,code in enumerate(planes[asset]):
    values=[entry[2][i]for entry in fresh]
    if code==254:
     role=pairs.get(tuple(values[1:]),254)
     if role!=254 and values[0]==physical(fresh[0][1],role_index(fresh[0][1],role)):birth[i]=role
     elif any(value!=original[i]for value in values):raise ValueError('Unclassified WordPad birth coordinate.')
    elif any(value!=physical(state,role_index(state,code))for (_,state,_),value in zip(fresh,values)):
     if not all(value==physical(state,role_index(state,code)^role_index(state,18))for (_,state,_),value in zip(fresh,values)):raise ValueError('Unclassified WordPad XOR coordinate.')
     xor[i]=code
   # Independently observed sequences qualify both static cache and XOR.
   for group,states in loaded.items():
    born=None
    for n,(_,state,crop)in enumerate(states):
     if group=='fresh'or n==0 or(group in('ink','palette')and n==2):born=state
     for i,(a,b)in enumerate(zip(birth,xor)):
      if a!=254:expected=physical(state,role_index(born,a))
      elif b!=254:expected=physical(state,role_index(state,b)^role_index(born,18))
      elif planes[asset][i]!=254:expected=physical(state,role_index(state,planes[asset][i]))
      else:expected=original[i]
      if expected!=crop[i]:raise ValueError('WordPad lifetime causal gate failed: '+asset+' '+profile+' '+group+' '+str(n)+' '+str(i))
     for extra,actual in zip(extras,extra_crops[group,n]):
      expected=physical(state,role_index(born,extra['birth_role']))
      if any(value!=expected for value in actual):raise ValueError('WordPad fringe causal gate failed: '+asset+' '+profile+' '+group+' '+str(n))
   profile_planes.append((bytes(birth),bytes(xor)))
  if len(set(profile_planes))!=1:raise ValueError('WordPad lifetime profile coordinates disagree.')
  result[asset]=profile_planes[0]
 return result

def qualify_caption_icon(root,output,spec,capture):
 entry=spec.get('caption_icon')
 if entry is None:return None
 source=entry['source']
 if Path(source).name!=source or entry.get('size')!=[16,16]or entry.get('origin')!=[86,70]:raise ValueError('Unqualified WordPad caption icon geometry.')
 file=checked(output,source,entry['source_sha256']);original=cairo.ImageSurface.create_from_png(str(file));PaletteIcon(original)
 if set(entry['profiles'])!={'classic','ie4','plus'}or set(entry['api'])!=set(entry['profiles']):raise ValueError('Missing native caption icon profile.')
 for profile,api in entry['api'].items():
  data=json.loads(checked(root,api['path'],api['sha256']).read_bytes())
  if data.get('probe')!='nearest-logical-palette1'or data.get('source_rgb')!=[0,0,191]or len(data['default_entries'])!=20 or len(data['cases'])!=175:raise ValueError('Unqualified native nearest-palette API evidence.')
  for case in data['cases']:
   palette=[tuple(color[:3])for color in data['default_entries']];palette[9]=tuple(case['face'])
   if nearest_index(data['source_rgb'],palette)!=case['index']:raise ValueError('Native nearest-palette API mismatch.')
 for profile,groups in entry['profiles'].items():
  if set(groups)!={'vectors','fonts','palette','near','cache'}:raise ValueError('Missing native icon lifetime sequence.')
  for group,states in groups.items():
   previous=None;model=None
   if len(states)!=3:raise ValueError('Incomplete native icon lifetime sequence.')
   for item in states:
    meta=json.loads(checked(root,item['metadata'],item['metadata_sha256']).read_bytes());sw,sh,pixels=capture(item['image'],item['image_sha256'])
    if meta['screen']!=[800,600]or(sw,sh)!=(800,600)or meta['window']!=[80,65,600,411]or meta['bpp']!=8 or meta['dpi']!=96 or meta['lcid']!=1033 or meta['os']!=[4,0,1111]or meta['system_metrics'][-2:]!=[16,16]:raise ValueError('Mismatched native caption icon conditions.')
    colors={role:tuple((value>>shift)&255 for shift in(0,8,16))for role,value in zip(SYSTEM_COLORS,meta['colors'])}
    state=SystemColors.prepare(colors,{},previous);previous=state
    if item['new_window']:model=PaletteIcon(original)
    if model is None:raise ValueError('Icon sequence has no creation state.')
    sprite=model.prepare(state)
    if not model.qualified:raise ValueError('Caption icon palette is unqualified.')
    surface=cairo.ImageSurface(cairo.FORMAT_RGB24,16,16);cr=cairo.Context(surface)
    background=state.brushes['ActiveTitle']
    if not isinstance(background,tuple):raise ValueError('Unqualified caption background brush.')
    cr.set_source_rgb(*(v/255 for v in background));cr.paint();cr.set_source_surface(sprite.surface);cr.paint();surface.flush();values=array('I');values.frombytes(surface.get_data())
    x,y=entry['origin']
    for yy in range(16):
     for xx in range(16):
      value=values[yy*16+xx];actual=(value>>16&255,value>>8&255,value&255,255)
      if actual!=pixels[(y+yy)*sw+x+xx]:raise ValueError('Native caption icon pixel mismatch: '+profile+' '+group)
 return dict(operation='birth-nearest-stock-device-palette',source=source,source_sha256=entry['source_sha256'],size=[16,16],native_profiles=sorted(entry['profiles']))

def stage(output,*,project_root=ROOT,reference=None):
 root=Path(project_root);output=Path(output);reference=Path(reference or ROOT/'config/wordpad-color-role-reference.json')
 spec=json.loads(reference.read_bytes())
 if spec.get('schema')!=1:raise ValueError('Unknown WordPad color-role schema.')
 for name,sha in spec['pins'].items():checked(root,name,sha)
 originals={};planes={};evidence={};pending={};records=[]
 for asset,item in spec['items'].items():
  if Path(asset).name!=asset or not asset.endswith('.png'):raise ValueError('Invalid WordPad asset name.')
  if item.get('birth_scroll_width')not in (None,13):raise ValueError('Unqualified WordPad metric variant.')
  source=item.get('source',asset)
  if Path(source).name!=source:raise ValueError('Invalid WordPad source name.')
  file=checked(output,source,item['source_sha256']);w,h,pixels=read(file)
  if [w,h]!=item['size']:raise ValueError('WordPad source dimensions changed.')
  originals[asset]=(w,h,pixels)
 @lru_cache(maxsize=3)
 def capture(name,sha):return read(checked(root,name,sha))
 for refid,ref in sorted(spec['references'].items()):
  members=[(asset,profile,entry)for asset,item in spec['items'].items()for profile,entry in item['profiles'].items()if entry['reference']==refid]
  if not members:raise ValueError('Unbound WordPad native reference.')
  states=[]
  for label in ('stock','first','second'):
   entry=ref[label];meta=json.loads(checked(root,entry['metadata'],entry['metadata_sha256']).read_bytes())
   width,height,pixels=capture(entry['image'],entry['image_sha256'])
   if meta['screen']!=[800,600]or (width,height)!=(800,600)or meta['window']!=[80,65,600,411]or meta['bpp']!=8 or meta['dpi']!=96 or meta['lcid']!=1033 or meta['os']!=[4,0,1111]:raise ValueError('Mismatched native WordPad conditions.')
   colors=[tuple(native_256_component((value>>shift)&255)for shift in (0,8,16))+(255,)for value in meta['colors']]
   if len(colors)!=25:raise ValueError('Incomplete native color vector.')
   if any(spec['items'][asset].get('birth_scroll_width')==13 for asset,_,_ in members):
    import struct
    ncm=bytes.fromhex(meta['ncm_hex'])
    if len(ncm)!=340 or struct.unpack_from('<2i',ncm,8)!=(13,13):raise ValueError('Mismatched native WordPad birth scroll metrics.')
   states.append((width,pixels,colors))
  pairs={(a,b):i for i,(a,b)in enumerate(zip(states[1][2],states[2][2]))}
  if len(pairs)!=25 or any(a==b for a,b in zip(states[1][2],states[2][2])):raise ValueError('Ambiguous WordPad color vectors.')
  for asset,profile,entry in members:
   w,h,original=originals[asset];x,y=entry['origin']
   if x<80 or y<65 or x+w>680 or y+h>476:raise ValueError('WordPad control escaped original window.')
   crops=[[pixel for yy in range(y,y+h)for pixel in pixels[yy*width+x:yy*width+x+w]]for width,pixels,colors in states]
   variant=spec['items'][asset].get('birth_scroll_width')==13
   if not variant and crops[0]!=original:raise ValueError('WordPad control is not the exact staged source: '+asset)
   cells=bytearray()
   for source,stock,a,b in zip(original,crops[0],crops[1],crops[2]):
    code=pairs.get((a,b),254)
    if code<25 and stock!=states[0][2][code]:code=254
    if code==254 and(stock!=source or a!=source or b!=source):raise ValueError('Unclassified changed WordPad control pixel: '+asset)
    cells.append(code)
   if not set(spec['items'][asset]['required_roles'])<=set(cells):raise ValueError('Missing required WordPad control role.')
   if asset in planes and planes[asset]!=cells:raise ValueError('Native profile role planes disagree: '+asset)
   planes[asset]=cells;evidence.setdefault(asset,[]).append(dict(profile=profile,reference=refid,origin=[x,y]))
 lifetimes=lifetime_planes(root,spec,originals,planes,capture)
 caption_icon=qualify_caption_icon(root,output,spec,capture)
 frames={}
 for asset,item in spec['items'].items():
  if set(item['profiles'])!={'classic','ie4','plus'}or len(evidence.get(asset,()))!=3:raise ValueError('Missing independent WordPad profile evidence.')
  cells=planes[asset];name=asset.removesuffix('.png')+'.roles.zlib';packed=zlib.compress(bytes(cells));pending[name]=packed
  frames[asset]=dict(source_sha256=item['source_sha256'],size=item['size'],roles=name,roles_sha256=hashlib.sha256(packed).hexdigest(),required_roles=item['required_roles'],role_counts=dict(Counter(cells)),native_profiles=evidence[asset])
  if item.get('source'):frames[asset]['source']=item['source']
  if item.get('birth_scroll_width'):frames[asset]['birth_scroll_width']=item['birth_scroll_width']
  records.append(dict(output=name,source=str(reference),source_sha256=digest(reference),type='INDEPENDENT_NATIVE_WORDPAD_COORDINATE_ROLES',native_profiles=evidence[asset]))
  if asset in lifetimes:
   lifetime=dict(operation='birth-device-indices-xor-birth-buttontext')
   for kind,cells in zip(('birth','xor'),lifetimes[asset]):
    file=asset.removesuffix('.png')+'.'+kind+'.zlib';packed=zlib.compress(cells);pending[file]=packed
    lifetime[kind]=dict(file=file,sha256=hashlib.sha256(packed).hexdigest(),counts=dict(Counter(cells)))
    records.append(dict(output=file,source=str(reference),source_sha256=digest(reference),type='INDEPENDENT_NATIVE_WORDPAD_LIFETIME_ROLES',native_profiles=sorted(spec['lifetimes'][asset]['profiles'])))
   if spec['lifetimes'][asset].get('extras'):lifetime['extras']=spec['lifetimes'][asset]['extras']
   frames[asset]['lifetime']=lifetime

 document=dict(schema=1,scope=spec['scope'],reference_sha256=digest(reference),frames=frames)
 if caption_icon is not None:document['caption_icon']=caption_icon
 pending['wordpad-color-roles.json']=(json.dumps(document,indent=2)+'\n').encode()
 records.append(dict(output='wordpad-color-roles.json',source=str(reference),source_sha256=digest(reference),type='SOURCE_BOUND_WORDPAD_ROLE_CATALOGUE'))
 for name,data in pending.items():
  temporary=None
  try:
   with tempfile.NamedTemporaryFile(dir=output,prefix='.'+name+'-',delete=False)as stream:
    temporary=Path(stream.name);stream.write(data);stream.flush();os.fsync(stream.fileno())
   temporary.chmod(0o644);os.replace(temporary,output/name)
  finally:
   if temporary is not None:temporary.unlink(missing_ok=True)
 return records

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--project-root',type=Path,default=ROOT);args=parser.parse_args()
 print(json.dumps(stage(args.output,project_root=args.project_root),indent=2))
