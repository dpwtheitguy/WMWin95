"""On-demand NetworkManager Wi-Fi operations; no shell, secret argv or idle scan.

Mutations require already-granted NM permissions. Secrets travel only in typed
D-Bus messages and are never included in errors, reprs, receipts or preferences.
"""
from dataclasses import dataclass, field
import getpass
import re
import uuid
import time
from threading import Event
from win95lx.control_panel.network_preferences import NetworkError

NM='org.freedesktop.NetworkManager'
ROOT='/org/freedesktop/NetworkManager'
MODIFY_OWN=NM+'.settings.modify.own'
MODIFY_SYSTEM=NM+'.settings.modify.system'
CONTROL=NM+'.network-control'
RADIO=NM+'.enable-disable-wifi'

@dataclass(frozen=True)
class AccessPoint:
    path:str
    device:str
    ssid:bytes
    strength:int
    security:str
    active:bool=False
    @property
    def name(self):return self.ssid.decode('utf-8','replace') or '(Hidden network)'

@dataclass(frozen=True)
class SavedWireless:
    path:str
    uuid:str
    name:str
    ssid:bytes
    security:str
    autoconnect:bool
    permissions:tuple=()

@dataclass(frozen=True)
class WirelessState:
    devices:tuple=()
    points:tuple=()
    saved:tuple=()
    enabled:bool=False
    hardware_enabled:bool=False
    permissions:dict=field(default_factory=dict)
    device_names:dict=field(default_factory=dict)

@dataclass(frozen=True)
class ConnectRequest:
    device:str
    ssid:bytes
    security:str='wpa-psk'
    password:str=field(default='',repr=False,compare=False)
    hidden:bool=False
    autoconnect:bool=True
    remember:bool=True
    access_point:str='/'
    def validate(self):
        if not re.fullmatch(ROOT+r'/Devices/[0-9]+',self.device):raise ValueError('Select a wireless adapter.')
        if not isinstance(self.ssid,bytes) or not 1<=len(self.ssid)<=32:raise ValueError('The network name must contain1–32 bytes.')
        if self.security not in ('open','wpa-psk','sae'):raise ValueError('This network requires an enterprise or legacy security setup that is not implemented yet.')
        if type(self.password)is not str or '\0'in self.password:raise ValueError('Enter a valid network key.')
        if self.security!='open':
            raw=self.password.encode('utf-8')
            hexadecimal=self.security=='wpa-psk'and len(self.password)==64 and re.fullmatch('[0-9a-fA-F]{64}',self.password)
            minimum=1 if self.security=='sae'else 8
            if not hexadecimal and not minimum<=len(raw)<=63:raise ValueError('Enter a valid network key (8–63 bytes for WPA/WPA2,1–63 for WPA3, or64 hexadecimal digits for WPA/WPA2).')
        if self.access_point!='/'and not re.fullmatch(ROOT+r'/AccessPoint/[0-9]+',self.access_point):raise ValueError('The wireless network is no longer available.')
        if any(type(v)is not bool for v in (self.hidden,self.autoconnect,self.remember)):raise ValueError('Invalid wireless option.')
        return self


def security(flags,wpa,rsn):
    if (wpa|rsn)&0x200:return 'enterprise'
    if rsn&0x400:return 'sae'
    if (wpa|rsn)&0x100:return 'wpa-psk'
    if flags&1:return 'legacy'
    return 'open'


def visible_points(points):
    """Keep radio/security identity; duplicate SSIDs on different radios remain."""
    best={}
    for point in points:
        key=(point.device,point.ssid,point.security)
        if key not in best or (point.active,point.strength)>(best[key].active,best[key].strength):best[key]=point
    return tuple(sorted(best.values(),key=lambda p:(not p.active,-p.strength,p.name.casefold(),p.device)))


def row_identity(row):
    return ('saved',row.uuid)if isinstance(row,SavedWireless)else('available',row.device,row.ssid,row.security)


def retain_selection(rows,previous):
    return next((index for index,row in enumerate(rows)if row_identity(row)==previous),0)


