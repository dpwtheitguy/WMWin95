#!/usr/bin/env python3
"""Explicit KVM QA-only Wi-Fi radio/AP fixture. Never runs from an applet.

Keeps the existing uplink: AP is unmanaged and DHCP is bound only to its
simulated interface, advertising no router or DNS. Test radio/AP are simulated in mac80211_hwsim, not RF hardware.
"""
import argparse,json,os,subprocess,time
from pathlib import Path
BASE=Path('/run/win95lx-wifi-sim')
NS='w95wifiap'  # Reserved legacy fixture name; never a physical interface

def run(*args):return subprocess.check_output(args,text=True,stderr=subprocess.STDOUT).strip()
def baseline():
 return {'default4':run('ip','-j','route','show','default'),'default6':run('ip','-j','-6','route','show','default'),'resolver':Path('/etc/resolv.conf').read_text()}
def guard():
 assert os.geteuid()==0 and os.uname().nodename=='win95lx-clockqa'and run('systemd-detect-virt')=='kvm','Isolated QA VM only'
def prepare():
 guard();assert not BASE.exists()and not Path('/sys/module/mac80211_hwsim').exists();assert not Path('/var/run/netns/'+NS).exists()
 for tool in ('iw','hostapd','dnsmasq'):assert run('which',tool)
 before=baseline();BASE.mkdir(mode=0o700);(BASE/'baseline.json').write_text(json.dumps(before,indent=2)+'\n')
 (BASE/'fixture.json').write_text(json.dumps({'station':'w95sta0','namespace':None,'ssid':'Win95LX Test WiFi','network':'192.0.2.0/24','scope':'simulated radio/AP; no upstream forwarding'},indent=2)+'\n')
 run('modprobe','mac80211_hwsim','radios=2')
 for _ in range(40):
  radios=sorted(Path('/sys/class/ieee80211').glob('phy*'))
  if len(radios)==2:break
  time.sleep(.1)
 assert len(radios)==2
 # No existing simulated/physical Wi-Fi was present before module insertion.
 station=next((radios[0]/'device/net').glob('*')).name
 access=next((radios[1]/'device/net').glob('*')).name
 run('nmcli','device','set',access,'managed','no')
 run('nmcli','device','set',station,'managed','no')
 run('ip','link','set',station,'down');run('ip','link','set',station,'name','w95sta0')
 run('ip','link','set',access,'name','w95ap0');run('nmcli','device','set','w95ap0','managed','no')
 run('ip','addr','add','192.0.2.1/24','dev','w95ap0')
 (BASE/'hostapd.conf').write_text('interface=w95ap0\ndriver=nl80211\nssid=Win95LX Test WiFi\nhw_mode=g\nchannel=1\nwpa=2\nwpa_passphrase=win95lx-fixture-key\nwpa_key_mgmt=WPA-PSK\nrsn_pairwise=CCMP\nctrl_interface=/run/win95lx-wifi-sim/hostapd\n')
 (BASE/'dnsmasq.conf').write_text('interface=w95ap0\nbind-interfaces\nport=0\ndhcp-range=192.0.2.20,192.0.2.60,255.255.255.0,1h\ndhcp-option=3\ndhcp-option=6\ndhcp-leasefile=/run/win95lx-wifi-sim/leases\n')
 for unit,exe,config in [('win95lx-wifi-sim-ap','hostapd','hostapd.conf'),('win95lx-wifi-sim-dhcp','dnsmasq','dnsmasq.conf')]:
  argv=['systemd-run','--unit='+unit,'--property=KillMode=control-group','--',exe]
  argv+=['-d',str(BASE/config)]if exe=='hostapd'else['--keep-in-foreground','--conf-file='+str(BASE/config)]
  run(*argv)
 run('nmcli','device','set','w95sta0','managed','yes');run('ip','link','set','w95sta0','up')
 for _ in range(30):
  try:run('nmcli','device','wifi','rescan','ifname','w95sta0');break
  except subprocess.CalledProcessError:time.sleep(.5)
 else:raise RuntimeError('The simulated station did not become ready for scanning.')
 for _ in range(20):
  if 'Win95LX Test WiFi'in run('nmcli','-t','-f','SSID','device','wifi','list','ifname','w95sta0'):break
  time.sleep(.5)
 else:raise RuntimeError('The simulated access point did not become visible; preserve the fixture logs.')
 assert baseline()==before,'Existing uplink changed; retain evidence and stop'
 print(json.dumps({'status':'prepared','fixture':str(BASE/'fixture.json'),'uplink_unchanged':True}))
def status():
 guard();print((BASE/'fixture.json').read_text());print(run('nmcli','-t','-f','DEVICE,TYPE,STATE','device','status'));print(run('nmcli','-t','-f','SSID,SIGNAL,SECURITY','device','wifi','list','ifname','w95sta0'));print(json.dumps({'uplink_unchanged':baseline()==json.loads((BASE/'baseline.json').read_text())}))
def cleanup():
 guard();fixture=json.loads((BASE/'fixture.json').read_text());assert fixture['station']=='w95sta0'and fixture['ssid']=='Win95LX Test WiFi'
 expected=json.loads((BASE/'baseline.json').read_text())
 assert baseline()==expected,'Refuse cleanup after unrelated uplink changes'
 profile=BASE/'created-profile.json'
 if profile.exists():
  item=json.loads(profile.read_text());name=run('nmcli','-g','connection.id','connection','show','uuid',item['uuid'])
  assert name=='Win95LX Test WiFi';run('nmcli','connection','delete','uuid',item['uuid'])
 for unit in ('win95lx-wifi-sim-ap','win95lx-wifi-sim-dhcp','win95lx-wifi-sim-ap-v2','win95lx-wifi-sim-dhcp-v2'):
  command=run('systemctl','show',unit,'-p','ExecStart','--value')
  if command:
   assert str(BASE)in command,'Refuse stopping a foreign unit'
   run('systemctl','stop',unit)
 run('nmcli','device','set','w95sta0','managed','no')
 radios=list(Path('/sys/class/ieee80211').glob('phy*'));assert len(radios)==2
 run('modprobe','-r','mac80211_hwsim');assert baseline()==expected
 import shutil;shutil.rmtree(BASE)
 print(json.dumps({'status':'cleaned','uplink_unchanged':True}))

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('operation',choices=('prepare','status','cleanup'));a=p.parse_args();globals()[a.operation]()
if __name__=='__main__':main()
