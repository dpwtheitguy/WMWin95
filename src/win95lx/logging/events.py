"""Closed OCSF 1.3 producer subset, coordinated rotation and bounded readers.

This validates the two emitted classes, not arbitrary OCSF documents. User
messages and raw request payloads must never be passed as structured context.
"""
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import fcntl,json,os,re,stat,time,uuid

DEFAULT_PATH=Path('/var/log/win95lx/events.jsonl')
MAX_RECORD=16384
CHANNELS=('Application','System','Security')
SEVERITIES={1:'Informational',2:'Low',3:'Medium',4:'High',5:'Critical',6:'Fatal'}
ACTIVITIES={1:'Install',2:'Remove',3:'Start',4:'Stop',5:'Restart',6:'Enable',7:'Disable',8:'Update'}

def lock_bounded(fd,operation,timeout=.25):
 deadline=time.monotonic()+timeout
 while True:
  try:fcntl.flock(fd,operation|fcntl.LOCK_NB);return
  except BlockingIOError:
   if time.monotonic()>=deadline:raise TimeoutError('Event log is busy.')
   time.sleep(.005)

def text(value,limit):
 if not isinstance(value,str)or not value.strip()or len(value)>limit or '\x00'in value:raise ValueError('Invalid event text.')
 return value

def event(message,*,source,channel='Application',severity=1,status=0,code='GENERAL',application=None,activity=None,correlation=None,version='development'):
 text(message,4096);text(source,128);text(code,128);text(version,128)
 if channel not in CHANNELS or type(severity)is not int or severity not in SEVERITIES or type(status)is not int or status not in (0,1,2,99):raise ValueError('Invalid event classification.')
 metadata={'version':'1.3.0','product':{'vendor_name':'Win95LX','name':'Win95LX','version':version},'log_name':channel,'log_provider':source,'event_code':code,'uid':str(uuid.uuid4())}
 if correlation is not None:metadata['correlation_uid']=text(correlation,128)
 result={'time':time.time_ns()//1000000,'category_uid':0,'class_uid':0,'activity_id':99,'type_uid':99,'severity_id':severity,'severity':SEVERITIES[severity],'status_id':status,'message':message,'metadata':metadata}
 if application is not None:
  if type(activity)is not int or activity not in ACTIVITIES:raise ValueError('Invalid application activity.')
  result.update(category_uid=6,class_uid=6002,activity_id=activity,type_uid=600200+activity,activity_name=ACTIVITIES[activity],app={'vendor_name':'Unknown','name':text(application,256)})
 elif activity is not None:raise ValueError('Application activity requires an application.')
 return validate(result)

def validate(row):
 if not isinstance(row,dict):raise ValueError('Invalid event.')
 required={'time','category_uid','class_uid','activity_id','type_uid','severity_id','status_id','message','metadata'}
 if not required<=row.keys()or set(row)-required-{'severity','activity_name','app','raw_data','unmapped'}:raise ValueError('Unsupported emitted event fields.')
 for key in ('time','category_uid','class_uid','activity_id','type_uid','severity_id','status_id'):
  if type(row[key])is not int:raise ValueError('Invalid numeric event field.')
 if row['time']<0 or row['severity_id']not in SEVERITIES or row['status_id']not in (0,1,2,99):raise ValueError('Invalid event value.')
 if row['class_uid']==0:
  if (row['category_uid'],row['activity_id'],row['type_uid'])!=(0,99,99)or 'app'in row:raise ValueError('Invalid base event.')
 elif row['class_uid']==6002:
  if row['category_uid']!=6 or row['activity_id']not in ACTIVITIES or row['type_uid']!=600200+row['activity_id']:raise ValueError('Invalid lifecycle event.')
  app=row.get('app',{})
  if not isinstance(app,dict):raise ValueError('Invalid application.')
  text(app.get('name'),256);text(app.get('vendor_name'),256)
  if set(app)!={'name','vendor_name'}:raise ValueError('Unsupported application fields.')
 else:raise ValueError('Unsupported emitted OCSF class.')
 if 'unmapped'in row and row['unmapped']!={'win95lx':{'source_truncated':True}}:raise ValueError('Unsupported custom context.')
 if 'raw_data'in row:text(row['raw_data'],8192)
 text(row['message'],4096);meta=row['metadata']
 if not isinstance(meta,dict)or set(meta)-{'version','product','log_name','log_provider','event_code','uid','correlation_uid','logged_time'}:raise ValueError('Invalid metadata.')
 if meta.get('version')!='1.3.0'or meta.get('log_name')not in CHANNELS:raise ValueError('Invalid schema/channel.')
 for key in ('log_provider','event_code','uid'):text(meta.get(key),128)
 product=meta.get('product',{})
 if not isinstance(product,dict):raise ValueError('Invalid reporting product.')
 if set(product)!={'vendor_name','name','version'}:raise ValueError('Invalid reporting product.')
 for value in product.values():text(value,128)
 if 'logged_time'in meta and (type(meta['logged_time'])is not int or meta['logged_time']<0):raise ValueError('Invalid collection time.')
 if 'correlation_uid'in meta:text(meta['correlation_uid'],128)
 if 'severity'in row and row['severity']!=SEVERITIES[row['severity_id']]:raise ValueError('Severity does not match its ID.')
 if 'activity_name'in row and row['activity_name']!=ACTIVITIES.get(row['activity_id']):raise ValueError('Activity does not match its ID.')
 if len(json.dumps(row).encode())>MAX_RECORD:raise ValueError('Event is too large.')
 return row

class JsonlWriter:
 """All writers hold one stable lock across rotation and append; no copytruncate."""
 def __init__(self,path=DEFAULT_PATH,*,max_bytes=8*1024*1024,backups=5):
  self.path=Path(path)
  if type(max_bytes)is not int or max_bytes<MAX_RECORD or type(backups)is not int or not 1<=backups<=32:raise ValueError('Invalid retention policy.')
  self.max_bytes=max_bytes;self.backups=backups
 def _open(self,path,flags,mode=0o640):
  fd=os.open(path,flags|os.O_NOFOLLOW|os.O_CLOEXEC,mode)
  if not stat.S_ISREG(os.fstat(fd).st_mode):os.close(fd);raise ValueError('Event path is not a regular file.')
  return fd
 def append(self,row):
  data=(json.dumps(validate(row),ensure_ascii=True,separators=(',',':'))+'\n').encode()
  # Setup owns directory creation and permissions, never a producer click handler.
  lock=self._open(self.path.with_name(self.path.name+'.lock'),os.O_RDWR|os.O_CREAT,0o640)
  try:
   lock_bounded(lock,fcntl.LOCK_EX)
   fd=self._open(self.path,os.O_RDWR|os.O_CREAT)
   try:
    if os.fstat(fd).st_size+len(data)>self.max_bytes:
     os.close(fd);fd=None
     for index in range(self.backups,0,-1):
      dest=self.path.with_name(self.path.name+'.'+str(index));src=self.path if index==1 else self.path.with_name(self.path.name+'.'+str(index-1))
      if src.is_symlink()or dest.is_symlink():raise ValueError('Refusing a symbolic event archive.')
      if src.exists():src.replace(dest)
     fd=self._open(self.path,os.O_WRONLY|os.O_CREAT|os.O_EXCL)
    os.lseek(fd,0,os.SEEK_END)
    size=os.fstat(fd).st_size
    if size and os.pread(fd,1,size-1)!=b'\n':os.write(fd,b'\n')
    view=memoryview(data)
    while view:
     count=os.write(fd,view)
     if count<=0:raise OSError('Event append stopped.')
     view=view[count:]
    os.fsync(fd)
   finally:
    if fd is not None:os.close(fd)
  finally:os.close(lock)

@dataclass(frozen=True)
class ReadResult:
 events:tuple
 malformed:int=0
 truncated:bool=False
 error:str=''

def read_events(path=DEFAULT_PATH,*,limit=10000,backups=5,max_bytes=64*1024*1024):
 if type(limit)is not int or not 1<=limit<=100000 or not 0<=backups<=32 or type(max_bytes)is not int or not 0<max_bytes<=512*1024*1024:raise ValueError('Invalid event read limits.')
 path=Path(path);rows=deque(maxlen=limit);bad=0;total=0;truncated=False
 try:
  # Pin open descriptors first: rename rotation cannot splice two logical files.
  handles=[];seen=set();lock=None
  try:
   try:
    lock=os.open(path.with_name(path.name+'.lock'),os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC);lock_bounded(lock,fcntl.LOCK_SH)
   except FileNotFoundError:
    if any((path if i==0 else path.with_name(path.name+'.'+str(i))).exists()for i in range(backups+1)):raise ValueError('Event log lock is missing.')
   for index in range(backups,-1,-1):
    file=path if index==0 else path.with_name(path.name+'.'+str(index))
    try:fd=os.open(file,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    except FileNotFoundError:continue
    info=os.fstat(fd);identity=(info.st_dev,info.st_ino)
    if not stat.S_ISREG(info.st_mode):os.close(fd);raise ValueError('Invalid event file.')
    if identity in seen:os.close(fd);continue
    seen.add(identity);handles.append((os.fdopen(fd,'rb'),info.st_size))
   if lock is not None:os.close(lock);lock=None
   for stream,size in handles:
    while stream.tell()<size:
     line=stream.readline(min(MAX_RECORD+2,size-stream.tell()))
     if not line:break
     total+=len(line)
     if total>max_bytes:truncated=True;break
     if len(line)>MAX_RECORD or not line.endswith(b'\n'):
      bad+=1
      while line and not line.endswith(b'\n')and stream.tell()<size:line=stream.readline(min(MAX_RECORD+2,size-stream.tell()))
      continue
     try:row=validate(json.loads(line))
     except (ValueError,TypeError,KeyError,AttributeError):bad+=1;continue
     if len(rows)==limit:truncated=True
     rows.append(row)
    if total>max_bytes:break
  finally:
   if lock is not None:os.close(lock)
   for stream,_size in handles:stream.close()
  return ReadResult(tuple(reversed(rows)),bad,truncated)
 except (OSError,ValueError):return ReadResult((),bad,truncated,'The event logs could not be read. Check event logging setup and access permissions.')

def search(events,query='',*,channel=None,minimum=1,source=None):
 needle=query.casefold().strip()
 return tuple(e for e in events if (channel is None or e['metadata']['log_name']==channel)and e['severity_id']>=minimum and (source is None or e['metadata']['log_provider']==source)and (not needle or needle in json.dumps(e,ensure_ascii=False).casefold()))


def mirror_to_journal(row):
 """Explicit native journal tee; no subprocess or import-time host logging."""
 import ctypes,hashlib
 class IOVec(ctypes.Structure):_fields_=[('base',ctypes.c_void_p),('size',ctypes.c_size_t)]
 try:
  validate(row);meta=row['metadata'];priority={1:6,2:5,3:4,4:3,5:2,6:1}[row['severity_id']]
  identity=hashlib.sha256((meta['log_provider']+':'+meta['event_code']).encode()).hexdigest()[:32]
  fields=['MESSAGE='+row['message'],'SYSLOG_IDENTIFIER=win95lx','PRIORITY='+str(priority),'MESSAGE_ID='+identity,'WIN95LX_SOURCE='+meta['log_provider'],'WIN95LX_EVENT='+json.dumps(row,separators=(',',':'))]
  buffers=[ctypes.create_string_buffer(f.encode())for f in fields];vectors=(IOVec*len(buffers))(*(IOVec(ctypes.cast(b,ctypes.c_void_p),len(b.raw)-1)for b in buffers))
  library=ctypes.CDLL('libsystemd.so.0');library.sd_journal_sendv.argtypes=[ctypes.POINTER(IOVec),ctypes.c_int];library.sd_journal_sendv.restype=ctypes.c_int
  return library.sd_journal_sendv(vectors,len(vectors))>=0
 except (OSError,ValueError):return False

def emit_best_effort(row,path=DEFAULT_PATH,*,mirror_journal=False):
 """Trusted service producer. Logging failure never changes operation outcome."""
 success=True
 try:JsonlWriter(path).append(row)
 except (OSError,ValueError):success=False
 if mirror_journal:mirror_to_journal(row)
 return success
