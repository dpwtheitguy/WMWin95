#!/usr/bin/env python3
"""Privileged QA backend Wi-Fi roundtrip; not active-desktop authorization proof."""
import argparse,json,sys,time,subprocess
from pathlib import Path
from unittest.mock import patch

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);a=p.parse_args()
 import guest_wifi_simulation as fixture
 fixture.guard();assert a.source.resolve().is_relative_to(Path('/opt/win95lx/qa'))
 assert fixture.baseline()==json.loads((fixture.BASE/'baseline.json').read_text())
 sys.path.insert(0,str(a.source))
 from win95lx.control_panel.wireless import DBusWireless,ConnectRequest,NM
 b=DBusWireless();checks=[]
 def check(name,ok):checks.append({'name':name,'passed':bool(ok)});assert ok,name
 def activated(path):
  for _ in range(150):
   if int(b.properties(path,NM+'.Connection.Active')['State'])==2:return True
   time.sleep(.2)
  return False
 try:
  state=b.snapshot();point=next(p for p in state.points if p.ssid==b'Win95LX Test WiFi'and state.device_names[p.device]=='w95sta0')
  check('real-scan',point.security=='wpa-psk')
  check('no-foreign-existing-fixture-profile',not any(r.ssid==point.ssid for r in state.saved))
  key=next(line.split('=',1)[1]for line in(fixture.BASE/'hostapd.conf').read_text().splitlines()if line.startswith('wpa_passphrase='))
  with patch('getpass.getuser',return_value='win95'):active=b.connect(ConnectRequest(point.device,point.ssid,point.security,key,autoconnect=False,access_point=point.path))
  saved=next(s for s in b.snapshot().saved if s.ssid==point.ssid)
  (fixture.BASE/'created-profile.json').write_text(json.dumps({'path':saved.path,'uuid':saved.uuid,'ssid':saved.name})+'\n')
  check('wpa2-activated',activated(active))
  address=subprocess.check_output(['nmcli','-g','IP4.ADDRESS','device','show','w95sta0'],text=True).strip();check('dhcp-address',address.startswith('192.0.2.'))
  check('user-restricted-saved-profile','user:win95:'in saved.permissions)
  b.disconnect(point.device)
  for _ in range(50):
   disconnected=not any(p.active for p in b.snapshot().points if p.ssid==point.ssid)
   if disconnected:break
   time.sleep(.2)
  check('disconnect-readback',disconnected)
  active=b.activate_saved(saved.path,point.device);check('saved-profile-reconnect',activated(active))
  check('uplink-unchanged',fixture.baseline()==json.loads((fixture.BASE/'baseline.json').read_text()))
  print(json.dumps({'passed':True,'checks':checks,'scope':__doc__,'address':address}))
 finally:b.close()
if __name__=='__main__':main()
