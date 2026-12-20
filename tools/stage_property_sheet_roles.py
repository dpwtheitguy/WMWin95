"""Stage source-bound property-sheet roles from independent native vectors."""
from pathlib import Path
from collections import Counter
import argparse,hashlib,json,os,sys,tempfile,zlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from win95lx.control_panel.theme_preferences import native_256_component
from pixels import read

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def checked(root,name,expected):
 path=root/name
 if digest(path)!=expected:raise ValueError('Changed original frame input: '+name)
 return path

def fields(path):
 return dict(line.split('=',1)for line in path.read_text().splitlines()if '='in line)
def native_fields(path,kind='key-value'):
 if kind=='key-value':return fields(path)
 if kind!='datetime-theme1':raise ValueError('Unknown native metadata format.')
 data=json.loads(path.read_bytes())
 if data.get('probe')!='datetime-theme1' or data.get('os')!=[4,0,1111]:raise ValueError('Wrong Date/Time reference identity.')
 screen=data.get('screen');rect=data.get('window');values=data.get('colors')
 if (not isinstance(screen,list)or len(screen)!=2 or not isinstance(rect,list)or len(rect)!=4
     or any(type(v)is not int for v in screen+rect)
     or not isinstance(values,list)or len(values)!=25
     or any(type(v)is not int or not 0<=v<=0xffffff for v in values)):
  raise ValueError('Invalid Date/Time metadata bounds or colors.')
 result=dict(width=str(screen[0]),height=str(screen[1]),rect=','.join(map(str,rect)))
 for key,native in (('bpp','bpp'),('dpi','dpi'),('locale','lcid'),('tab','tab')):
  if type(data.get(native))is not int:raise ValueError('Invalid Date/Time native condition.')
  result[key]=str(data[native])
 result.update({'color'+str(i):str(value)for i,value in enumerate(values)})
 return result

def dynamic_mask(entry,width,height):
 """Explicit dynamic/quarantined artwork is never inferred as a fixed role."""
 regions=entry.get('dynamic_regions')
 if regions is None:return None
 if (not isinstance(regions,dict)or set(regions)-{'rectangles','circles'}
     or not isinstance(entry.get('dynamic_scope'),str)or not entry['dynamic_scope'].strip()):
  raise ValueError('Dynamic frame exclusions need explicit scope.')
 if any(not isinstance(regions.get(kind,[]),list)for kind in ('rectangles','circles')):
  raise ValueError('Dynamic region collections must be lists.')
 mask=bytearray(width*height)
 for rect in regions.get('rectangles',[]):
  if (not isinstance(rect,list)or len(rect)!=4 or any(type(v)is not int for v in rect)
      or min(rect[:2])<0 or min(rect[2:])<1 or rect[0]+rect[2]>width or rect[1]+rect[3]>height):
   raise ValueError('Dynamic rectangle escaped its frame.')
  x,y,w,h=rect
  for yy in range(y,y+h):mask[yy*width+x:yy*width+x+w]=bytes([1])*w
 for circle in regions.get('circles',[]):
  if (not isinstance(circle,list)or len(circle)!=3 or any(type(v)is not int for v in circle)
      or circle[2]<1 or circle[0]-circle[2]<0 or circle[1]-circle[2]<0
      or circle[0]+circle[2]>width or circle[1]+circle[2]>height):
   raise ValueError('Dynamic circle escaped its frame.')
  x,y,r=circle
  for yy in range(y-r,y+r):
   for xx in range(x-r,x+r):
    if (xx+.5-x)**2+(yy+.5-y)**2<r*r:mask[yy*width+xx]=1
 return mask
def colors(data):
 result=[]
 for index in range(25):
  value=int(data['color'+str(index)])
  result.append(tuple(native_256_component((value>>shift)&255)for shift in (0,8,16))+(255,))
 return result

