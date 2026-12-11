"""Read-only, bounded adapters for a fixed inventory of operating-system logs."""
from dataclasses import dataclass,asdict
from datetime import datetime
from pathlib import Path
import hashlib,json,os,stat,subprocess,uuid
from win95lx.logging.events import event,ReadResult,validate

@dataclass(frozen=True)
class LogSource:
 id:str
 label:str
 path:str=''
 kind:str='text'
 channel:str='System'

SOURCES=(LogSource('journal','System Journal',kind='journal'),LogSource('syslog','System Messages','/var/log/syslog'),LogSource('messages','System Messages (alternate)','/var/log/messages'),LogSource('auth','Authentication','/var/log/auth.log',channel='Security'),LogSource('secure','Authentication (alternate)','/var/log/secure',channel='Security'),LogSource('kernel','Kernel','/var/log/kern.log'),LogSource('audit','Audit','/var/log/audit/audit.log',channel='Security'),LogSource('dpkg','Package Activity','/var/log/dpkg.log'),LogSource('apt','Software Installation','/var/log/apt/history.log'))
BY_ID={s.id:s for s in SOURCES}

def normalize(message,source,*,time_ms=0,priority=6,identity='',raw=''):
 severity=5 if priority<=2 else 4 if priority==3 else 3 if priority==4 else 1
 row=event(message[:1536]or '(empty event)',source=source[:128]or 'System',channel='System',severity=severity,code='0')
 row['time']=time_ms;row['metadata']['logged_time']=__import__('time').time_ns()//1000000
 if identity:row['metadata']['uid']=str(uuid.uuid5(uuid.NAMESPACE_URL,identity))
 if raw:row['raw_data']=raw[:512]
 if len(message)>1536 or len(raw)>512:row['unmapped']={'win95lx':{'source_truncated':True}}
 return row

class PlatformLogs:
 def __init__(self,root=Path('/'),run=None):self.root=Path(root);self.run=run or subprocess.run
 def path(self,source):return self.root/source.path.lstrip('/')
 def catalogue(self):
  result=[]
  for s in SOURCES:
   available=(self.root/'usr/bin/journalctl').is_file()if s.kind=='journal'else self.path(s).is_file()
   reason=''if available else 'This log source is not present or its logging service is not configured.'
   result.append({'id':s.id,'label':s.label,'available':available,'reason':reason,'channel':s.channel})
  return result
 def read(self,ident,limit=500):
  if ident not in BY_ID or type(limit)is not int or not 1<=limit<=500:raise ValueError('Invalid log source or limit.')
  s=BY_ID[ident]
  try:
   if s.kind=='journal':return self.journal(limit)
   records=[];bad=0;truncated=False
   # Source daemons own their retention. Never rotate/clear these foreign files.
   for suffix in ('.1',''):
    p=self.path(s).with_name(self.path(s).name+suffix)
    try:fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    except FileNotFoundError:continue
    with os.fdopen(fd,'rb')as stream:
     info=os.fstat(stream.fileno())
     if not stat.S_ISREG(info.st_mode):raise ValueError('Invalid source file.')
     start=max(0,info.st_size-2*1024*1024);stream.seek(start)
     if start:stream.readline(8193);truncated=True
     consumed=0
     while stream.tell()<info.st_size and consumed<=2*1024*1024:
      offset=stream.tell();line=stream.readline(min(8193,info.st_size-offset));consumed+=len(line)
      if not line:break
      if len(line)>8192:
       bad+=1
       while line and not line.endswith(b'\n')and stream.tell()<info.st_size:line=stream.readline(min(8193,info.st_size-stream.tell()));consumed+=len(line)
       continue
      if not line.endswith(b'\n'):bad+=1;continue
      text=line.decode('utf-8','replace').rstrip();stamp=0
      try:
       first=text.split(' ',1)[0];date=datetime.fromisoformat(first.replace('Z','+00:00'))
       if date.tzinfo:stamp=int(date.timestamp()*1000)
      except(ValueError,OverflowError):pass
      row=normalize(text,s.label,time_ms=stamp,identity=f'file:{info.st_dev}:{info.st_ino}:{offset}:'+hashlib.sha256(line).hexdigest(),raw=text);row['metadata']['log_name']=s.channel;records.append(row)
      if len(records)>limit:records.pop(0);truncated=True
   if not records and not self.path(s).exists():return ReadResult((),error='This log source is not configured.')
   return ReadResult(tuple(reversed(records)),bad,truncated or any(r.get('unmapped')for r in records))
  except(OSError,ValueError,subprocess.SubprocessError):return ReadResult((),error='This log source could not be read. Check its logging service and permissions.')
 def journal(self,limit):
  # Field selection bounds individual journal output; no shell or user query.
  result=self.run(['/usr/bin/journalctl','--no-pager','--quiet','--output=json','--output-fields=__REALTIME_TIMESTAMP,__CURSOR,PRIORITY,SYSLOG_IDENTIFIER,_SYSTEMD_UNIT,MESSAGE,MESSAGE_ID,_UID,WIN95LX_EVENT','--lines='+str(limit)],capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=5,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
  if result.returncode:return ReadResult((),error='The system journal could not be read.')
  rows=[];bad=0
  if len(result.stdout.encode())>8*1024*1024:return ReadResult((),truncated=True,error='The journal response exceeded the read limit.')
  for line in result.stdout.splitlines():
   try:
    item=json.loads(line)
    if item.get('_UID')=='0'and isinstance(item.get('WIN95LX_EVENT'),str):
     try:rows.append(validate(json.loads(item['WIN95LX_EVENT'])));continue
     except (ValueError,TypeError,KeyError):pass
    message=item.get('MESSAGE','')
    if not isinstance(message,str):message='(binary event data)'
    stamp=int(item['__REALTIME_TIMESTAMP'])//1000;priority=int(item.get('PRIORITY',6))
    row=normalize(message,str(item.get('SYSLOG_IDENTIFIER')or item.get('_SYSTEMD_UNIT')or 'System Journal'),time_ms=stamp,priority=priority,identity='journal:'+item.get('__CURSOR',str(stamp)),raw=line)
    row['metadata']['event_code']=str(item.get('MESSAGE_ID','0'))[:128];rows.append(row)
   except(ValueError,TypeError,KeyError,OverflowError):bad+=1
  return ReadResult(tuple(reversed(rows)),bad,len(rows)>=limit or any(r.get('unmapped')for r in rows))
