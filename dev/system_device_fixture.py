"""Static synthetic inventory transcribed from the measured classic tree states."""
def native_inventory():
 from win95lx.control_panel.system_info import Device
 data=[
 # Native DeviceDesc and Properties both retain four trailing spaces.
 ('CDROM',['QEMU QEMU DVD-ROM'+' '*4]),
 ('Disk drives',['GENERIC IDE  DISK TYPE95']),
 ('Display adapters',['Cirrus Logic']),
 ('Floppy disk controllers',['Standard Floppy Disk Controller']),
 ('Hard disk controllers',['Standard IDE/ESDI Hard Disk Controller']*2),
 ('Keyboard',['Standard 101/102-Key or Microsoft Natural Keyboard']),
 ('Monitor',['(Unknown Monitor)']),
 ('Mouse',['Standard PS/2 Port Mouse']),
 ('Ports (COM & LPT)',['Communications Port (COM1)','Printer Port (LPT1)']),
 ('System devices',['Advanced Power Management support','Direct memory access controller','Numeric data processor','Plug and Play BIOS','Programmable interrupt controller','System board','System CMOS/real time clock','System speaker','System timer'])]
 return tuple(Device(name,label,f'/fixture/{index}/{j}',status='Needs attention' if name in ('Standard Floppy Disk Controller','Plug and Play BIOS') else 'Working')for index,(label,names)in enumerate(data)for j,name in enumerate(names))
