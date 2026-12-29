"""Typed read-only active IPv4 state, separate from saved connection settings.

No secrets, mutation, default-route changes or GUI work occurs here. This is NM's
active device view; independent kernel/resolver receipts are a separate gate.
"""
from dataclasses import dataclass
from ipaddress import IPv4Address,IPv4Interface
import re
from uuid import UUID
from win95lx.control_panel.network_preferences import NetworkError,split_escaped,prefix_from_mask,domain

FIELDS=('GENERAL.DEVICE','GENERAL.TYPE','GENERAL.STATE','GENERAL.CON-UUID',
        'WIRED-PROPERTIES.CARRIER','IP4.ADDRESS','IP4.GATEWAY','IP4.DNS','IP4.DOMAIN')

class RuntimeMismatch(NetworkError):
    def __init__(self,message,*,pending=False):super().__init__(message);self.pending=pending

@dataclass(frozen=True)
class IPv4Runtime:
    device:str
    kind:str
    state:int
    profile_uuid:str
    carrier:object=None
    addresses:tuple=()
    gateway:str=''
    dns:tuple=()
    domains:tuple=()


def device_name(value):
    if not isinstance(value,str)or re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.:-]{0,63}',value)is None:
        raise ValueError('Select a valid network adapter.')
    return value


def parse_runtime(text,expected_device):
    device_name(expected_device)
    if not isinstance(text,str)or len(text)>65536:raise ValueError('Invalid active network response.')
    seen=set();values={};arrays={name:[]for name in('IP4.ADDRESS','IP4.DNS','IP4.DOMAIN')}
    for line in text.splitlines():
        if not line:continue
        parts=split_escaped(line)
        if len(parts)!=2:raise ValueError('Invalid active network field.')
        key,value=parts
        if key in seen:raise ValueError('Duplicate active network field.')
        seen.add(key);match=re.fullmatch(r'(IP4\.(?:ADDRESS|DNS|DOMAIN))\[([1-9][0-9]*)\]',key)
        if match:
            key=match[1]
            if len(arrays[key])>=64:raise ValueError('Too many active network values.')
            if value and value!='--':arrays[key].append(value)
            continue
        if key not in FIELDS or key in arrays or key in values:raise ValueError('Unexpected active network field.')
        values[key]=''if value=='--'else value
    if any(name not in values for name in FIELDS[:4]):raise ValueError('Incomplete active network identity.')
    if values['GENERAL.DEVICE']!=expected_device:raise ValueError('The active network adapter changed.')
    kind=values['GENERAL.TYPE']
    if not kind or len(kind)>64 or any(ord(c)<32 for c in kind):raise ValueError('Invalid active adapter type.')
    match=re.fullmatch(r'([0-9]{1,3})(?: \([^\n]*\))?',values['GENERAL.STATE'])
    if match is None or not 0<=int(match[1])<=120:raise ValueError('Invalid active network state.')
    identity=values['GENERAL.CON-UUID']
    if identity:identity=str(UUID(identity))
    carrier=values.get('WIRED-PROPERTIES.CARRIER','')
    if carrier not in('','on','off','yes','no'):raise ValueError('Invalid adapter link state.')
    carrier=None if not carrier else carrier in('on','yes')
    addresses=tuple(str(IPv4Interface(v))for v in arrays['IP4.ADDRESS'])
    gateway=str(IPv4Address(values['IP4.GATEWAY']))if values.get('IP4.GATEWAY')else''
    dns=tuple(str(IPv4Address(v))for v in arrays['IP4.DNS'])
    domains=tuple(arrays['IP4.DOMAIN'])
    for value in domains:
        if value!='~.':domain(value.removeprefix('~'))
    return IPv4Runtime(expected_device,kind,int(match[1]),identity,carrier,addresses,gateway,dns,domains)


def read_runtime(run,device):
    device_name(device)
    try:return parse_runtime(run('-t','--escape','yes','-f',','.join(FIELDS),'device','show',device),device)
    except (ValueError,TypeError,KeyError)as error:
        raise NetworkError('The active adapter settings could not be read. Reopen Network to try again.')from error


def verify_runtime(connection,status):
    """Raise on a saved-only success; never activate an inactive profile."""
    if not connection.active:return
    if status.device!=connection.device:raise RuntimeMismatch('The active network adapter changed.')
    expected_kind={'802-3-ethernet':'ethernet','802-11-wireless':'wifi','dummy':'dummy'}.get(connection.kind)
    if expected_kind and status.kind!=expected_kind:raise RuntimeMismatch('The active adapter type changed.')
    if status.profile_uuid and status.profile_uuid!=connection.uuid:raise RuntimeMismatch('A different connection is active on this adapter.')
    if status.carrier is False:raise RuntimeMismatch('The network cable is disconnected.')
    if status.state!=100:
        raise RuntimeMismatch('The connection is not yet active.',pending=40<=status.state<=90)
    if status.profile_uuid!=connection.uuid:raise RuntimeMismatch('No connection profile is active on this adapter.')
    cfg=connection.ipv4
    if cfg.method=='disabled':
        if status.addresses or status.gateway or status.dns:raise RuntimeMismatch('IPv4 is still active on this adapter.',pending=True)
        return
    if cfg.method=='link-local':
        if not any(IPv4Interface(v).ip.is_link_local for v in status.addresses):raise RuntimeMismatch('The previous local IPv4 configuration is not active.')
        return
    usable=[IPv4Interface(v).ip for v in status.addresses if not(IPv4Interface(v).ip.is_unspecified or IPv4Interface(v).ip.is_link_local or IPv4Interface(v).ip.is_loopback or IPv4Interface(v).ip.is_multicast or int(IPv4Interface(v).ip)==0xffffffff)]
    if not usable:raise RuntimeMismatch('The adapter has not received a usable IPv4 address.',pending=True)
    expected=tuple(([str(IPv4Interface(connection.ipv4.address+'/'+str(prefix_from_mask(cfg.netmask))))]if cfg.address else[])+list(cfg.extra_addresses))
    if not set(expected).issubset(status.addresses):raise RuntimeMismatch('The requested IP address or subnet mask is not active.',pending=True)
    if not cfg.never_default and (cfg.gateway or cfg.method=='manual'and not cfg.routes)and status.gateway!=cfg.gateway:
        raise RuntimeMismatch('The requested gateway is not active.',pending=True)
    if cfg.manual_dns:
        if status.dns!=cfg.dns:raise RuntimeMismatch('The requested DNS servers are not active.',pending=True)
    elif not set(cfg.dns).issubset(status.dns):raise RuntimeMismatch('A requested DNS server is not active.',pending=True)
    actual={v.casefold().rstrip('.')for v in status.domains}
    expected_search={v.casefold().rstrip('.')for v in cfg.search}
    active_search={v for v in actual if not v.startswith('~')}
    if not expected_search.issubset(actual)or cfg.manual_dns and active_search!=expected_search:raise RuntimeMismatch('The requested DNS search domains are not active.',pending=True)