class DBusWireless:
    def __init__(self,bus=None):
        import dbus
        self.dbus=dbus;self.bus=bus or dbus.SystemBus(private=True);self.deadline=time.monotonic()+45;self.cancel_event=Event()
    def close(self):self.bus.close()
    def interface(self,path,interface):return self.dbus.Interface(self.bus.get_object(NM,path),interface)
    def call(self,path,interface,method,*args):
        remaining=getattr(self,'deadline',time.monotonic()+15)-time.monotonic()
        if remaining<=0:raise NetworkError('The wireless operation timed out. Refresh to check current status.')
        try:return getattr(self.interface(path,interface),method)(*args,timeout=min(15,remaining))
        except self.dbus.DBusException:raise NetworkError('The wireless service could not complete the operation. Refresh to check the connection. No network key was logged.')from None
    def properties(self,path,interface):return dict(self.call(path,'org.freedesktop.DBus.Properties','GetAll',interface))
    def permissions(self):return dict(self.call(ROOT,NM,'GetPermissions'))
    def require(self,*permissions):
        values=self.permissions()
        if any(values.get(p)!='yes'for p in permissions):raise NetworkError('This wireless operation is not enabled by the installed session policy. No password or elevation prompt is used.')
    def devices(self):
        result=[]
        for path in tuple(self.call(ROOT,NM,'GetDevices'))[:32]:
            props=self.properties(path,NM+'.Device')
            if int(props.get('DeviceType',0))==2 and bool(props.get('Managed',True)):result.append(str(path))
        return tuple(result)
    def snapshot(self,scan=False):
        cancel=getattr(self,'cancel_event',None)
        if scan and cancel is not None and cancel.is_set():raise NetworkError('The wireless search was cancelled.')
        manager=self.properties(ROOT,NM);devices=self.devices();points=[]
        if scan and devices and manager.get('WirelessEnabled')and manager.get('WirelessHardwareEnabled'):
            self.require(NM+'.wifi.scan')
            previous={device:int(self.properties(device,NM+'.Device.Wireless').get('LastScan',-1))for device in devices}
            for device in devices:
                self.call(device,NM+'.Device.Wireless','RequestScan',self.dbus.Dictionary({},signature='sv'))
            self.wait_for_scans(previous)
            manager=self.properties(ROOT,NM);devices=self.devices()
        for device in devices:
            wireless=self.properties(device,NM+'.Device.Wireless')
            for path in tuple(self.call(device,NM+'.Device.Wireless','GetAllAccessPoints'))[:256]:
                p=self.properties(path,NM+'.AccessPoint')
                points.append(AccessPoint(str(path),device,bytes(p['Ssid']),int(p['Strength']),security(int(p['Flags']),int(p['WpaFlags']),int(p['RsnFlags'])),str(path)==str(wireless.get('ActiveAccessPoint'))))
        saved=[]
        for path in tuple(self.call(ROOT+'/Settings',NM+'.Settings','ListConnections'))[:512]:
            settings=self.call(path,NM+'.Settings.Connection','GetSettings');c=settings.get('connection',{})
            if c.get('type')!='802-11-wireless':continue
            w=settings.get('802-11-wireless',{});s=settings.get('802-11-wireless-security',{})
            key=str(s.get('key-mgmt',''));mode={'':'open','wpa-psk':'wpa-psk','sae':'sae'}.get(key,'enterprise'if key in ('wpa-eap','ieee8021x')else'legacy')
            saved.append(SavedWireless(str(path),str(c['uuid']),str(c['id']),bytes(w.get('ssid',b'')),mode,bool(c.get('autoconnect',True)),tuple(map(str,c.get('permissions',())))))
        names={device:str(self.properties(device,NM+'.Device').get('Interface',device))for device in devices}
        return WirelessState(devices,visible_points(points),tuple(sorted(saved,key=lambda s:s.name.casefold())),bool(manager.get('WirelessEnabled')),bool(manager.get('WirelessHardwareEnabled')),self.permissions(),names)
    def wait_for_scans(self,previous):
        """Bounded worker-only wait for each requested radio's LastScan advance.

        No persistent polling, GTK timer or extra scan request is installed.
        LastScan is a boot-clock timestamp; compare values, not wall-clock time.
        """
        deadline=getattr(self,'deadline',time.monotonic()+45)
        self.deadline=min(deadline,time.monotonic()+15)
        pending=set(previous)
        try:
            while pending:
                cancel=getattr(self,'cancel_event',None)
                if cancel is not None and cancel.is_set():raise NetworkError('The wireless search was cancelled.')
                if time.monotonic()>=self.deadline:raise NetworkError('The wireless search timed out. Choose Refresh to try again.')
                manager=self.properties(ROOT,NM)
                if not manager.get('WirelessEnabled')or not manager.get('WirelessHardwareEnabled'):return
                if not pending.issubset(self.devices()):raise NetworkError('The wireless adapter was removed. Choose Refresh to try again.')
                for device in tuple(pending):
                    value=int(self.properties(device,NM+'.Device.Wireless').get('LastScan',-1))
                    if value>previous[device]:pending.remove(device)
                if pending:
                    if cancel is not None:cancel.wait(.2)
                    else:time.sleep(.2)
        finally:self.deadline=deadline

    def set_radio(self,enabled):
        if type(enabled)is not bool:raise ValueError('Invalid wireless radio setting.')
        self.require(RADIO)
        self.call(ROOT,'org.freedesktop.DBus.Properties','Set',NM,'WirelessEnabled',self.dbus.Boolean(enabled))
    def _device(self,device):
        if device not in self.devices():raise NetworkError('The wireless adapter is no longer available.')
    def connect(self,request):
        request.validate();self.require(CONTROL,MODIFY_OWN);self._device(request.device)
        d=self.dbus
        # Never overwrite an existing profile to connect a newly entered key.
        settings={'connection':{'id':request.ssid.decode('utf-8','replace'),'uuid':str(uuid.uuid4()),'type':'802-11-wireless','permissions':d.Array(['user:'+getpass.getuser()+':'],signature='s'),'autoconnect':d.Boolean(request.autoconnect)},'802-11-wireless':{'ssid':d.ByteArray(request.ssid),'hidden':d.Boolean(request.hidden)},'ipv4':{'method':'auto'},'ipv6':{'method':'auto'}}
        if request.security!='open':settings['802-11-wireless-security']={'key-mgmt':request.security,'psk':request.password}
        if request.security=='sae':settings['802-11-wireless-security']['pmf']=d.UInt32(3)
        typed=d.Dictionary({key:d.Dictionary(value,signature='sv')for key,value in settings.items()},signature='sa{sv}')
        options=d.Dictionary({'persist':'disk'if request.remember else'volatile'},signature='sv')
        result=self.call(ROOT,NM,'AddAndActivateConnection2',typed,d.ObjectPath(request.device),d.ObjectPath(request.access_point),options)
        return str(result[1])  # Activation requested, not yet a connected-state claim.
    def _saved(self,path):
        state=self.snapshot();item=next((s for s in state.saved if s.path==path),None)
        if item is None:raise NetworkError('The saved wireless connection is no longer available.')
        return item
    def activate_saved(self,path,device):
        self.require(CONTROL);self._saved(path);self._device(device)
        return str(self.call(ROOT,NM,'ActivateConnection',self.dbus.ObjectPath(path),self.dbus.ObjectPath(device),self.dbus.ObjectPath('/')))
    def disconnect(self,device):
        self.require(CONTROL);self._device(device);self.call(device,NM+'.Device','Disconnect')
    def forget(self,path):
        item=self._saved(path);owned='user:'+getpass.getuser()+':'in item.permissions
        self.require(MODIFY_OWN if owned else MODIFY_SYSTEM)
        # Read settings anew; no unrelated credentials/settings are copied out.
        self.call(item.path,NM+'.Settings.Connection','Delete')
    def autoconnect(self,path,enabled):
        if type(enabled)is not bool:raise ValueError('Invalid automatic connection option.')
        item=self._saved(path);owned='user:'+getpass.getuser()+':'in item.permissions
        self.require(MODIFY_OWN if owned else MODIFY_SYSTEM)
        # nmcli changes just this property and retains secret-agent/NM ownership.
        # No secret is placed in argv or returned to the caller.
        import subprocess
        try:
            subprocess.run(['nmcli','--wait','12','connection','modify','uuid',item.uuid,'connection.autoconnect','yes'if enabled else'no'],check=True,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=17)
        except (OSError,subprocess.SubprocessError):raise NetworkError('The automatic connection preference could not be saved. Refresh to check it.')from None
