"""Native Date/Time sheet, calendar, clock, civil-time editing and DST policy."""
import calendar,math,time,subprocess
from datetime import datetime,timedelta
from dataclasses import replace
from pathlib import Path
from gi.repository import Gdk,GLib
from win95lx.apps.property_sheet import PropertySheet
from win95lx.control_panel.datetime_settings import DateTimeController,TimedateBackend,ZONES,native_zone_configuration,current_zone_text
from win95lx.shell.widgets import SHADOW,TEAL

class DateTimeWindow(PropertySheet):
    title='Date/Time Properties';asset_prefix='datetime';size=(404,341)
    tabs=('datetime','timezone');tab_rects=((10,29,73,22),(83,29,61,22))
    buttons=((158,308,75,23),(239,308,75,23),(320,308,75,23))
    def load_frames(self):
        profile=getattr(self.shell,'control_panel_profile','ie4')
        if profile not in ('classic','ie4','plus'):raise ValueError('Unknown Control Panel reference profile.')
        originals=super().load_frames()
        # Keys select independently measured roles; original bitmap files remain
        # shared and source-bound. Older bundles retain the unqualified frame.
        self._frame_names=tuple(f'datetime-{profile}-{tab}-frame.png'for tab in self.tabs)
        return originals
    def __init__(self,shell,backend=None,*,clock=None):
        super().__init__(shell);self.controller=DateTimeController(Path.home()/'.config/win95lx/datetime.json',backend or TimedateBackend())
        self.zones,self.daylight_catalog,self.zone_names=native_zone_configuration(self.assets)
        self.clock=clock or time.time
        self.zone_text=current_zone_text(self.controller.applied,self.zone_names,self.clock())
        if self.controller.pending.zone not in {zone for label,zone,offset in self.zones}:
            prefs=self.controller.pending;offset=prefs.offset
            label='(GMT'+('+' if offset>=0 else '-')+f'{abs(offset)//60:02}:{abs(offset)%60:02}) '+prefs.zone.rsplit('/',1)[-1].replace('_',' ')
            self.zones+=((label,prefs.zone,offset),)
        self.segment=0;self.digits='';self.digit_time=0;self.timer=GLib.timeout_add_seconds(1,self.tick);self.connect('destroy',self.cleanup)
        self.connect('delete-event',self.close_requested)
        self.focus_action=('month',)
    def close_requested(self,*_):self.action(('cancel',));return True
    def error(self,error):
        popup=getattr(self,'win95_combo_popup',None)
        if popup is not None and not popup.finished:popup.finish(None)
        return super().error(error)
    def help(self):
        from gi.repository import Gtk
        from win95lx.apps.dialogs import message_box
        message_box(self,self.title,'Date changes are previewed immediately. Choose OK to keep them.\n\nApply keeps changes to the time and time zone. Cancel restores the date shown when this window was opened and discards time or zone changes that have not been applied.',Gtk.MessageType.INFO)
    def cleanup(self,*_):
        if self.timer:GLib.source_remove(self.timer);self.timer=None
    def caption_focus(self,active):
        from win95lx.shell.window_activation import visual_active
        return super().caption_focus(bool(active or visual_active(self)))
    def tick(self):self.area.queue_draw();return True
    def value(self):
        if getattr(self.controller,'time_pending',False):return self.controller.edited
        return datetime.fromtimestamp(self.clock(),self.controller.applied.tzinfo).replace(tzinfo=None,microsecond=0)
    def edit(self,**values):
        current=self.value();year=values.get('year',current.year);month=values.get('month',current.month)
        if not 1601<=year<=9999:self.error('Enter a year from 1601 through 9999.');return
        day=min(values.get('day',current.day),calendar.monthrange(year,month)[1])
        try:
            value=current.replace(**{**values,'day':day})
            if any(name in values for name in ('year','month','day')):self.controller.preview_date(value)
            else:self.controller.edit_time(value)
        except (OSError,ValueError,RuntimeError,GLib.Error,subprocess.SubprocessError) as error:self.error(error)
        self.area.queue_draw()
    def draw_content(self,p):
        value=self.value();prefs=self.controller.pending
        popup=getattr(self,'win95_combo_popup',None)
        expanded=popup is not None and not popup.finished
        if self.tab==0:
            # Dynamic fields retain the original control borders and arrows.
            if expanded:
                from win95lx.control_panel.combo_field import ComboField
                ComboField((30,79,75,21)).draw(p,calendar.month_name[value.month],expanded=True)
            else:
                p.fill(33,82,51,16,'Hilight' if self.focus_action==('month',) else 'Window');p.text(calendar.month_name[value.month],34,83,'HilightText' if self.focus_action==('month',) else 'WindowText')
            p.fill(117,82,58,16,'Window');p.text(str(value.year),118,83,'WindowText')
            self.hit((30,79,75,21),('month',));self.hit((114,79,63,21),('year',))
            self.hit((178,80,16,10),('year-step',1));self.hit((178,90,16,10),('year-step',-1))
            p.fill(32,132,156,107,'Window')
            for row,week in enumerate(calendar.Calendar(firstweekday=6).monthdayscalendar(value.year,value.month)):
                for column,day in enumerate(week):
                    if not day:continue
                    label=str(day);x=40+round(column*22.5);y=135+row*18
                    if day==value.day:p.fill(x-1,y-1,p.font.width(label)+2,13,'ActiveTitle')
                    p.text(label,x,y,'TitleText' if day==value.day else 'WindowText');self.hit((32+round(column*22.5),133+row*18,22,18),('day',day))
            # Original dial markings stay untouched. The old hands lie wholly
            # inside this circle, so they are erased before drawing live hands.
            p.source('ButtonFace',brush=True);p.cr.arc(295,145,57,0,math.tau);p.cr.fill()
            for angle,length,width,color in (((value.hour%12+value.minute/60)*math.tau/12,34,5,TEAL),((value.minute+value.second/60)*math.tau/60,48,3,TEAL),(value.second*math.tau/60,50,1,SHADOW)):
                dx,dy=math.sin(angle),-math.cos(angle);px,py=-dy,dx
                points=((295+dx*length,145+dy*length),(295+px*width,145+py*width),(295-dx*9,145-dy*9),(295-px*width,145-py*width))
                p.cr.set_source_rgb(*(c/255 for c in color));p.cr.move_to(*points[0])
                for point in points[1:]:p.cr.line_to(*point)
                p.cr.close_path();p.cr.fill()
            text=value.strftime('%I:%M:%S %p').lstrip('0');p.fill(259,224,72,16,'Window');p.text(text,261,225,'WindowText')
            self.hit((257,222,76,21),('time',));self.hit((334,222,16,10),('time-step',1));self.hit((334,232,16,10),('time-step',-1))
            hour=str(value.hour%12 or 12);parts=(hour,f'{value.minute:02}',f'{value.second:02}',value.strftime('%p'))
            offsets=(0,p.font.width(hour+':'),p.font.width(hour+':00:'),p.font.width(hour+':00:00 '))
            for index,(part,offset) in enumerate(zip(parts,offsets)):
                self.hit((261+offset,224,p.font.width(part),16),('time',index))
                if self.focus_action and self.focus_action[0]=='time' and self.segment==index:
                    p.fill(261+offset,224,p.font.width(part),14,'Hilight');p.text(part,261+offset,225,'HilightText')
            p.fill(18,271,367,17,'ButtonFace');p.text(self.zone_text,19,272,'WindowText')
        else:
            index=next(index for index,(_,zone,_) in enumerate(self.zones) if zone==prefs.zone)
            if expanded:
                from win95lx.control_panel.combo_field import ComboField
                ComboField((21,58,362,21)).draw(p,self.zones[index][0],expanded=True)
            else:
                p.fill(25,62,338,13,'Hilight' if self.focus_action==('zone',) else 'Window')
                p.cr.save();p.cr.rectangle(25,62,338,13);p.cr.clip();p.text(self.zones[index][0],25,62,'HilightText' if self.focus_action==('zone',) else 'WindowText');p.cr.restore()
            self.hit((21,58,362,21),('zone',))
            rect=(21,277,363,16)
            enabled=self.daylight_enabled()
            from win95lx.control_panel.check_box import draw_unfocused_check_box
            # The original checked bitmap contains a quarantined8x8 patch.
            # Render the complete base in both states so live themes cannot
            # leave stock black/white pixels inside an enabled checked box.
            draw_unfocused_check_box(p,'Automatically adjust clock for &daylight saving changes',rect,
                                     checked=prefs.daylight,enabled=enabled)
            if enabled:
                self.hit(rect,('daylight',))
                self.command_mnemonics['d']=('daylight',)
            else:
                self.disabled.append((rect,'The selected time zone has no daylight-saving changes in the original Windows time-zone catalog. Your automatic-adjustment preference is retained.'))
    def step_time(self,amount):
        current=self.value();delta=(timedelta(hours=amount),timedelta(minutes=amount),timedelta(seconds=amount),timedelta(hours=12*amount))[self.segment]
        updated=current+delta
        if 1601<=updated.year<=9999:self.controller.edit_time(updated)
        self.area.queue_draw()
    def press(self,area,event):
        if event.button==1:
            for rect,action in reversed(self.hits):
                if action[0]in ('month','zone')and self.contains(rect,event.x,event.y):
                    # Native read-only fields open while the button is held,
                    # allowing the same press to drag into a row and release.
                    self.focus_action=action;self.pressed=None;self.action(action)
                    self.area.queue_draw();return True
        return super().press(area,event)
    def action(self,action):
        kind=action[0]
        if kind in ('month','zone'):
            from win95lx.apps.property_choice import PropertyChoicePopup
            current=getattr(self,'win95_combo_popup',None)
            if current is not None and not current.finished:return current.finish(None)
            if kind=='month':PropertyChoicePopup(self,(30,79,75,21),tuple(calendar.month_name[1:]),self.value().month-1,lambda index:self.edit(month=index+1),max_rows=12)
            else:
                index=next(index for index,(_,zone,_) in enumerate(self.zones) if zone==self.controller.pending.zone)
                PropertyChoicePopup(self,(21,58,362,21),tuple(label for label,zone,offset in self.zones),index,self.select_zone,max_rows=15)
        elif kind=='daylight':
            if not self.daylight_enabled():return
            self.controller.pending=replace(self.controller.pending,daylight=not self.controller.pending.daylight)
        elif kind=='year-step':self.edit(year=self.value().year+action[1])
        elif kind=='day':self.edit(day=action[1])
        elif kind=='time-step':self.step_time(action[1])
        elif kind=='time':
            if len(action)>1:self.segment=action[1]
        elif kind=='year':pass
        elif kind in ('cancel','ok'):
            try:self.controller.cancel() if kind=='cancel' else self.controller.commit()
            except (OSError,ValueError,RuntimeError,GLib.Error,subprocess.SubprocessError) as error:self.error(error);return
            self.destroy();return
        elif kind=='apply':
            before=self.controller.apply_revision
            result=super().action(action)
            if self.controller.apply_revision!=before:
                self.zone_text=current_zone_text(self.controller.applied,self.zone_names,self.clock())
                self.area.queue_draw()
            return result
        else:return super().action(action)
        self.area.queue_draw()
    def daylight_enabled(self):
        # A preexisting non-native Linux zone keeps its prior behavior. Only
        # source-bound native entries receive the measured historical rule.
        return self.daylight_catalog.get(self.controller.pending.zone,True)
    def select_zone(self,index):self.controller.pending=replace(self.controller.pending,zone=self.zones[index][1]);self.area.queue_draw()
    def focus_order(self):
        order=[('month',),('year',),('day',self.value().day),('time',self.segment)] if self.tab==0 else [('zone',)]+([('daylight',)]if self.daylight_enabled()else[])
        order+=[('ok',),('cancel',)]
        if self.controller.pending!=self.controller.applied or self.controller.edited is not None:order+=[('apply',)]
        return order
    def tab_changed(self):
        self.command_mnemonics.pop('d',None)
        self.focus_action=('month',) if self.tab==0 else ('zone',)
    def key(self,window,event):
        name=Gdk.keyval_name(event.keyval)
        if name and name.casefold()=='d' and event.state&Gdk.ModifierType.MOD1_MASK:
            # Input may precede the next paint:the cached mnemonic table is
            # presentation metadata,not authoritative control capability.
            if self.tab==0:
                self.focus_action=('month',);self.area.queue_draw()
            elif self.daylight_enabled():
                self.focus_action=('daylight',);self.action(('daylight',))
            return True
        action=self.focus_action;value=self.value()
        text_input=not bool(event.state&(Gdk.ModifierType.MOD1_MASK|Gdk.ModifierType.CONTROL_MASK|Gdk.ModifierType.SUPER_MASK|Gdk.ModifierType.META_MASK))
        if action and action[0] in ('month','year','day','time','zone'):
            kind=action[0]
            if kind in ('month','zone')and text_input and name=='space':return True
            if kind in ('month','zone') and (name=='F4' or name=='Down' and event.state&Gdk.ModifierType.MOD1_MASK):self.action(action);return True
            if kind=='time' and name in ('Left','Right'):self.segment=max(0,min(3,self.segment+(1 if name=='Right' else -1)));return True
            if name in ('Up','Down','Left','Right'):
                delta=1 if name in ('Up','Right') else -1
                if kind=='month':self.edit(month=(value.month-1+(-1 if name in ('Up','Left') else 1))%12+1)
                elif kind=='year':self.edit(year=value.year+delta)
                elif kind=='time':self.step_time(delta)
                elif kind=='zone':
                    index=next(index for index,(_,zone,_) in enumerate(self.zones) if zone==self.controller.pending.zone);self.select_zone(max(0,min(len(self.zones)-1,index+(-1 if name in ('Up','Left') else 1))))
                else:
                    updated=value+timedelta(days=delta if name in ('Left','Right') else -7 if name=='Up' else 7)
                    self.edit(year=updated.year,month=updated.month,day=updated.day)
                self.area.queue_draw();return True
            if text_input and name and name.isdigit() and kind in ('year','time'):
                now=GLib.get_monotonic_time();self.digits=(self.digits if now-self.digit_time<1500000 else '')+name;self.digit_time=now
                self.digits=self.digits[-(4 if kind=='year' else 2):];number=int(self.digits)
                if kind=='year' and len(self.digits)==4:self.edit(year=number)
                elif kind=='time':
                    if self.segment==0 and 1<=number<=12:self.edit(hour=number%12+(12 if value.hour>=12 else 0))
                    elif self.segment in (1,2) and number<60:self.edit(**{('minute' if self.segment==1 else 'second'):number})
                return True
            if text_input and kind=='time' and name and name.lower() in ('a','p'):self.edit(hour=value.hour%12+(12 if name.lower()=='p' else 0));return True
        return super().key(window,event)
