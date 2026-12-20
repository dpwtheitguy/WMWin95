"""Native Date/Time sheet, calendar, clock, civil-time editing and DST policy."""
import calendar,math,time,subprocess
from datetime import datetime,timedelta
from dataclasses import replace
from pathlib import Path
from gi.repository import Gdk,GLib,Gtk
from win95lx.apps.property_sheet import PropertySheet
from win95lx.control_panel.datetime_settings import DateTimeController,TimedateBackend,ZONES,native_zone_configuration,current_zone_text
from win95lx.shell.widgets import SHADOW,TEAL
from win95lx.control_panel.year_edit import YearEdit
from win95lx.control_panel.caret import CaretClock
from win95lx.control_panel.held_repeat import HeldRepeat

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
        self.year_entry=YearEdit(str(self.value().year));self.year_focused=False
        self.year_paste_generation=0;self.year_closed=False;self.year_view_start=0
        self.year_dragging=False
        self.year_finishing=False;self.year_error_active=False
        self.year_window_focused=False
        self.year_repeat=HeldRepeat(self.repeat_year,GLib.timeout_add,GLib.source_remove)
        self.year_caret=CaretClock(lambda:not self.year_closed and self.year_focused and self.year_window_focused,
            self.year_blink_interval,self.area.queue_draw,GLib.timeout_add,GLib.source_remove)
        self.connect_after('focus-in-event',self.year_focus_in)
        self.connect_after('focus-out-event',self.year_focus_out)
        for widget in (self,self.area):
            widget.connect('grab-broken-event',self.year_grab_broken)
            widget.connect('event-after',self.year_event_after)
    def year_blink_interval(self):
        settings=Gtk.Settings.get_default()
        return max(1,settings.get_property('gtk-cursor-blink-time')//2) if settings.get_property('gtk-cursor-blink') else 0
    def enter_year(self,*,select_all=False):
        if not self.year_focused:
            self.year_entry.text=str(self.value().year);self.year_entry.cursor=self.year_entry.anchor=0
            self.year_focused=True;self.year_view_start=0
        if select_all:self.year_entry.select_all()
        self.focus_action=('year',);self.year_caret.refresh(reset=True)
    def finish_year(self):
        if getattr(self,'year_finishing',False):return False
        self.year_finishing=True
        try:return DateTimeWindow._finish_year(self)
        finally:self.year_finishing=False
    def _finish_year(self):
        if not getattr(self,'year_focused',False):return True
        repeat=getattr(self,'year_repeat',None)
        if repeat is not None:repeat.stop()
        self.year_dragging=False
        year=self.year_entry.resolved();current=self.value()
        if year!=current.year:
            day=min(current.day,calendar.monthrange(year,current.month)[1])
            try:self.controller.preview_date(current.replace(year=year,day=day),mark_changed=self.year_entry.sheet_modified)
            except (OSError,ValueError,RuntimeError,GLib.Error,subprocess.SubprocessError) as error:
                self.error(error);self.focus_action=('year',);return False
        self.year_entry.normalize();self.year_focused=False;self.year_paste_generation+=1
        self.year_caret.refresh();return True
    def year_focus_in(self,*_):
        if self.year_closed:return False
        from win95lx.shell.window_activation import has_input_focus
        self.year_window_focused=has_input_focus(self)
        if not self.year_window_focused:self.year_caret.refresh();return False
        if self.focus_action==('year',):self.enter_year()
        else:self.year_caret.refresh()
        return False
    def year_focus_out(self,*_):
        if self.year_closed:return False
        from win95lx.shell.window_activation import has_input_focus
        self.year_window_focused=has_input_focus(self)
        self.year_caret.refresh()
        if self.year_finishing or self.year_error_active:return False
        # GDK can deliver virtual FocusOut while the X11 owner is unchanged.
        if not self.year_window_focused:self.finish_year();self.area.queue_draw()
        return False
    def year_event_after(self,widget,event):
        # A GTK controller can consume the specialized event signal. Ownership
        # teardown must also observe the post-dispatch event,without consuming it.
        if event.type==Gdk.EventType.GRAB_BROKEN:self.year_grab_broken(widget,event)
    def year_grab_broken(self,_widget,event):
        payload=getattr(event,'grab_broken',event)
        if self.year_closed or getattr(payload,'keyboard',False)or self.year_finishing or self.year_error_active:return False
        if self.year_repeat.command is not None or self.year_dragging:
            if self.finish_year():
                from win95lx.shell.window_activation import has_input_focus
                if has_input_focus(self):self.enter_year()
            self.area.queue_draw()
        return False
    def close_year_input(self):
        self.year_closed=True;self.year_dragging=False
        if hasattr(self,'year_repeat'):self.year_repeat.close()
        if hasattr(self,'year_caret'):self.year_caret.close()
    def repeat_year(self,amount):self.year_spin(amount,held_elapsed=self.year_repeat.elapsed)
    def year_spin(self,amount,*,preview=False,held_elapsed=None):
        self.enter_year()
        year=self.year_entry.spin(amount)if held_elapsed is None else self.year_entry.spin_held(amount,held_elapsed)
        current=self.value()
        day=min(current.day,calendar.monthrange(year,current.month)[1])
        self.controller.stage_date(current.replace(year=year,day=day))
        if preview:
            if not self.finish_year():return
            self.enter_year()
        self.year_caret.refresh(reset=True);self.area.queue_draw()
    def year_clipboard(self,command):
        entry=self.year_entry;clipboard=Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        self.year_paste_generation+=1;token=self.year_paste_generation
        if command=='paste':
            state=(entry.text,entry.cursor,entry.anchor)
            def received(_clipboard,text):
                if self.year_closed or not self.year_focused or token!=self.year_paste_generation or state!=(entry.text,entry.cursor,entry.anchor):return
                entry.paste(text or'');self.year_caret.refresh(reset=True);self.area.queue_draw()
            clipboard.request_text(received)
        else:
            entry.copy(lambda text:clipboard.set_text(text,-1),cut=command=='cut')
            self.year_caret.refresh(reset=True);self.area.queue_draw()
    def focus_changed(self):
        if self.focus_action==('year',):self.enter_year(select_all=True)
        else:self.finish_year()
    def close_requested(self,*_):self.action(('cancel',));return True
    def error(self,error):
        prior=getattr(self,'year_error_active',False);self.year_error_active=True
        try:
            popup=getattr(self,'win95_combo_popup',None)
            if popup is not None and not popup.finished:popup.finish(None)
            return super().error(error)
        finally:self.year_error_active=prior
    def help(self):
        from gi.repository import Gtk
        from win95lx.apps.dialogs import message_box
        message_box(self,self.title,'Date changes are previewed immediately. Choose OK to keep them.\n\nApply keeps changes to the time and time zone. Cancel restores the date shown when this window was opened and discards time or zone changes that have not been applied.',Gtk.MessageType.INFO)
    def cleanup(self,*_):
        if self.timer:GLib.source_remove(self.timer);self.timer=None
        DateTimeWindow.close_year_input(self)
    def caption_focus(self,active):
        from win95lx.shell.window_activation import visual_active,has_input_focus
        return super().caption_focus(bool(active or has_input_focus(self) or visual_active(self)))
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
            DateTimeWindow.draw_year(self,p,value.year)
            self.hit((30,79,75,21),('month',));self.hit((115,79,63,21),('year',))
            self.hit((178,79,16,10),('year-step',1));self.hit((178,89,16,10),('year-step',-1))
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
    def draw_year(self,p,year):
        entry=self.year_entry;active=self.year_focused
        text=entry.text if active else str(year);start=self.year_view_start if active else 0
        if active:
            start=max(min(start,entry.cursor),entry.cursor-60)
            while start<entry.cursor and p.font.width(text[start:entry.cursor])>56:start+=1
            self.year_view_start=start
        # Limit painted glyphs even after a legal30000-character zero-prefixed
        # paste. The shared edit retains the full text for selection/clipboard.
        visible=text[start:start+60];left,right=entry.selection
        p.fill(117,81,59,17,'Window');p.cr.save();p.cr.rectangle(117,81,59,17);p.cr.clip()
        p.text(visible,118,82,'WindowText')
        if active and left!=right:
            first=max(left,start);last=min(right,start+len(visible))
            if last>first:
                x=118+p.font.width(text[start:first]);width=p.font.width(text[first:last])
                p.fill(x,82,width,13,'Hilight');p.text(text[first:last],x,82,'HilightText')
        if active and self.year_caret.visible:p.fill(118+p.font.width(text[start:entry.cursor]),82,1,13,'WindowText')
        p.cr.restore()
    def step_time(self,amount):
        current=self.value();delta=(timedelta(hours=amount),timedelta(minutes=amount),timedelta(seconds=amount),timedelta(hours=12*amount))[self.segment]
        updated=current+delta
        if 1601<=updated.year<=9999:self.controller.edit_time(updated)
        self.area.queue_draw()
    def year_position(self,x):
        entry=self.year_entry;font=self.shell.font;start=self.year_view_start
        return min(range(start,min(len(entry.text),start+60)+1),key=lambda i:abs(118+font.width(entry.text[start:i])-x))
    def press(self,area,event):
        if event.button==1:
            target=next((action for rect,action in reversed(self.hits) if self.contains(rect,event.x,event.y)),None)
            if target and target[0]=='year-step':
                if getattr(event,'type',None) in (Gdk.EventType._2BUTTON_PRESS,Gdk.EventType._3BUTTON_PRESS):return True
                self.pressed=None;self.year_repeat.start(target[1]);return True
            if target==('year',):
                self.enter_year();entry=self.year_entry;self.year_paste_generation+=1
                if getattr(event,'type',None)==Gdk.EventType._2BUTTON_PRESS:
                    entry.select_all();self.year_dragging=False
                else:
                    entry.cursor=self.year_position(event.x)
                    if not getattr(event,'state',0)&Gdk.ModifierType.SHIFT_MASK:entry.anchor=entry.cursor
                    self.year_dragging=True
                self.pressed=None;self.area.queue_draw();return True
            if target and target[0] not in ('caption','cancel') and not self.finish_year():return True
            for rect,action in reversed(self.hits):
                if action[0]in ('month','zone')and self.contains(rect,event.x,event.y):
                    # Native read-only fields open while the button is held,
                    # allowing the same press to drag into a row and release.
                    self.focus_action=action;self.pressed=None;self.action(action)
                    self.area.queue_draw();return True
        return super().press(area,event)
    def motion(self,area,event):
        if self.year_dragging:
            self.year_entry.cursor=self.year_position(event.x);self.year_paste_generation+=1
            self.year_caret.refresh(reset=True);self.area.queue_draw();return True
        if self.year_repeat.command is not None:
            command=('year-step',self.year_repeat.command)
            self.year_repeat.motion(any(action==command and self.contains(rect,event.x,event.y)for rect,action in self.hits))
            self.area.queue_draw();return True
        return super().motion(area,event)
    def release(self,area,event):
        if self.year_repeat.command is not None:
            self.year_repeat.stop()
            if self.finish_year():self.enter_year()
            self.area.queue_draw();return True
        if self.year_dragging:
            self.year_dragging=False;self.year_entry.cursor=self.year_position(event.x)
            self.year_caret.refresh(reset=True);self.area.queue_draw();return True
        return super().release(area,event)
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
        elif kind=='year-step':self.year_spin(action[1],preview=True)
        elif kind=='day':self.edit(day=action[1])
        elif kind=='time-step':self.step_time(action[1])
        elif kind=='time':
            if len(action)>1:self.segment=action[1]
        elif kind=='year':pass
        elif kind in ('cancel','ok'):
            if kind=='ok' and not DateTimeWindow.finish_year(self):return
            try:self.controller.cancel() if kind=='cancel' else self.controller.commit()
            except (OSError,ValueError,RuntimeError,GLib.Error,subprocess.SubprocessError) as error:self.error(error);return
            DateTimeWindow.close_year_input(self)
            self.destroy();return
        elif kind=='apply':
            if not self.finish_year():return
            before=self.controller.apply_revision
            result=super().action(action)
            if self.controller.apply_revision!=before:
                self.year_entry.sheet_modified=False
                self.zone_text=current_zone_text(self.controller.applied,self.zone_names,self.clock())
                self.area.queue_draw()
            return result
        else:
            if kind=='tab' and not self.finish_year():return
            return super().action(action)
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
        if self.focus_action==('year',) and not event.state&Gdk.ModifierType.MOD1_MASK:
            self.enter_year();ctrl=bool(event.state&Gdk.ModifierType.CONTROL_MASK);shift=bool(event.state&Gdk.ModifierType.SHIFT_MASK)
            if not event.state&Gdk.ModifierType.MOD1_MASK:
                command=self.year_entry.clipboard_command(name,ctrl,shift)
                if command:self.year_clipboard(command);return True
                if name in ('Up','Down') and not ctrl:self.year_spin(1 if name=='Up' else -1);return True
                code=Gdk.keyval_to_unicode(event.keyval);text=chr(code) if code else ''
                if self.year_entry.key(name,text,ctrl,shift):
                    self.year_paste_generation+=1;self.year_caret.refresh(reset=True);self.area.queue_draw();return True
        if name and name.casefold()=='d' and event.state&Gdk.ModifierType.MOD1_MASK:
            # Input may precede the next paint:the cached mnemonic table is
            # presentation metadata,not authoritative control capability.
            if not DateTimeWindow.finish_year(self):return True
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
