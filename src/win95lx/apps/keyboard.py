"""Windows 95 Keyboard Properties with real X11 repeat and layout changes."""
from dataclasses import replace
from pathlib import Path
from gi.repository import Gtk,Gdk,GLib
from win95lx.apps.property_sheet import PropertySheet
from win95lx.control_panel.keyboard_preferences import KeyboardPreferences,X11Keyboard,LAYOUTS,LAYOUT_NAMES,LAYOUT_DESCRIPTIONS,available_layouts
from win95lx.control_panel.preferences import PreferenceController
from win95lx.shell.text_entry import TextEntry,SingleLineEdit
from win95lx.shell.widgets import FACE,BLACK,LIGHT,NAVY,SHADOW

DRIVER_REASON='Change keyboard driver: Windows .DRV drivers cannot run in this session. Keyboard devices are managed by the running system; repeat speed and installed layouts work here.'

class KeyboardWindow(PropertySheet):
    native_tab_navigation=True
    tab_focus_rects=((12,32,41,16),(55,32,58,16),(115,32,47,16))
    title='Keyboard Properties';asset_prefix='keyboard'
    tabs=('speed','language','general')
    tab_rects=((10,29,44,22),(54,29,60,22),(114,29,49,22))

    def __init__(self,shell,backend=None):
        super().__init__(shell)
        self.controller=PreferenceController(Path.home()/'.config/win95lx/keyboard.json',backend or X11Keyboard(),KeyboardPreferences,self.apply_session)
        settings=Gtk.Settings.get_default()
        if not self.controller.path.exists():
            self.controller.applied=replace(self.controller.applied,blink_ms=min(1200,settings.get_property('gtk-cursor-blink-time')//2) if settings.get_property('gtk-cursor-blink') else 0)
            self.controller.pending=self.controller.applied
        self.test_entry=SingleLineEdit(limit=30000);self.test_scroll=0;self.test_paste_request=None;self.driver_entry=TextEntry('System keyboard');self.driver_scroll=0;self.language_selection=0
        self.layouts_available=available_layouts();self.layout_names=dict((code,label) for label,code in self.layouts_available)
        self.focus_action=('slider','delay_ms')
        self.caret=True;self.caret_timer=GLib.timeout_add(100,self.blink);self.last_blink=GLib.get_monotonic_time()
        self.connect('destroy',self.cleanup)
        self.connect('focus-out-event',self.invalidate_test_paste)

    def invalidate_test_paste(self,*_):
        self.test_paste_request=None;return False

    def cleanup(self,*_):
        self.invalidate_test_paste()
        if self.caret_timer:GLib.source_remove(self.caret_timer);self.caret_timer=None
    def apply_session(self,prefs):
        from win95lx.control_panel.keyboard_preferences import apply_session
        apply_session(Gtk.Settings.get_default(),prefs)
        self.shell.keyboard_preferences=prefs
    def update(self,**values):self.controller.pending=replace(self.controller.pending,**values).validate();self.area.queue_draw()
    def blink(self):
        delay=self.controller.pending.blink_ms
        if self.focus_action in (('entry','test'),('entry','driver')):
            now=GLib.get_monotonic_time()
            if delay and now-self.last_blink>=delay*1000:self.caret=not self.caret;self.last_blink=now;self.area.queue_draw()
        return True

    def draw_content(self,p):
        prefs=self.controller.pending
        if self.tab==0:
            for field,y,original in (('delay_ms',113,250),('rate',188,16),('blink_ms',337,530)):
                rect=(128,y,200,30);self.hit(rect,('slider',field))
                if getattr(prefs,field)!=original:
                    # Erase only the old thumb, retain independent native ticks.
                    p.fill(134,y,184,24,FACE)
                    for row,color in enumerate((SHADOW,BLACK,FACE,LIGHT),9):p.fill(134,y+row,184,1,color)
                    index,maximum=prefs.position(field);center=139+round(174*index/maximum)
                    source_x={'delay_ms':308,'rate':218,'blink_ms':256}[field]
                    self.sprite(p,(source_x,y+1,11,22),center-5,y+1)
            # Trackbar focus belongs to the control, not the full hit box.
            for x,y,w,h in ((126,113,201,1),(126,141,201,1),(126,113,1,29),(326,113,1,29)):p.fill(x,y,w,h,FACE)
            if self.focus_action and self.focus_action[0]=='slider':
                y={'delay_ms':113,'rate':188,'blink_ms':337}[self.focus_action[1]]
                for x in range(127,327,2):p.fill(x,y,1,1,SHADOW);p.fill(x,y+28,1,1,SHADOW)
                for yy in range(y+1,y+28,2):p.fill(126,yy,1,1,SHADOW);p.fill(326,yy,1,1,SHADOW)
            self.hit((45,255,314,22),('entry','test'))
            if self.test_entry.text or self.focus_action==('entry','test'):
                p.fill(47,257,309,18,LIGHT)
                # Measure once. Prefix measurement per glyph is quadratic at
                # the native 30,000-character limit.
                entry=self.test_entry;advances=[0]
                for char in entry.text:advances.append(advances[-1]+p.font.width(char))
                first=min(self.test_scroll,len(entry.text))
                if entry.cursor<first:
                    from bisect import bisect_left
                    target=max(0,min(advances[entry.cursor],advances[first]-307/4))
                    first=bisect_left(advances,target)
                elif advances[entry.cursor]-advances[first]>307:
                    first=entry.cursor
                    while first and advances[entry.cursor]-advances[first-1]<=307:first-=1
                self.test_scroll=first;left=advances[first]
                p.cr.save();p.cr.rectangle(47,257,309,18);p.cr.clip()
                a,b=entry.selection
                # The measured Win95 GDI extent considers at most 8192
                # characters and sign-extends its 16-bit width. This affects
                # painting only; keep the logical selected range intact.
                extent=advances[min(b,a+8192)]-advances[a]
                extent=(extent+32768)%65536-32768
                show_selection=a!=b and extent>0
                if show_selection:p.fill(48+advances[a]-left,257,extent,13,NAVY)
                for index in range(first,len(entry.text)):
                    x=48+advances[index]-left
                    if 48+advances[index+1]-left>356:break
                    p.text(entry.text[index],x,257,LIGHT if show_selection and a<=index<b else BLACK)
                if self.focus_action==('entry','test') and self.caret:
                    p.fill(48+advances[entry.cursor]-left,257,1,13,(255,255,0) if show_selection and a<=entry.cursor<b else BLACK)
                p.cr.restore()
        elif self.tab==1:
            layouts=tuple(prefs.layouts);self.language_selection=min(self.language_selection,len(layouts)-1)
            if layouts!=('us',) or self.language_selection:
                p.fill(36,101,331,80,LIGHT)
                for index,code in enumerate(layouts):
                    y=102+index*17;selected=index==self.language_selection
                    if selected:p.fill(36,y,331,17,NAVY)
                    p.text(self.layout_names.get(code,code),57,y+2,LIGHT if selected else BLACK)
                    p.fill(36,y,18,17,LIGHT);p.text({'us':'En','gb':'En'}.get(code,code.title()[:2]),39,y+2,BLACK)
                    description=LAYOUT_DESCRIPTIONS.get(code,code)
                    p.text(description,367-p.font.width(description),y+2,LIGHT if selected else BLACK)
                p.fill(124,239,135,17,FACE);p.text(self.layout_names.get(layouts[0],layouts[0]),125,241)
            for index in range(len(layouts)):self.hit((34,100+index*17,334,17),('language',index))
            self.button(p,'A&dd...',(33,202,108,23),('add',),len(layouts)<4,'This keyboard backend supports four layouts. Remove a language before adding another.')
            self.button(p,'P&roperties',(147,202,108,23),('properties',))
            self.button(p,'Re&move',(261,202,108,23),('remove',),len(layouts)>1,'At least one keyboard language must remain installed.')
            self.button(p,'&Set as Default',(261,236,108,23),('default',),self.language_selection>0,'The selected language is already the default.')
            # A shortcut is relevant only when more than one layout is installed.
            for value,x,label in (('alt_shift',34,'Left Alt+Shift'),('ctrl_shift',130,'Ctrl+Shift'),('none',209,'None')):
                if len(layouts)>1:
                    p.fill(x,302,90 if value=='alt_shift' else 72,15,FACE)
                    p.cr.set_source_rgb(0,0,0);p.cr.arc(x+6,309,5,0,6.283);p.cr.stroke();p.cr.set_source_rgb(1,1,1);p.cr.arc(x+6,309,4,0,6.283);p.cr.fill()
                    if prefs.switch==value:p.cr.set_source_rgb(0,0,0);p.cr.arc(x+6,309,2,0,6.283);p.cr.fill()
                    p.text(label,x+15,303);self.hit((x,300,91,18),('switch',value))
            if len(layouts)>1:
                p.text('Enable indicator on taskbar',43,342)
                if prefs.indicator:
                    for offset in range(3):p.fill(28+offset,346+offset,1,2,BLACK)
                    for offset in range(5):p.fill(30+offset,348-offset,1,2,BLACK)
                self.hit((24,339,216,19),('indicator',))
            else:self.disabled.append(((24,339,216,19),'Install a second keyboard language to enable the taskbar language indicator.'))
        else:
            entry=self.driver_entry;focused=self.caption_active and self.focus_action==('entry','driver')
            p.fill(26,134,269,19,FACE);self.hit((24,132,273,23),('entry','driver'))
            a,b=entry.selection if focused else (0,0)
            self.driver_scroll=max(0,p.font.width(entry.text[:entry.cursor])-266) if focused else 0
            p.cr.save();p.cr.rectangle(26,134,269,19);p.cr.clip()
            if a!=b:p.fill(27+p.font.width(entry.text[:a])-self.driver_scroll,135,p.font.width(entry.text[a:b]),13,NAVY)
            for index,char in enumerate(entry.text):p.text(char,27+p.font.width(entry.text[:index])-self.driver_scroll,135,LIGHT if a<=index<b else BLACK)
            if focused and self.caret:p.fill(27+p.font.width(entry.text[:entry.cursor])-self.driver_scroll,135,1,13,(255,255,0) if a<=entry.cursor<b else SHADOW)
            p.cr.restore()
            self.button(p,'Change...',(304,132,75,23),('driver',),False,DRIVER_REASON)

    def action(self,action):
        kind=action[0];prefs=self.controller.pending
        if kind=='language':self.language_selection=action[1]
        elif kind=='remove':
            if len(prefs.layouts)>1:
                layouts=list(prefs.layouts);variants=list(prefs.variants);layouts.pop(self.language_selection);variants.pop(self.language_selection)
                self.update(layouts=tuple(layouts),variants=tuple(variants));self.language_selection=max(0,self.language_selection-1)
        elif kind=='default' and self.language_selection>0:
            layouts=list(prefs.layouts);variants=list(prefs.variants);layouts.insert(0,layouts.pop(self.language_selection));variants.insert(0,variants.pop(self.language_selection));self.language_selection=0;self.update(layouts=tuple(layouts),variants=tuple(variants))
        elif kind=='switch':self.update(switch=action[1])
        elif kind=='indicator':self.update(indicator=not prefs.indicator)
        elif kind=='add':
            from win95lx.apps.choice_dialog import choose_language
            if len(prefs.layouts)>=4:self.error('This keyboard backend supports at most four installed layouts. Remove a language before adding another.');return
            code=choose_language(self,tuple((label,code) for label,code in self.layouts_available if code not in prefs.layouts))
            if code:
                if code not in prefs.layouts:
                    try:self.update(layouts=tuple(prefs.layouts)+(code,),variants=tuple(prefs.variants)+('',))
                    except ValueError as error:self.error(error)
        elif kind=='properties':
            from win95lx.apps.choice_dialog import choose_language
            code=prefs.layouts[self.language_selection];choices=tuple((label,key) for label,key in self.layouts_available if key==code or key not in prefs.layouts)
            selected=next((index for index,(_,key) in enumerate(choices) if key==code),0)
            replacement=choose_language(self,choices,selected,True)
            if replacement and replacement!=code:
                layouts=list(prefs.layouts);variants=list(prefs.variants);layouts[self.language_selection]=replacement;variants[self.language_selection]='';self.update(layouts=tuple(layouts),variants=tuple(variants))
        elif kind in ('slider','entry'):pass
        else:return super().action(action)
        self.area.queue_draw()

    def slider_at(self,action,x):
        field=action[1];maximum=self.controller.pending.position(field)[1]
        self.controller.pending=self.controller.pending.slider(field,round(max(0,min(1,(x-139)/174))*maximum));self.area.queue_draw()
    @staticmethod
    def driver_word_left(text,cursor):
        while cursor>0 and text[cursor-1].isspace():cursor-=1
        while cursor>0 and not text[cursor-1].isspace():cursor-=1
        return cursor
    @staticmethod
    def driver_word_right(text,cursor):
        while cursor<len(text) and not text[cursor].isspace():cursor+=1
        while cursor<len(text) and text[cursor].isspace():cursor+=1
        return cursor
    def driver_index(self,x):
        text=self.driver_entry.text;font=self.shell.font;point=x-27+self.driver_scroll
        for index,char in enumerate(text):
            if point<font.width(text[:index])+font.width(char)/2:return index
        return len(text)
    def entry_click(self,action,event):
        if action==('entry','driver'):
            entry=self.driver_entry;index=self.driver_index(event.x)
            if getattr(event,'type',None)==Gdk.EventType._2BUTTON_PRESS:
                entry.anchor=self.driver_word_left(entry.text,min(len(entry.text),index+1));entry.cursor=self.driver_word_right(entry.text,index)
            else:entry.cursor=entry.anchor=index
            self.last_blink=GLib.get_monotonic_time()
        else:self.test_entry.cursor=self.test_entry.anchor=len(self.test_entry.text)
        self.caret=True
    def update_driver_cursor(self,x,y):
        role='beam' if self.tab==2 and self.contains((24,132,273,23),x,y) else 'arrow'
        if self.get_realized() and role!=getattr(self,'driver_cursor_role',None):
            self.area.get_window().set_cursor(self.shell.cursor_for(role));self.driver_cursor_role=role
    def motion(self,area,event):
        self.driver_pointer=(event.x,event.y);self.update_driver_cursor(*self.driver_pointer)
        if self.pressed==('entry','driver'):
            self.driver_entry.cursor=self.driver_index(event.x);self.caret=True;self.last_blink=GLib.get_monotonic_time();self.area.queue_draw()
        return super().motion(area,event)
    def press(self,area,event):
        self.invalidate_test_paste()
        return super().press(area,event)
    def focus_changed(self):
        self.invalidate_test_paste()
        if self.focus_action==('entry','driver'):self.driver_entry.select_all();self.caret=True;self.last_blink=GLib.get_monotonic_time()
    def focus_order(self):
        if self.tab==0:order=[('slider','delay_ms'),('slider','rate'),('entry','test'),('slider','blink_ms')]
        elif self.tab==1:
            order=[('language',self.language_selection)]
            if len(self.controller.pending.layouts)<4:order+=[('add',)]
            order+=[('properties',)]
            if len(self.controller.pending.layouts)>1:order+=[('remove',)]
            if self.language_selection>0:order+=[('default',)]
            if len(self.controller.pending.layouts)>1:order+=[('switch',self.controller.pending.switch),('indicator',)]
        else:order=[('entry','driver')]
        order+=[('ok',),('cancel',)]
        if self.controller.pending!=self.controller.applied:order+=[('apply',)]
        return order
    def tab_changed(self):
        self.invalidate_test_paste()
        self.focus_action=(('slider','delay_ms'),('language',self.language_selection),('entry','driver'))[self.tab]
        if self.tab==2:self.driver_entry.select_all();self.caret=True;self.last_blink=GLib.get_monotonic_time()
        if hasattr(self,'driver_pointer'):self.update_driver_cursor(*self.driver_pointer)
    def test_clipboard(self,command):
        entry=self.test_entry
        snapshot=(entry.text,entry.cursor,entry.anchor)
        def received(_clipboard,text,token):
            if self.test_paste_request is not token:return
            self.invalidate_test_paste()
            if not self.get_mapped() or self.tab!=0 or self.focus_action!=('entry','test'):return
            if (entry.text,entry.cursor,entry.anchor)!=snapshot:return
            try:entry.paste(text)
            except ValueError:self.get_display().beep()
            self.caret=True;self.last_blink=GLib.get_monotonic_time();self.area.queue_draw()
        def raw_received(clipboard,selection,context):
            token,encoding=context
            if self.test_paste_request is not token:return
            try:
                data=selection.get_data()
                if selection.get_length()<0 or data is None:
                    if encoding=='utf-8':
                        clipboard.request_contents(Gdk.Atom.intern('STRING',False),raw_received,(token,'latin-1'))
                    else:clipboard.request_text(received,token)
                    return
                received(clipboard,bytes(data).decode(encoding),token)
            except (GLib.Error,RuntimeError,OSError,UnicodeError,TypeError):
                self.invalidate_test_paste();self.error('The Clipboard is unavailable. The entry has not been changed.')
        try:
            clipboard=Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
            if command=='paste':
                self.test_paste_request=object()
                clipboard.request_contents(Gdk.Atom.intern('UTF8_STRING',False),raw_received,(self.test_paste_request,'utf-8'))
            else:
                entry.copy(lambda text:clipboard.set_text(text,-1),cut=command=='cut')
                self.caret=True;self.last_blink=GLib.get_monotonic_time();self.area.queue_draw()
        except (GLib.Error,RuntimeError,OSError):
            self.invalidate_test_paste();self.error('The Clipboard is unavailable. The entry has not been changed.')

    def key(self,window,event):
        name=Gdk.keyval_name(event.keyval);ctrl=bool(event.state&Gdk.ModifierType.CONTROL_MASK)
        self.invalidate_test_paste()
        if self.tab==0 and not ctrl and event.state&Gdk.ModifierType.MOD1_MASK:
            target={'d':('slider','delay_ms'),'r':('slider','rate'),'t':('entry','test'),'b':('slider','blink_ms')}.get((name or '').casefold())
            if target is not None:
                self.focus_action=target
                if target==('entry','test'):self.test_entry.select_all();self.caret=True;self.last_blink=GLib.get_monotonic_time()
                self.area.queue_draw();return True
        if self.focus_action==('entry','driver') and not event.state&Gdk.ModifierType.MOD1_MASK:
            entry=self.driver_entry;shift=bool(event.state&Gdk.ModifierType.SHIFT_MASK)
            if ctrl and name in ('c','C','Insert'):
                left,right=entry.selection
                if left!=right:Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(entry.text[left:right],-1)
                return True
            if name in ('Left','Right','Home','End'):
                if name=='Home':entry.cursor=0
                elif name=='End':entry.cursor=len(entry.text)
                elif ctrl:entry.cursor=self.driver_word_left(entry.text,entry.cursor) if name=='Left' else self.driver_word_right(entry.text,entry.cursor)
                else:entry.cursor=max(0,min(len(entry.text),entry.cursor+(-1 if name=='Left' else 1)))
                if not shift:entry.anchor=entry.cursor
                self.caret=True;self.last_blink=GLib.get_monotonic_time();self.area.queue_draw();return True
            if name in ('BackSpace','Delete') or shift and name=='Insert' or ctrl and (name or '').casefold() in ('a','x','v') or not ctrl and Gdk.keyval_to_unicode(event.keyval) and chr(Gdk.keyval_to_unicode(event.keyval)).isprintable():return True
        if self.tab==1 and self.focus_action and self.focus_action[0]=='language' and name in ('Up','Down','Home','End'):
            count=len(self.controller.pending.layouts);self.language_selection=0 if name=='Home' else count-1 if name=='End' else max(0,min(count-1,self.language_selection+(1 if name=='Down' else -1)));self.focus_action=('language',self.language_selection);self.area.queue_draw();return True
        if self.tab==1 and self.focus_action and self.focus_action[0]=='switch' and name in ('Left','Right','Up','Down'):
            options=('alt_shift','ctrl_shift','none');index=options.index(self.controller.pending.switch);value=options[(index+(1 if name in ('Down','Right') else -1))%3];self.update(switch=value);self.focus_action=('switch',value);return True
        if self.focus_action and self.focus_action[0]=='slider' and name in ('Left','Right','Up','Down','Home','End'):
            field=self.focus_action[1];index,maximum=self.controller.pending.position(field)
            index=0 if name=='Home' else maximum if name=='End' else index+(1 if name in ('Right','Up') else -1)
            self.controller.pending=self.controller.pending.slider(field,index);self.area.queue_draw();return True
        if self.focus_action==('entry','test') and not event.state&Gdk.ModifierType.MOD1_MASK and not (ctrl and name=='Escape') and name not in ('Escape','Tab','ISO_Left_Tab','Return','KP_Enter','F1'):
            command=self.test_entry.clipboard_command(name,ctrl,bool(event.state&Gdk.ModifierType.SHIFT_MASK))
            if command:self.test_clipboard(command);return True
            char=chr(Gdk.keyval_to_unicode(event.keyval)) if Gdk.keyval_to_unicode(event.keyval) else ''
            if self.test_entry.key(name,char,ctrl,bool(event.state&Gdk.ModifierType.SHIFT_MASK)):self.caret=True;self.area.queue_draw();return True
        return super().key(window,event)
