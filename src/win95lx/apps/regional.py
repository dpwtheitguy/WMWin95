"""Five-tab native Regional Settings with live Win95LX formatting effects."""
from dataclasses import replace
from datetime import datetime
from gi.repository import Gdk,Gtk,GLib
from win95lx.apps.property_sheet import PropertySheet
from win95lx.control_panel.regional_preferences import RegionalController,REGIONS,regional_preset,config_path
from win95lx.shell.text_entry import TextEntry,ClassicEdit
from win95lx.shell.widgets import Painter,FACE,BLACK,LIGHT,NAVY,SHADOW
from win95lx.shell.combo_box import ComboBox
from win95lx.apps.choice_dialog import ChoicePopup
from win95lx.apps.popup_events import local_point
from win95lx.shell.scrollbar import VerticalScrollbar
from win95lx.control_panel.regional_locales import LOCALES

# Measured control rectangles, not inferred from a different CPL's dialog units.
FIELDS={
 1:(('decimal',(174,129,120,21)),('digits',(174,157,120,21)),('grouping',(174,184,120,21)),('group_size',(174,212,120,21)),
    ('negative_sign',(174,254,120,21)),('negative_format',(174,282,120,21)),('leading_zero',(174,309,120,21)),('measurement',(174,337,120,21)),('list_separator',(174,365,120,21))),
 2:(('currency',(174,153,120,21)),('currency_position',(174,181,120,21)),('currency_negative',(174,209,120,21)),('currency_decimal',(174,251,120,21)),('currency_digits',(174,279,120,21)),('currency_grouping',(174,324,120,21)),('currency_group_size',(174,352,120,21))),
 3:(('time_style',(111,111,253,21)),('time_separator',(111,140,74,21)),('am',(111,188,74,21)),('pm',(111,217,74,21))),
 4:(('short_date',(125,150,239,21)),('date_separator',(125,179,75,21)),('long_date',(125,271,239,21))),
}
CHOICES={
 'decimal':('.',','),'grouping':(',','.',' '),'negative_sign':('-',),
 'negative_format':('(1.1)','-1.1','- 1.1','1.1-','1.1 -'),'leading_zero':('0.7','.7'),'measurement':('Metric','U.S.'),'list_separator':(',',';'),
 'currency':('$','£','€','¥'),'currency_position':('$1.1','1.1$','$ 1.1','1.1 $'),
 'currency_negative':('($1.1)','-$1.1','$-1.1','$1.1-','(1.1$)','-1.1$','1.1-$','1.1$-','-1.1 $','-$ 1.1','1.1 $-','$ 1.1-','$ -1.1','1.1- $','($ 1.1)','(1.1 $)'),
 'currency_decimal':('.',','),'currency_grouping':(',','.',' '),
 'time_style':('h:mm:ss tt','hh:mm:ss tt','H:mm:ss','HH:mm:ss'),'time_separator':(':','.'),'am':('AM',''),'pm':('PM',''),
 'short_date':('M/d/yy','M/d/yyyy','MM/dd/yy','MM/dd/yyyy','dd/MM/yyyy','yyyy-MM-dd'),
 'date_separator':('/','-','.'),'long_date':('dddd, MMMM dd, yyyy','MMMM d, yyyy','dddd, d MMMM yyyy','yyyy-MM-dd'),
}
NUMERIC=('digits','currency_digits','group_size','currency_group_size')
for key in NUMERIC:CHOICES[key]=tuple(str(n) for n in range(10))
FIXED=('negative_format','currency_position','currency_negative','leading_zero','measurement')+NUMERIC

# EM_GETLIMITTEXT from the editable ComboBox children on the four format pages.
EDIT_LIMITS={'decimal':3,'grouping':3,'negative_sign':4,'list_separator':3,
             'currency':5,'currency_decimal':3,'currency_grouping':3,
             'time_style':80,'time_separator':3,'am':8,'pm':8,
             'short_date':80,'date_separator':3,'long_date':80}

def format_label(key,text):
    # The pattern uses the universal sign. The formatter still uses its $ token.
    return text.replace('$','¤') if key in ('currency_position','currency_negative') else text


def numeric_key(name,current):
    if name in ('Home','Page_Up'):return 0
    if name in ('End','Page_Down'):return 9
    if name in ('Up','Left'):return max(0,current-1)
    if name in ('Down','Right'):return min(9,current+1)
    digit=name.removeprefix('KP_') if name else ''
    if len(digit)==1 and '0'<=digit<='9':return int(digit)
    return None


