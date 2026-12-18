"""Native System Properties with actual guest inventory and performance facts."""
from gi.repository import Gtk,Gdk
from win95lx.apps.property_sheet import PropertySheet
from win95lx.control_panel.system_info import DeviceTree,inventory,system_summary
from win95lx.shell.widgets import FACE,BLACK,LIGHT,NAVY,SHADOW
from win95lx.shell.scrollbar import VerticalScrollbar
from win95lx.shell.command_button import outline,parse_label

# SYSDM.CPL dialog 505, control IDs 1373 and 1375.
_DEVICE_GROUPS=((False,'View devices by &type',(28,67,120,16)),
                (True,'View devices by &connection',(178,67,167,16)))

_PROPERTIES='P&roperties'
_REFRESH='Re&fresh'
_DIAGNOSTICS='&Diagnostics...'

# Source icon positions and branch metrics from the original System device frame.
_DEVICE_ICONS={'CDROM':108,'Disk drives':124,'Display adapters':140,
               'Floppy disk controllers':156,'Hard disk controllers':188,
               'Keyboard':204,'Keyboard and mouse':204,'Monitor':220,
               'Mouse':236,'Ports':252,'Ports (COM & LPT)':252,'System devices':268}


class SystemWindow(DeviceTree,PropertySheet):
    title='System Properties';asset_prefix='system';size=(410,448)
    tabs=('general','devices','hardware-profiles','performance')
    tab_rects=((10,29,49,22),(59,29,92,22),(151,29,95,22),(246,29,73,22))
    buttons=((245,415,75,23),(326,415,75,23))
    def __init__(self,shell):
        super().__init__(shell);self.summary=system_summary();self.load_devices(inventory());self.device_drag=None;self.double_row=None
        self.area.connect('scroll-event',self.wheel)

    def device_bar(self):return VerticalScrollbar.for_page(263,max(0,len(self.rows())-16),16)

    def draw_devices(self,p):
        rows=self.rows()
        self.selection=min(self.selection,len(rows)-1)
        self.scroll=min(self.scroll,max(0,len(rows)-16))
        bar=self.device_bar()
        right=363 if bar.maximum else 379
        p.fill(30,92,349,263,LIGHT)
        p.cr.save();p.cr.rectangle(30,92,right-30,263);p.cr.clip()
        last_category=self.devices[-1].category if self.devices else None
        for index in range(self.scroll,min(len(rows),self.scroll+17)):
            label,device=rows[index]
            category=index>0 and device is None
            child=device is not None and not self.by_connection
            y=92+16*(index-self.scroll)
            x=30 if index==0 else 68 if child else 49
            if index:
                next_row=rows[index+1] if index+1<len(rows) else None
                last=next_row is None or next_row[1] is None
                if child and device.category!=last_category:
                    for yy in range(y,y+16,2):p.fill(38,yy,1,1,SHADOW)
                bx=x-11
                end=y+10 if (child and last) or (category and label==last_category) or not next_row else y+16
                for yy in range(y,end,2):p.fill(bx,yy,1,1,SHADOW)
                for xx in range(bx,x,2):p.fill(xx,y+8,1,1,SHADOW)
                if category:
                    p.fill(34,y+4,9,9,SHADOW);p.fill(35,y+5,7,7,LIGHT)
                    p.fill(36,y+8,5,1,BLACK)
                    if label not in self.expanded:p.fill(38,y+6,1,5,BLACK)
            # The staged frame also contains the original warning icons.
            source_x,source_y=49,_DEVICE_ICONS.get(device.category if device else label,268)
            if index==0:source_x,source_y=30,92
            elif device is not None and getattr(device,'status','Working')!='Working':
                source_x,source_y=68,172 if device.category=='Floppy disk controllers' else 332
            self.sprite(p,(source_x,source_y,16,16),x,y)
            text=x+19
            width=min(right-text,p.font.width(label)+4)
            if index==self.selection:
                p.fill(text,y,width,16,NAVY)
                if self.caption_active and self.focus_action==('device-tree',):
                    outline(p,(text,y,width,16),BLACK)
            p.text(label,text+2,y+1,LIGHT if index==self.selection else BLACK)
            self.hit((30,y,right-30,min(16,355-y)),('device',index))
            if category:self.hit((34,y+4,9,min(9,351-y)),('expand',label))
        p.cr.restore()

    def draw_content(self,p):
        if self.tab==3:
            reason=self.shell.component_activation.reason
            self.button(p,_DIAGNOSTICS,(12,415,96,23),('diagnostics',),not reason,reason)
        info=self.summary
        if self.tab==0:
            p.fill(210,66,189,241,FACE)
            for label,x,y,bold in (('System:',214,70,False),('Win95LX',232,88,False),('Compatibility Edition',232,106,False),
                                   ('Registered to:',214,150,False),('Current user',232,169,False),('Computer:',214,252,False),
                                   (info['architecture'],232,270,False),(f"{info['memory']/1048576:.1f}MB RAM",232,288,False)):
                p.text(label,x,y,bold=bold)
        elif self.tab==1:
            # The original frame includes the selected tab's focus border.
            if not self.caption_active or self.focus_action!=('tab',1):
                outline(p,(61,32,89,16),FACE)
            self.draw_devices(p)
            rows=self.rows()
            bar=self.device_bar()
            if bar.maximum:
                bar.draw(p,363,92,self.scroll,track="window")
                top=92+bar.thumb_top(self.scroll)
                self.hit((363,92,16,16),('scroll',-1));self.hit((363,339,16,16),('scroll',1))
                self.hit((363,108,16,max(0,top-108)),('scroll',-16))
                self.hit((363,top+bar.thumb,16,max(0,339-top-bar.thumb)),('scroll',16))
            if self.by_connection:
                self.sprite(p,(178,68,13,13),28,68);self.sprite(p,(28,68,13,13),178,68)
            self.command_mnemonics.update(self.current_mnemonics())
            for mode,raw,rect in _DEVICE_GROUPS:
                action=('group',mode)
                self.hit(rect,action)
                if self.caption_active and self.focus_action==action:
                    label,_=parse_label(raw)
                    outline(p,(rect[0]+17,rect[1],p.font.width(label)+2,16),BLACK)
            self.button(p,_PROPERTIES,(28,365,84,23),('properties',),rows[self.selection][1] is not None,'Select a device to view its properties.')
            self.button(p,_REFRESH,(118,365,84,23),('refresh',))
            self.button(p,'R&emove',(208,365,84,23),('remove',),False,'Device removal: administrative device-policy integration is unfinished. Windows drivers cannot be installed or removed here; Refresh and device properties use the actual devices.')
            self.button(p,'Pri&nt...',(298,365,83,23),('print',),False,'Printing the device inventory: the native CUPS print-dialog integration is unfinished.')
        elif self.tab==2:
            p.fill(30,157,348,90,LIGHT);p.fill(30,157,348,13,NAVY);p.text('Current Configuration',32,157,LIGHT)
            reason='Hardware boot profiles: integration with the boot loader and device policy is unfinished. The current session remains active; no profile choice is simulated.'
            for label,rect in (('Copy...',(28,269,114,23)),('Rename...',(147,269,114,23)),('Delete',(267,269,114,23))):self.button(p,label,rect,('profile',label),False,reason)
        else:
            p.fill(153,84,229,122,FACE)
            memory=info['memory'];available=round(info['available']*100/max(1,memory))
            values=(f'{memory/1048576:.1f}MB of RAM',f'{available}% available','Native file system',f"{info['swap']/1048576:.1f}MB swap",'Not enabled','No PCMCIA sockets detected')
            for index,value in enumerate(values):p.text(value,154,85+21*index)
            p.fill(42,237,326,53,LIGHT);p.text('Memory and disk statistics are live.',44,239)
            self.button(p,'Details...',(295,295,75,23),('details',))
            for label,rect,key in (('File System...',(40,355,105,23),'filesystem'),('Graphics...',(151,355,105,23),'graphics'),('Virtual Memory...',(262,355,108,23),'memory')):
                self.button(p,label,rect,(key,))
    def action(self,action):
        if action[0]=='diagnostics':
            reason=self.shell.component_activation.reason
            if reason:self.message('System Diagnostics',reason);return
            from win95lx.apps.dialogs import message_box
            response=message_box(self,'System Diagnostics','Open Event Viewer to search application and system events?',Gtk.MessageType.QUESTION,(('Open',Gtk.ResponseType.OK),('Cancel',Gtk.ResponseType.CANCEL)))
            if response==Gtk.ResponseType.OK:self.shell.launch_accessory('eventvwr')
            return
        kind=action[0]
        if kind=='device':
            self.focus_action=('device-tree',)
            self.select_row(action[1])
            if self.double_row==action:
                self.double_row=None
                self.activate_row()
        elif kind=='expand':
            self.focus_action=('device-tree',)
            # A pointer click after wheel scrolling must not jump back to an
            # unrelated off-screen selection.
            if not self.scroll<=self.selection<self.scroll+16:
                rows=self.rows()
                if (action[1],None) not in rows:return
                self.selection=rows.index((action[1],None))
            self.expand_category(action[1],action[1] not in self.expanded)
        elif kind=='scroll':
            self.scroll=max(0,min(self.device_bar().maximum,self.scroll+action[1]))
            if self.focus_action and self.focus_action[0]=='scroll':self.focus_action=('device-tree',)
        elif kind=='group':
            if self.tab!=1:return
            # Re-selecting the checked radio also resets the native tree.
            self.load_devices(self.devices)
            self.by_connection=action[1]
            self.describe_group()
        elif kind=='refresh':
            try:devices,summary=inventory(),system_summary()
            except (OSError,ValueError,RuntimeError) as error:self.error(error);return
            self.replace_devices(devices);self.summary=summary
        elif kind=='properties':
            device=self.rows()[self.selection][1]
            if device:self.message('Device Properties',device.name+'\nType: '+device.category+'\nStatus: '+device.status+'\nDriver: '+(device.driver or 'Managed by the system')+'\nLocation: '+device.path)
        elif kind in ('details','filesystem','graphics','memory'):
            self.summary=system_summary();info=self.summary
            if kind=='filesystem':text=f"Capacity: {info['disk_total']:,} bytes\nFree space: {info['disk_free']:,} bytes\nFile-system cache is managed automatically."
            elif kind=='graphics':text=f'{self.get_screen().get_width()} by {self.get_screen().get_height()} pixels\nDisplay settings can be changed in Display Properties.'
            else:text=f"Physical memory: {info['memory']:,} bytes\nAvailable: {info['available']:,} bytes\nSwap space: {info['swap']:,} bytes\nFree swap: {info['swap_free']:,} bytes\nVirtual memory is managed automatically."
            self.message({'filesystem':'File System Properties','graphics':'Graphics Properties','memory':'Virtual Memory'}.get(kind,'Performance Details'),text)
        else:return super().action(action)
        self.area.queue_draw()
    def activate_row(self):
        label,device=self.rows()[self.selection]
        if device:self.action(('properties',))
        elif self.selection:self.expand_category(label,label not in self.expanded)
        self.area.queue_draw()

    def press(self,area,event):
        self.double_row=None
        if self.tab==1 and event.button==1 and getattr(event,'type',None)==Gdk.EventType._2BUTTON_PRESS:
            if self.pressed and self.pressed[0]=='device':self.double_row=self.pressed
            return True
        if self.tab==1 and event.button==1 and self.device_bar().maximum:
            bar=self.device_bar();top=92+bar.thumb_top(self.scroll)
            if 363<=event.x<379 and top<=event.y<top+bar.thumb:
                self.device_drag=event.y-top;self.focus_action=('device-tree',);return True
        handled=super().press(area,event)
        if self.tab==1 and handled and self.pressed and self.pressed[0] in ('device','expand','scroll'):
            self.focus_action=('device-tree',)
        return handled
    def motion(self,area,event):
        if self.device_drag is not None:
            self.scroll=self.device_bar().value_at(event.y-92-self.device_drag);self.area.queue_draw();return True
        return super().motion(area,event)
    def release(self,area,event):
        if self.device_drag is not None:self.device_drag=None;self.area.queue_draw();return True
        return super().release(area,event)
    def wheel(self,area,event):
        if self.tab!=1 or not (28<=event.x<381 and 90<=event.y-self.body_offset<357):return False
        if event.direction==Gdk.ScrollDirection.UP:delta=-3
        elif event.direction==Gdk.ScrollDirection.DOWN:delta=3
        else:
            valid,dx,dy=event.get_scroll_deltas()
            if not valid or not dy:return False
            delta=3 if dy>0 else -3
        self.action(('scroll',delta));return True
    def current_mnemonics(self):
        """Use current page and selection, even between queued input and paint."""
        commands={}
        def register(raw,action):
            label,index=parse_label(raw)
            commands[label[index].casefold()]=action
        if self.tab==1:
            for mode,raw,_ in _DEVICE_GROUPS:register(raw,('group',mode))
            register(_REFRESH,('refresh',))
            if self.rows()[self.selection][1] is not None:register(_PROPERTIES,('properties',))
        elif self.tab==3 and not self.shell.component_activation.reason:
            register(_DIAGNOSTICS,('diagnostics',))
        return commands

    def describe_group(self):
        mode='Connection view, flat list.' if self.by_connection else 'Type view.'
        self.area.get_accessible().set_description(
            mode+' Alt+T views devices by type. Alt+C selects connection view.' if self.tab==1 else '')

    def tab_changed(self):
        self.device_drag=self.double_row=None
        self.focus_action=('tab',1) if self.tab==1 else None
        self.describe_group()

    def focus_order(self):
        if self.tab!=1:return super().focus_order()
        return [('tab',1),('group',self.by_connection),('device-tree',)]+[
            action for _,action in self.hits if action in self.command_actions and action!=('cancel',)
        ]+[('cancel',)]

    def message(self,title,text):
        from win95lx.apps.dialogs import message_box
        message_box(self,title,text,Gtk.MessageType.INFO)
    def key(self,window,event):
        name=Gdk.keyval_name(event.keyval)
        if event.state&Gdk.ModifierType.MOD1_MASK:
            self.command_mnemonics=self.current_mnemonics()
        if self.tab==1 and not event.state&(Gdk.ModifierType.CONTROL_MASK|Gdk.ModifierType.MOD1_MASK):
            if self.focus_action in (None,('tab',1),('device-tree',)):
                if name in ('Return','KP_Enter'):self.activate_row();return True
                if self.tree_key(name):
                    self.focus_action=('device-tree',)
                    self.area.queue_draw()
                    return True
            elif self.focus_action[0]=='group' and name in ('Left','Right','Up','Down'):
                self.focus_action=('group',not self.by_connection)
                self.action(self.focus_action)
                return True
        return super().key(window,event)
