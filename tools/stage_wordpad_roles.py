"""Prepare WordPad control roles from independent original coordinate vectors."""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import argparse,hashlib,json,os,sys,tempfile,zlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from pixels import read
from win95lx.control_panel.theme_preferences import native_256_component

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def checked(root,name,expected):
 path=root/name
 if digest(path)!=expected:raise ValueError('WordPad reference changed: '+name)
 return path

def stage(output,*,project_root=ROOT,reference=None):
 root=Path(project_root);output=Path(output);reference=Path(reference or ROOT/'config/wordpad-color-role-reference.json')
 spec=json.loads(reference.read_bytes())
 if spec.get('schema')!=1:raise ValueError('Unknown WordPad color-role schema.')
 for name,sha in spec['pins'].items():checked(root,name,sha)
 originals={};planes={};evidence={};pending={};records=[]
 for asset,item in spec['items'].items():
  if Path(asset).name!=asset or not asset.endswith('.png'):raise ValueError('Invalid WordPad asset name.')
  file=checked(output,asset,item['source_sha256']);w,h,pixels=read(file)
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
   states.append((width,pixels,colors))
  pairs={(a,b):i for i,(a,b)in enumerate(zip(states[1][2],states[2][2]))}
  if len(pairs)!=25 or any(a==b for a,b in zip(states[1][2],states[2][2])):raise ValueError('Ambiguous WordPad color vectors.')
  for asset,profile,entry in members:
   w,h,original=originals[asset];x,y=entry['origin']
   if x<80 or y<65 or x+w>680 or y+h>476:raise ValueError('WordPad control escaped original window.')
   crops=[[pixel for yy in range(y,y+h)for pixel in pixels[yy*width+x:yy*width+x+w]]for width,pixels,colors in states]
   if crops[0]!=original:raise ValueError('WordPad control is not the exact staged source: '+asset)
   cells=bytearray()
   for source,a,b in zip(original,crops[1],crops[2]):
    code=pairs.get((a,b),254)
    if code<25 and source!=states[0][2][code]:code=254
    if code==254 and(a!=source or b!=source):raise ValueError('Unclassified changed WordPad control pixel: '+asset)
    cells.append(code)
   if not set(spec['items'][asset]['required_roles'])<=set(cells):raise ValueError('Missing required WordPad control role.')
   if asset in planes and planes[asset]!=cells:raise ValueError('Native profile role planes disagree: '+asset)
   planes[asset]=cells;evidence.setdefault(asset,[]).append(dict(profile=profile,reference=refid,origin=[x,y]))
 frames={}
 for asset,item in spec['items'].items():
  if set(item['profiles'])!={'classic','ie4','plus'}or len(evidence.get(asset,()))!=3:raise ValueError('Missing independent WordPad profile evidence.')
  cells=planes[asset];name=asset.removesuffix('.png')+'.roles.zlib';packed=zlib.compress(bytes(cells));pending[name]=packed
  frames[asset]=dict(source_sha256=item['source_sha256'],size=item['size'],roles=name,roles_sha256=hashlib.sha256(packed).hexdigest(),required_roles=item['required_roles'],role_counts=dict(Counter(cells)),native_profiles=evidence[asset])
  records.append(dict(output=name,source=str(reference),source_sha256=digest(reference),type='INDEPENDENT_NATIVE_WORDPAD_COORDINATE_ROLES',native_profiles=evidence[asset]))
 document=dict(schema=1,scope=spec['scope'],reference_sha256=digest(reference),frames=frames)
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
