"""QA-only private audio graph: no hardware modules or default route changes."""
from pathlib import Path
import os,time,subprocess,json,signal,ctypes,math,wave,struct,shutil
def compare_capture(path,recorded,stop_after=None):
 from win95lx.control_panel.sound_preferences import wave_details
 details=wave_details(path);rate=details['sample_rate']
 with wave.open(str(recorded),'rb')as w:
  info=[w.getnchannels(),w.getframerate(),w.getnframes()];data=w.readframes(w.getnframes());values=struct.unpack('<'+'h'*(len(data)//2),data)
 # Independent file decode and sample alignment verify transported identity,
 # rather than accepting any nonzero recording as this selected sound.
 class Info(ctypes.Structure):_fields_=[('frames',ctypes.c_longlong),('samplerate',ctypes.c_int),('channels',ctypes.c_int),('format',ctypes.c_int),('sections',ctypes.c_int),('seekable',ctypes.c_int)]
 lib=ctypes.CDLL('libsndfile.so.1');lib.sf_open.argtypes=[ctypes.c_char_p,ctypes.c_int,ctypes.POINTER(Info)];lib.sf_open.restype=ctypes.c_void_p;lib.sf_readf_short.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_short),ctypes.c_longlong];lib.sf_readf_short.restype=ctypes.c_longlong;lib.sf_close.argtypes=[ctypes.c_void_p]
 meta=Info();handle=lib.sf_open(os.fsencode(path),0x10,ctypes.byref(meta));assert handle and 0<meta.frames<rate*15
 try:
  samples=(ctypes.c_short*(meta.frames*meta.channels))();frames=lib.sf_readf_short(handle,samples,meta.frames);assert frames==meta.frames
 finally:lib.sf_close(handle)
 expected=list(samples)[::meta.channels];actual=list(values)[::2]
 if stop_after is not None:expected=expected[:int(rate*min(.12,stop_after/2))]
 stride=max(1,rate//1000);reference=expected[::stride];energy=sum(v*v for v in reference);assert energy>0
 def score(lag):
  observed=actual[lag:lag+len(expected):stride]
  if len(observed)!=len(reference):return -1
  denominator=math.sqrt(energy*sum(v*v for v in observed))
  return sum(a*b for a,b in zip(reference,observed))/denominator if denominator else 0
 maximum=len(actual)-len(expected)
 coarse=sorted({*range(0,max(1,maximum+1),stride),max(0,maximum)})
 candidates=sorted(((score(lag),lag)for lag in coarse),reverse=True)
 best=candidates[0]
 # Refining one coarse peak can lock onto a neighboring periodic cycle.
 # Include the terminal window and refine several competing peaks.
 visited=set()
 for _,center in candidates[:8]:
  for lag in range(max(0,center-stride),min(maximum,center+stride)+1):
   if lag in visited:continue
   visited.add(lag);value=score(lag)
   if value>best[0]:best=(value,lag)
 return {'capture':info,'peak':max(map(abs,values)),'nonzero':sum(v!=0 for v in values),'sample_correlation':best[0],'alignment_frames':best[1]}

def ordered_audio_links(outputs,inputs):
 def port(items,prefix,ch):
  matches=[p.strip()for p in items if p.strip().startswith(prefix+':')and p.endswith('_'+ch)]
  if len(matches)!=1:raise ValueError('Expected one owned audio port per channel.')
  return matches[0]
 monitors=[(port(outputs,'win95lx_qa_sink',ch),port(inputs,'win95lx_qa_capture',ch))for ch in ('FL','FR')]
 playback=[(port(outputs,'win95lx_qa_play',ch),port(inputs,'win95lx_qa_sink',ch))for ch in ('FL','FR')]
 return monitors,playback

def require_primary_player():
 path=shutil.which('pw-play')
 if path is None or Path(path).resolve()!=Path('/usr/bin/pw-play').resolve():
  raise RuntimeError('Audio QA requires /usr/bin/pw-play; fallback players must not run in this private-graph fixture.')
 return Path(path)

class AudioGraph:
 def __init__(self,root):self.root=Path(root);self.server=self.recorder=None;self.logs=[];self.serial=0
 def __enter__(self):
  require_primary_player()
  self.root.mkdir();run=self.root/'runtime';run.mkdir(mode=0o700)
  self.env={**os.environ,'XDG_RUNTIME_DIR':str(run),'PIPEWIRE_RUNTIME_DIR':str(run),'PIPEWIRE_REMOTE':'win95lx-qa','PIPEWIRE_PROPS':'{ node.name = win95lx_qa_play }','PULSE_SERVER':'unix:'+str(run/'no-pulse')}
  os.environ.update(self.env)
  log=(self.root/'server.log').open('w');self.logs.append(log)
  self.server=subprocess.Popen(['/usr/bin/pipewire','-c',str(Path(__file__).with_name('theme_audio_qa.conf'))],env=self.env,stdout=log,stderr=subprocess.STDOUT)
  for _ in range(100):
   if(run/'win95lx-qa').exists():return self
   assert self.server.poll()is None;time.sleep(.03)
  raise RuntimeError('Owned audio server did not become ready')
 def record(self,rate):
  assert self.recorder is None;self.serial+=1;self.folder=self.root/str(self.serial);self.folder.mkdir();self.file=self.folder/'recorded.wav'
  self.recorder=subprocess.Popen(['/usr/bin/pw-record','--target','0','--rate',str(rate),'--channels','2','--format','s16',str(self.file)],env={**self.env,'PIPEWIRE_PROPS':'{ node.name = win95lx_qa_capture }'},stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 def link(self,process):
  for _ in range(100):
   raw=subprocess.check_output(['/usr/bin/pw-dump'],env=self.env);(self.folder/'graph.json.raw').write_bytes(raw);graph=json.loads(raw.decode('utf-8','surrogateescape'))
   nodes={n.get('info',{}).get('props',{}).get('node.name'):n['id']for n in graph if n.get('type','').endswith('Node')}
   if {'win95lx_qa_capture','win95lx_qa_play'}<=set(nodes):break
   assert process.poll()is None;time.sleep(.025)
  else:raise RuntimeError(nodes)
  identities=[]
  for name,pid in [('win95lx_qa_play',process.pid),('win95lx_qa_capture',self.recorder.pid)]:
   node=next(n for n in graph if n['id']==nodes[name]);client=next(n for n in graph if n['id']==node['info']['props']['client.id']);props=client['info']['props']
   assert props['pipewire.sec.uid']==os.getuid() and props['pipewire.sec.pid']==pid
   identities.append({'node':nodes[name],'pid':pid,'uid':props['pipewire.sec.uid'],'name':name})
  (self.folder/'client-identities.json').write_text(json.dumps(identities,indent=2))
  config=[]
  for name,direction in [('win95lx_qa_capture','Input'),('win95lx_qa_play','Output')]:
   value='{ direction = '+direction+' mode = dsp format = { mediaType = audio mediaSubtype = raw format = F32P rate = 48000 channels = 2 position = [ FL FR ] } }'
   command=['/usr/bin/pw-cli','set-param',str(nodes[name]),'PortConfig',value];r=subprocess.run(command,env=self.env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);config.append({'command':command,'returncode':r.returncode,'output':r.stdout.decode()});assert r.returncode==0
  (self.folder/'port-configurations.json').write_text(json.dumps(config,indent=2))
  for _ in range(100):
   outputs=subprocess.check_output(['/usr/bin/pw-link','-o'],env=self.env,text=True).splitlines();inputs=subprocess.check_output(['/usr/bin/pw-link','-i'],env=self.env,text=True).splitlines()
   if sum('win95lx_qa_play:'in p for p in outputs)==2 and sum('win95lx_qa_capture:'in p for p in inputs)==2:break
   time.sleep(.025)
  else:raise RuntimeError((outputs,inputs))
  links=[];monitors,playback=ordered_audio_links(outputs,inputs)
  for a,b in monitors:
   subprocess.run(['/usr/bin/pw-link',a,b],env=self.env,check=True);links.append([a,b])
  for _ in range(100):
   raw=subprocess.check_output(['/usr/bin/pw-dump'],env=self.env);g=json.loads(raw.decode('utf-8','surrogateescape'))
   recorder=next(n for n in g if n['id']==nodes['win95lx_qa_capture'])
   if recorder['info']['state']=='running':break
   time.sleep(.02)
  else:raise RuntimeError('Recorder did not run before playback links')
  (self.folder/'recorder-ready.json.raw').write_bytes(raw);time.sleep(.04)
  for a,b in playback:
   subprocess.run(['/usr/bin/pw-link',a,b],env=self.env,check=True);links.append([a,b])
  (self.folder/'links.json').write_text(json.dumps(links,indent=2))
 def finish(self,path,stop_after=None):
  time.sleep(.12);self.recorder.send_signal(signal.SIGINT);stdout,stderr=self.recorder.communicate(timeout=5);code=self.recorder.returncode;self.recorder=None
  (self.folder/'capture-stderr.log').write_bytes(stderr);(self.folder/'capture-stdout.log').write_bytes(stdout)
  result=compare_capture(path,self.file,stop_after);result.update(capture_exit=code,capture_interrupted_by_SIGINT=True);(self.folder/'analysis.json').write_text(json.dumps(result,indent=2))
  assert result['peak']>100 and result['nonzero']>1000 and result['sample_correlation']>.85,result
  return result
 def __exit__(self,*exc):
  if self.recorder is not None and self.recorder.poll()is None:self.recorder.terminate();self.recorder.wait(timeout=5)
  if self.server is not None and self.server.poll()is None:self.server.terminate();self.server.wait(timeout=5)
  for log in self.logs:log.close()