class NumericPopup(ChoicePopup):
    """List-only Regional combos track keyboard selection before dismissal."""
    def draw(self,_area,cr):
        combo=ComboBox(self.choices,self.value)
        combo.draw_list(Painter(cr,self.shell.font),0,-combo.height,self.width)
        return False

    def key(self,window,event):
        if self.finished:return True
        name=Gdk.keyval_name(event.keyval)
        if event.state&Gdk.ModifierType.MOD1_MASK and name in ('Up','Down'):
            return self.finish(self.value)
        if not event.state&(Gdk.ModifierType.CONTROL_MASK|Gdk.ModifierType.MOD1_MASK):
            value=numeric_key(name,self.value)
            if value is not None:
                self.value=value
                self.callback(value)
                self.area.queue_draw()
                return True
        return super().key(window,event)


def region_index(name,char,choices,index,page):
    if name=='Home':return 0
    if name=='End':return len(choices)-1
    steps={'Up':-1,'Left':-1,'Down':1,'Right':1,'Page_Up':-page,'Page_Down':page}
    if name in steps:return max(0,min(len(choices)-1,index+steps[name]))
    if char and char.isalnum():
        for offset in range(1,len(choices)+1):
            candidate=(index+offset)%len(choices)
            if choices[candidate].casefold().startswith(char.casefold()):return candidate
    return None


class RegionPopup(ChoicePopup):
    """The locale list exposes thirteen rows and a proportional scrollbar."""
    max_rows=13

    def __init__(self,*args):
        super().__init__(*args)
        self.area.add_events(Gdk.EventMask.BUTTON_RELEASE_MASK)
        self.area.connect('button-release-event',self.release)
        self.connect('button-release-event',self.release)

    @property
    def bar(self):
        return VerticalScrollbar.for_page(self.height-2,len(self.choices)-self.visible,self.visible)

    def draw(self,_area,cr):
        p=Painter(cr,self.shell.font)
        p.fill(0,0,self.width,self.height,BLACK)
        combo=ComboBox(self.choices[self.scroll:self.scroll+self.visible],self.value-self.scroll)
        combo.draw_list(p,0,-combo.height,self.width-16)
        # Focus is drawn over the text on the list. Its yellow edges turn
        # white descenders black wherever a glyph crosses the focus line.
        if 0<=combo.value<len(combo.choices):
            y=1+combo.value*combo.row_height
            cr.save()
            cr.rectangle(1,y,self.width-18,1)
            cr.rectangle(1,y+combo.row_height-1,self.width-18,1)
            cr.clip()
            p.text(combo.choices[combo.value],3,y,BLACK)
            cr.restore()
        self.bar.draw(p,self.width-17,1,self.scroll,track='window')
        return False

    def press(self,area,event):
        if self.finished:return True
        x,y=local_point(self,event)
        if event.button!=1 or not (self.width-17<=x<self.width-1 and 1<=y<self.height-1):
            return super().press(area,event)
        bar=self.bar
        t=bar.thumb_top(self.scroll)
        y-=1
        if t<=y<t+bar.thumb:
            self.drag=y-t
        else:
            delta=-1 if y<bar.arrow else 1 if y>=bar.height-bar.arrow else (-self.visible if y<t else self.visible)
            self.scroll=max(0,min(bar.maximum,self.scroll+delta))
            self.area.queue_draw()
        return True

    def motion(self,area,event):
        if self.finished:return True
        if self.drag is None:return super().motion(area,event)
        self.scroll=self.bar.value_at(local_point(self,event)[1]-1-self.drag)
        self.area.queue_draw()
        return True

    def release(self,area,event):
        self.drag=None
        return True

    def key(self,window,event):
        if self.finished:return True
        name=Gdk.keyval_name(event.keyval)
        if event.state&Gdk.ModifierType.MOD1_MASK and name in ('Up','Down'):
            return self.finish(self.value)
        if not event.state&(Gdk.ModifierType.CONTROL_MASK|Gdk.ModifierType.MOD1_MASK):
            value=region_index(name,chr(Gdk.keyval_to_unicode(event.keyval)),self.choices,self.value,self.visible)
            if value is not None:
                self.value=value
                self.scroll=max(value-self.visible+1,min(self.scroll,value))
                self.callback(value)
                self.area.queue_draw()
                return True
        return super().key(window,event)


