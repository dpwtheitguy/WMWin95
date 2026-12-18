"""Read actual guest system/device facts without modifying hardware."""
from dataclasses import dataclass
from pathlib import Path
import os,platform,shutil

@dataclass(frozen=True)
class Device:
    name:str
    category:str
    path:str
    driver:str=''
    status:str='Working'

def read_text(path,default=''):
    try:return path.read_text().strip()
    except (OSError,UnicodeError):return default

def memory_info(proc=Path('/proc')):
    result={}
    for line in read_text(proc/'meminfo').splitlines():
        key,_,value=line.partition(':')
        try:result[key]=int(value.strip().split()[0])*1024
        except (ValueError,IndexError):pass
    return result

def cpu_name(proc=Path('/proc')):
    for line in read_text(proc/'cpuinfo').splitlines():
        key,_,value=line.partition(':')
        if key.strip() in ('model name','Hardware'):return value.strip()
    return platform.machine()

def inventory(sys=Path('/sys')):
    devices=[]
    categories={1:'Disk drives',2:'Network adapters',3:'Display adapters',4:'Multimedia',6:'System devices',7:'Ports',12:'USB controllers'}
    root=sys/'bus/pci/devices'
    for path in sorted(root.glob('*')):
        class_id=read_text(path/'class','0')
        try:kind=int(class_id,16)>>16
        except ValueError:kind=0
        vendor=read_text(path/'vendor');identifier=read_text(path/'device')
        driver=path/'driver'
        name=(driver.resolve().name if driver.is_symlink() else 'PCI device')+' ['+path.name+']'
        devices.append(Device(name,categories.get(kind,'Other devices'),str(path),driver.resolve().name if driver.is_symlink() else '',
                              'Working' if driver.is_symlink() else 'No driver bound'))
    for category,folder in (('Disk drives','block'),('Network adapters','net'),('Keyboard and mouse','input')):
        for path in sorted((sys/'class'/folder).glob('*')):
            if folder=='block' and (path.name.startswith(('loop','ram')) or (path/'partition').exists()):continue
            if folder=='input' and not path.name.startswith('input'):continue
            name=read_text(path/'name') or read_text(path/'device/name') or path.name
            devices.append(Device(name,category,str(path)))
    return tuple(sorted(devices,key=lambda d:(d.category,d.name)))

def system_summary(proc=Path('/proc'),root=Path('/')):
    mem=memory_info(proc);usage=shutil.disk_usage(root)
    return {'cpu':cpu_name(proc),'processors':os.cpu_count() or 1,
            'memory':mem.get('MemTotal',0),'available':mem.get('MemAvailable',mem.get('MemFree',0)),
            'swap':mem.get('SwapTotal',0),'swap_free':mem.get('SwapFree',0),
            'disk_total':usage.total,'disk_free':usage.free,'architecture':platform.machine()}


class DeviceTree:
    """Category and selection state for a read-only Device Manager tree.

    Preserve the selected sysfs path across refreshes and category changes.
    Expansion is session-local. Show system devices and categories that need
    attention initially. Connection view retains its existing flat list.
    """
    def load_devices(self,devices):
        self.devices=tuple(sorted(devices,key=lambda d:d.category))
        self.expanded={d.category for d in self.devices if d.category=='System devices' or d.status!='Working'}
        self.selection=self.scroll=0
        self.by_connection=False

    def rows(self):
        rows=[('Computer',None)]
        if self.by_connection:return rows+[(d.name,d) for d in self.devices]
        category=None
        for device in self.devices:
            if category!=device.category:
                category=device.category
                rows.append((category,None))
            if category in self.expanded:rows.append((device.name,device))
        return rows

    def select_row(self,index,rows=None):
        if rows is None:rows=self.rows()
        self.selection=max(0,min(index,len(rows)-1))
        self.scroll=max(0,min(self.scroll,self.selection,len(rows)-16))
        self.scroll=max(self.scroll,self.selection-15)

    def restore_row(self,previous):
        label,device=previous
        rows=self.rows()
        if device is not None:
            for index,(_,candidate) in enumerate(rows):
                if candidate is not None and candidate.path==device.path:
                    self.select_row(index,rows)
                    return
            label=device.category
        self.select_row(next((i for i,r in enumerate(rows) if r==(label,None)),0),rows)

    def replace_devices(self,devices):
        previous=self.rows()[self.selection]
        devices=tuple(sorted(devices,key=lambda d:d.category))
        old={d.category for d in self.devices}
        self.expanded.intersection_update(d.category for d in devices)
        self.expanded.update(d.category for d in devices if d.category not in old and
                             (d.status!='Working' or d.category=='System devices'))
        self.devices=devices
        # A driver may reclassify the selected node while its sysfs path
        # stays the same. Reveal its new parent on a type-view refresh.
        if not self.by_connection and previous[1] is not None:
            for device in devices:
                if device.path==previous[1].path:
                    self.expanded.add(device.category)
                    break
        self.restore_row(previous)

    def expand_category(self,category,opened):
        if self.by_connection:return
        rows=self.rows()
        if (category,None) not in rows[1:]:return
        previous=rows[self.selection]
        if opened:self.expanded.add(category)
        else:self.expanded.discard(category)
        self.restore_row(previous)

    def tree_key(self,name):
        rows=self.rows()
        label,device=rows[self.selection]
        if name in ('Up','Down','Home','End','Page_Up','Page_Down'):
            step={'Up':-1,'Down':1,'Page_Up':-16,'Page_Down':16,'Home':-len(rows),'End':len(rows)}
            self.select_row(self.selection+step[name],rows)
        elif name=='Left' and device:
            self.restore_row((device.category,None))
        elif name=='Right' and self.selection==0:self.select_row(1,rows)
        elif name in ('Left','Right','KP_Add','KP_Subtract','plus','minus'):
            if not self.selection or device or self.by_connection:return True
            if name=='Right' and label in self.expanded:self.select_row(self.selection+1,rows)
            elif name=='Left' and label not in self.expanded:self.select_row(0,rows)
            else:self.expand_category(label,name in ('Right','KP_Add','plus'))
        else:return False
        return True
