"""Active-desktop, fixed-source, read-only system log service."""
from dataclasses import asdict
from pathlib import Path
import json,os,socket,socketserver,stat,signal
from win95lx.logging.events import ReadResult,validate
from win95lx.logging.sources import PlatformLogs
SOCKET=Path('/run/win95lx-log-reader/control.sock')
MAX=4*1024*1024

class LogReader:
 def __init__(self,backend=None):self.backend=backend or PlatformLogs()
 def operation(self,request):
  if not isinstance(request,dict):raise ValueError('Invalid log request.')
  if request=={'op':'catalogue'}:return {'sources':self.backend.catalogue()}
  if set(request)=={'op','source','limit'}and request['op']=='read':
   result=self.backend.read(request['source'],request['limit']);data=asdict(result)
   kept=[];remaining=MAX-2048
   for row in data['events']:
    size=len(json.dumps(row).encode())+2
    if size>remaining:data['truncated']=True;break
    kept.append(row);remaining-=size
   data['events']=kept
   return data
  raise ValueError('Unsupported log request.')

class LogClient:
 def request(self,request):
  try:
   with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)as sock:
    sock.settimeout(8);sock.connect(str(SOCKET));sock.sendall(json.dumps(request).encode()+b'\n');data=b''
    while not data.endswith(b'\n'):
     chunk=sock.recv(65536)
     if not chunk or len(data)+len(chunk)>MAX:raise OSError('Incomplete response.')
     data+=chunk
   reply=json.loads(data)
   if not reply.get('ok'):raise OSError('Log reader unavailable.')
   return reply['result']
  except(OSError,ValueError)as error:raise OSError('The system log reader is unavailable. Check diagnostic service setup.')from error
 def catalogue(self):return self.request({'op':'catalogue'})['sources']
 def read(self,source,limit=500):
  try:
   value=self.request({'op':'read','source':source,'limit':limit});rows=tuple(validate(e)for e in value['events']);return ReadResult(rows,value['malformed'],value['truncated'],value['error'])
  except(OSError,ValueError,TypeError,KeyError):return ReadResult((),error='This log source could not be read.')

def main():
 from win95lx.guest_identity import is_development_guest
 from win95lx.control_panel.network_service import active_local_peer
 if os.geteuid()!=0 or not is_development_guest():raise SystemExit('Installed guest only.')
 policy=Path('/etc/win95lx/log-reader.json');info=policy.lstat()
 if not stat.S_ISREG(info.st_mode)or info.st_uid!=0 or info.st_mode&0o022:raise SystemExit('Unprotected reader policy.')
 data=json.loads(policy.read_text());uid=data['peer_uid']
 if type(uid)is not int or uid<1000 or set(data)!={'peer_uid'}:raise SystemExit('Invalid reader policy.')
 reader=LogReader()
 class Handler(socketserver.StreamRequestHandler):
  def handle(self):
   self.request.settimeout(8)
   try:
    if not active_local_peer(self.request,uid):return
    line=self.rfile.readline(4097)
    if len(line)>4096 or not line.endswith(b'\n'):return
    try:reply={'ok':True,'result':reader.operation(json.loads(line))}
    except (ValueError,TypeError,KeyError):reply={'ok':False,'error':'Invalid log request.'}
    self.wfile.write(json.dumps(reply).encode()+b'\n')
   except(OSError,ValueError):return
 SOCKET.parent.mkdir(mode=0o755,parents=True,exist_ok=True);info=SOCKET.parent.lstat()
 if not stat.S_ISDIR(info.st_mode)or info.st_uid!=0 or info.st_mode&0o022 or SOCKET.exists()or SOCKET.is_symlink():raise SystemExit('Unprotected reader socket.')
 class Server(socketserver.ThreadingUnixStreamServer):daemon_threads=True
 server=Server(str(SOCKET),Handler);os.chmod(SOCKET,0o666)
 signal.signal(signal.SIGTERM,lambda *_:(_ for _ in ()).throw(SystemExit(0)))
 try:server.serve_forever()
 finally:server.server_close();SOCKET.unlink(missing_ok=True)
if __name__=='__main__':main()