class RegionalWindow(PropertySheet):
    title='Regional Settings Properties';asset_prefix='regional'
    tabs=('regional','number','currency','time','date')
    tab_rects=((10,29,94,22),(104,29,51,22),(155,29,54,22),(209,29,42,22),(251,29,44,22))
    def __init__(self,shell):
        super().__init__(shell);self.controller=RegionalController(config_path())
        self.editing_key=None;self.entry=TextEntry();self.focus_action=('tab',0)
        self.paste_request=None;self.list_popup=None
        self.sample_numbers={}
        self.connect('focus-out-event',self.invalidate_paste)
        self.connect('destroy',self.invalidate_paste)

    def caption_focus(self,active):
        return super().caption_focus(active or self.list_popup is not None)

    @property
    def numeric_popup(self):
        return self.list_popup if isinstance(self.list_popup,NumericPopup) else None

    def list_closed(self,*_):
        self.list_popup=None
        self.caption_focus(self.is_active())

    def invalidate_paste(self,*_):
        self.paste_request=None

    def start_entry(self,key):
        self.invalidate_paste()
        self.editing_key=key
        value=self.text_value(key)
        self.entry=ClassicEdit(value,limit=EDIT_LIMITS[key]) if key in EDIT_LIMITS else TextEntry(value)
        self.entry.select_all()

    def entry_changed(self,previous):
        # Native Apply remains enabled after cutting then restoring the text.
        if previous!=self.entry.text:self.controller.edited=self.editing_key
        self.area.queue_draw()

    def edit_clipboard(self,command):
        entry,key=self.entry,self.editing_key
        previous=entry.text
        def received(_clipboard,text,token):
            if self.paste_request is not token:return
            self.invalidate_paste()
            if not self.get_mapped() or self.entry is not entry or self.editing_key!=key:return
            if self.focus_action!=('field',key):return
            try:
                if entry.paste(text):self.entry_changed(previous)
            except ValueError as error:self.error(error)
        try:
            clipboard=Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
            if command=='paste':
                self.paste_request=object()
                clipboard.request_text(received,self.paste_request)
            elif entry.copy(lambda text:clipboard.set_text(text,-1),cut=command=='cut'):
                self.entry_changed(previous)
        except (GLib.Error,RuntimeError,OSError):
            self.invalidate_paste()
            self.error('The Clipboard is unavailable. The entry has not been changed.')

    def text_value(self,key):
        value=getattr(self.controller.pending,key)
        return ('0.7' if value else '.7') if key=='leading_zero' else str(value)
    def commit_entry(self):
        if self.editing_key is None:return True
        key=self.editing_key
        try:
            value=self.entry.text
            self.controller.pending=replace(self.controller.pending,**{key:value}).validate()
        except ValueError as error:
            self.focus_action=('field',key)
            self.error(error);return False
        self.invalidate_paste()
        self.controller.edited=None
        self.editing_key=None;return True
    def draw_content(self,p):
        prefs=self.controller.pending;now=datetime.now()
        if self.tab==0:
            self.hit((42,108,318,21),('region',))
            focused=self.caption_active and self.focus_action==('region',) and self.list_popup is None
            p.fill(44,110,298,17,LIGHT)
            if focused:
                p.fill(45,111,296,15,BLACK)
                p.fill(46,112,294,13,NAVY)
            p.text(prefs.region,46,112,LIGHT if focused else BLACK)
            if self.focus_action==('tab',0) and self.caption_active:
                p.fill(12,32,93,1,BLACK);p.fill(12,47,93,1,BLACK)
                p.fill(12,32,1,16,BLACK);p.fill(104,32,1,16,BLACK)
        else:
            for key,(x,y,w,h) in FIELDS[self.tab]:
                if key in NUMERIC:
                    focused=self.focus_action==('field',key) and self.list_popup is None and self.caption_active
                    p.fill(x+2,y+2,w-20,17,LIGHT)
                    if focused:
                        p.fill(x+3,y+3,w-22,15,BLACK)
                        p.fill(x+4,y+4,w-24,13,NAVY)
                    p.text(self.text_value(key),x+4,y+4,LIGHT if focused else BLACK)
                    self.hit((x,y,w,h),('field',key))
                    continue
                p.fill(x+2,y+2,w-20,17,LIGHT)
                text=self.entry.text if self.editing_key==key else self.text_value(key)
                p.cr.save();p.cr.rectangle(x+2,y+2,w-20,17);p.cr.clip()
                if self.editing_key==key:
                    a,b=self.entry.selection
                    if a!=b:p.fill(x+3+p.font.width(text[:a]),y+3,p.font.width(text[a:b]),13,NAVY)
                    for index,char in enumerate(text):p.text(char,x+3+p.font.width(text[:index]),y+3,LIGHT if a<=index<b else BLACK)
                    caret=(255,255,0) if key in EDIT_LIMITS and self.entry.cursor<b else BLACK
                    p.fill(x+3+p.font.width(text[:self.entry.cursor]),y+3,1,13,caret)
                elif key in FIXED:p.text(format_label(key,text),x+4,y+4)
                else:p.text(text,x+3,y+3)
                p.cr.restore();self.hit((x,y,w-17,h),('field',key));self.hit((x+w-17,y,17,h),('choices',key))
            if self.tab in (1,2):
                currency=self.tab==2
                # Native digit and grouping lists leave the current samples intact.
                sample=replace(prefs,**self.sample_numbers) if self.sample_numbers else prefs
                rects=((84,82,98,23),(253,82,98,23)) if currency else ((82,82,107,23),(262,82,107,23))
                for sign,(x,y,w,h) in zip((1,-1),rects):
                    p.fill(x+2,y+2,w-3,h-3,FACE)
                    p.cr.save();p.cr.rectangle(x+2,y+2,w-3,h-3);p.cr.clip()
                    p.text(sample.number(sign*123456789,currency),x+3,y+3,SHADOW);p.cr.restore()
            elif self.tab==3:
                p.fill(113,85,251,17,FACE);p.text(prefs.time(now),113,85,SHADOW)
            elif self.tab==4:
                for rect,text in (((128,125,235,17),prefs.date(now)),((128,246,235,17),prefs.date(now,prefs.long_date))):
                    x,y,w,h=rect;p.fill(*rect,FACE);p.cr.save();p.cr.rectangle(*rect);p.cr.clip();p.text(text,x,y,SHADOW);p.cr.restore()
                self.disabled.append(((108,69,271,21),'Gregorian Calendar is the supported calendar for this regional-formatting implementation. Additional calendar systems are unfinished.'))
    def choose(self,key):
        if not self.commit_entry():return
        locale=LOCALES.get(self.controller.pending.region)
        choices=getattr(locale,key) if locale and key in ('short_date','long_date','time_style') else CHOICES[key]
        value=self.text_value(key)
        if value not in choices:choices=(value,)+choices
        rect=dict(FIELDS[self.tab])[key]
        def select(index):self.selected(key,choices[index])
        if key in NUMERIC:
            self.focus_action=('field',key)
            self.list_popup=NumericPopup(self,self.logical_to_physical(rect),choices,choices.index(value),select)
            self.list_popup.connect('destroy',self.list_closed)
            self.area.queue_draw()
        else:
            labels=tuple(format_label(key,choice) for choice in choices)
            ChoicePopup(self,rect,labels,choices.index(value),select)
    def selected(self,key,value):
        if key in NUMERIC:
            self.sample_numbers.setdefault(key,getattr(self.controller.pending,key))
            value=int(value)
        elif key=='leading_zero':value=value=='0.7'
        try:self.controller.pending=replace(self.controller.pending,**{key:value}).validate()
        except ValueError as error:
            if self.list_popup is not None:self.list_popup.finish(None)
            self.error(error)
        self.editing_key=None;self.area.queue_draw()
    def press(self,area,event):
        # A rejected tab change must leave the outgoing field focused.
        previous=self.focus_action
        handled=super().press(area,event)
        if handled and self.pressed and self.pressed[0]=='tab':self.focus_action=previous
        return handled

    def focus_order(self):
        # A Ctrl+Tab followed immediately by Tab can precede the next paint.
        rows=[('field',name) for name,_ in FIELDS[self.tab]] if self.tab else [('region',)]
        rows.extend([('ok',),('cancel',)])
        if self.controller.pending!=self.controller.applied or self.controller.edited is not None:
            rows.append(('apply',))
        return rows

    def help(self):
        from win95lx.apps.dialogs import message_box
        text=('Switching tabs saves changes on the page you leave. Apply and OK also save changes. '
              'Cancel discards unsaved changes on the current page.')
        reasons=list(dict.fromkeys(reason for _,reason in self.disabled))
        if reasons:text+='\n\n'+'\n\n'.join(reasons)
        message_box(self,self.title,text,Gtk.MessageType.INFO)

    def save_page(self):
        key,edited=self.editing_key,self.controller.edited
        if not self.commit_entry():return False
        previous=self.controller.applied
        try:changed=self.controller.save_changes()
        except (OSError,ValueError,RuntimeError,GLib.Error) as error:
            if key is not None:
                self.editing_key=key
                self.controller.edited=edited
                self.focus_action=('field',key)
            self.error(error)
            self.area.queue_draw()
            return False
        self.sample_numbers.clear()
        if changed:
            # The taskbar reads current() in draw. Calculator caches its readout.
            self.shell.area.queue_draw()
            calculator=self.shell.accessory_windows.get('calc')
            changed_decimal=previous.decimal!=self.controller.applied.decimal
            if changed_decimal and calculator is not None and hasattr(calculator,'refresh'):
                try:
                    calculator.refresh()
                    calculator.queue_draw()
                except (OSError,RuntimeError,ValueError,GLib.Error):
                    self.error('Your settings were saved. Calculator could not update its display. '
                               'Close and reopen Calculator to see the new decimal symbol.')
        return True

    def action(self,action):
        self.invalidate_paste()
        kind=action[0]
        if kind=='cancel':self.editing_key=None;return super().action(action)
        if kind in ('tab','apply','ok'):
            if kind=='tab' and action[1]==self.tab:return
            if not self.save_page():return
            if kind=='tab':return super().action(action)
            if kind=='ok':self.destroy();return
        elif kind=='field':
            if not self.commit_entry():return
            key=action[1]
            if key in FIXED:self.choose(key)
            else:self.start_entry(key)
        elif kind=='choices':self.choose(action[1])
        elif kind=='region':
            self.focus_action=('region',)
            choices=self.region_choices()
            selected=choices.index(self.controller.pending.region)
            self.list_popup=RegionPopup(self,self.logical_to_physical((42,108,318,21)),choices,selected,self.region_selected)
            self.list_popup.connect('destroy',self.list_closed)
        else:return super().action(action)
        self.area.queue_draw()

    def region_choices(self):
        # Keep an existing legacy file selectable until a new region is saved.
        applied=self.controller.applied.region
        return REGIONS if applied in REGIONS else REGIONS+(applied,)

    def region_selected(self,index):
        region=self.region_choices()[index]
        if region==self.controller.pending.region:return
        self.sample_numbers.clear()
        applied=self.controller.applied
        self.controller.pending=applied if region==applied.region else regional_preset(region)
        self.area.queue_draw()
    def focus_changed(self):
        if self.focus_action and self.focus_action[0]=='field' and self.focus_action[1] not in FIXED:
            self.start_entry(self.focus_action[1])
    def tab_changed(self):
        self.focus_action=('region',) if self.tab==0 else ('field',FIELDS[self.tab][0][0]);self.focus_changed()
    def key(self,window,event):
        self.invalidate_paste()
        name=Gdk.keyval_name(event.keyval);ctrl=bool(event.state&Gdk.ModifierType.CONTROL_MASK);shift=bool(event.state&Gdk.ModifierType.SHIFT_MASK)
        alt=bool(event.state&Gdk.ModifierType.MOD1_MASK)
        if alt and name in ('a','A'):
            # The last painted Apply state may predate a queued edit.
            if self.controller.pending!=self.controller.applied or getattr(self.controller,'edited',None) is not None:
                self.action(('apply',))
                if self.editing_key is None and self.focus_action and self.focus_action[0]=='field':
                    self.focus_changed()
            return True
        if self.tab==0 and self.focus_action==('region',) and not (alt or ctrl):
            choices=self.region_choices()
            index=choices.index(self.controller.pending.region)
            value=region_index(name,chr(Gdk.keyval_to_unicode(event.keyval)),choices,index,RegionPopup.max_rows)
            if value is not None:
                self.region_selected(value)
                return True
        if self.focus_action and self.focus_action[0]=='field' and self.focus_action[1] in NUMERIC and not (alt or ctrl):
            field=self.focus_action[1]
            value=numeric_key(name,getattr(self.controller.pending,field))
            if value is not None:
                self.selected(field,str(value))
                return True
        if self.editing_key and not alt and name not in ('Escape','Tab','ISO_Left_Tab','Return','KP_Enter','F1'):
            char=chr(Gdk.keyval_to_unicode(event.keyval)) if Gdk.keyval_to_unicode(event.keyval) else ''
            if name=='F4':self.choose(self.editing_key);return True
            if isinstance(self.entry,ClassicEdit):
                command=self.entry.clipboard_command(name,ctrl,shift)
                if command:self.edit_clipboard(command);return True
            previous=self.entry.text
            if self.entry.key(name,char,ctrl,shift):self.entry_changed(previous);return True
        if not ctrl and name in ('Tab','ISO_Left_Tab') and not self.commit_entry():return True
        if self.focus_action and self.focus_action[0] in ('choices','field','region'):
            if (name=='F4' and not alt) or (name=='Down' and alt):
                self.action(('region',) if self.focus_action[0]=='region' else ('choices',self.focus_action[1]));return True
        return super().key(window,event)