def stage(output,*,project_root=ROOT,reference=None):
 root=Path(project_root);output=Path(output)
 reference=reference or ROOT/'config/property-sheet-role-reference.json'
 spec=json.loads(Path(reference).read_bytes())
 if spec.get('schema')!=1:raise ValueError('Unknown property-sheet reference schema.')
 for name,expected in spec['pins'].items():checked(root,name,expected)
 pending={};catalogue={};records=[]
 for entry in spec['frames']:
  asset=entry['asset'];source=output/asset
  if digest(source)!=entry['source_sha256']:raise ValueError('Changed source asset: '+asset)
  width,height,original=read(source);states=[];excluded=dynamic_mask(entry,width,height)
  for label in ('stock','first','second'):
   row=entry[label];image=checked(root,row['image'],row['image_sha256']);metadata=native_fields(checked(root,row['metadata'],row['metadata_sha256']),entry.get('metadata_format','key-value'))
   if any(metadata[k]!=v for k,v in dict(width='800',height='600',bpp='8',dpi='96',locale='1033',tab=str(entry['tab'])).items()):raise ValueError('Mismatched native property-sheet conditions.')
   x,y,ww,hh=map(int,metadata['rect'].split(','));sw,sh,pixels=read(image)
   if (sw,sh)!=(int(metadata['width']),int(metadata['height'])):raise ValueError('Native screen metadata does not match capture.')
   rx,ry,w,h=entry.get('region',(0,0,ww,hh))
   if rx<0 or ry<0 or rx+w>ww or ry+h>hh:raise ValueError('Native control crop escaped its window.')
   x+=rx;y+=ry
   if (w,h)!=(width,height)or x<0 or y<0 or x+w>sw or y+h>sh:raise ValueError('Mismatched native bounds.')
   crop=[pixel for yy in range(y,y+h)for pixel in pixels[yy*sw+x:yy*sw+x+w]]
   states.append((crop,colors(metadata)))
  (stock,baseline),(first,pa),(second,pb)=states
  pairs={(a,b):i for i,(a,b)in enumerate(zip(pa,pb))}
  if len(pairs)!=25 or any(a==b for a,b in zip(pa,pb)):raise ValueError('Ambiguous native color vectors.')
  cells=bytearray();unclassified=source_mismatch=0
  for index,(original_pixel,stock_pixel,a,b) in enumerate(zip(original,stock,first,second)):
   if excluded is not None and excluded[index]:cells.append(254);continue
   code=pairs.get((a,b),254)
   if code<25 and stock_pixel!=baseline[code]:code=254
   if code<25 and original_pixel!=baseline[code]:source_mismatch+=1;code=254
   if code==254 and(a!=stock_pixel or b!=stock_pixel):unclassified+=1
   cells.append(code)
  for field,value in (('max_source_mismatch',source_mismatch),('max_changed_unclassified',unclassified)):
   if field in entry:
    limit=entry[field]
    if type(limit)is not int or limit<0:raise ValueError('Invalid native frame discrepancy limit.')
    if value>limit:raise ValueError('Native frame discrepancy gate failed: '+entry.get('key',asset)+' '+field)
  required=entry.get('required_roles',(2,9,15))
  if not set(required)<=set(cells):raise ValueError('Missing required control roles: '+entry.get('key',asset)+' '+str(sorted(set(cells))))
  key=entry.get('key',asset)
  if key in catalogue:raise ValueError('Duplicate property-sheet role key.')
  name=key.removesuffix('.png')+'.roles.zlib';packed=zlib.compress(bytes(cells));pending[name]=packed
  catalogue[key]=dict(source=asset,required_roles=list(entry.get('required_roles',(2,9))),source_sha256=entry['source_sha256'],roles=name,roles_sha256=hashlib.sha256(packed).hexdigest(),size=[width,height],profile=entry['profile'],source_mismatch_pixels=source_mismatch,unclassified_changed_pixels=unclassified,role_counts=dict(Counter(cells)))
  if excluded is not None:
   catalogue[key].update(dynamic_excluded_pixels=sum(excluded),dynamic_regions=entry['dynamic_regions'],dynamic_scope=entry['dynamic_scope'])
  records.append(dict(output=name,source=entry['first']['image'],source_sha256=entry['first']['image_sha256'],type='NATIVE_COORDINATE_COLOR_ROLES',profile=entry['profile'],unclassified_changed_pixels=unclassified))
 fixed=[]
 for entry in spec.get('fixed_art',[]):
  source=output/entry['asset']
  if digest(source)!=entry['source_sha256']:raise ValueError('Changed fixed-art source.')
  width,height,original=read(source)
  for label in ('stock','first','second'):
   row=entry[label];meta=fields(checked(root,row['metadata'],row['metadata_sha256']));image=checked(root,row['image'],row['image_sha256'])
   if any(meta[k]!=v for k,v in dict(width='800',height='600',bpp='8',dpi='96',locale='1033',tab=str(entry['tab'])).items()):raise ValueError('Mismatched fixed-art conditions.')
   x,y,ww,hh=map(int,meta['rect'].split(','));rx,ry,w,h=entry['region'];sw,sh,pixels=read(image)
   if (sw,sh)!=(800,600)or (w,h)!=(width,height)or rx<0 or ry<0 or rx+w>ww or ry+h>hh:raise ValueError('Invalid fixed-art bounds.')
   crop=[pixel for yy in range(y+ry,y+ry+h)for pixel in pixels[yy*sw+x+rx:yy*sw+x+rx+w]]
   if crop!=original:raise ValueError('Native fixed-art exception changed: '+entry['key'])
  fixed.append(dict(asset=entry['asset'],profile=entry['profile'],source_sha256=entry['source_sha256'],native_states=3,pixels=width*height))
 document=dict(schema=1,scope=spec['scope'],frames=catalogue,fixed_art=fixed)
 pending['property-sheet-roles.json']=(json.dumps(document,indent=2)+'\n').encode()
 records.append(dict(output='property-sheet-roles.json',source=str(reference),source_sha256=digest(Path(reference)),type='SOURCE_BOUND_PROPERTY_FRAME_CATALOGUE'))
 # No partially computed set is published when an input fails validation.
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
