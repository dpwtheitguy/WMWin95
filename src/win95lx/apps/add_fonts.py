"""The Windows 95 Add Fonts browser, backed by personal Fontconfig installs."""
from pathlib import Path
from threading import Event,Thread
import subprocess,time
import cairo
from gi.repository import Gtk,Gdk,Gio,GLib
from win95lx.apps.choice_dialog import ChoicePopup
from win95lx.apps.fonts import FontMenu
from win95lx.apps import applet_system_menu
from win95lx.apps.reserved_shortcuts import bind as bind_reserved_shortcuts
from win95lx.apps.popup_events import local_point
from win95lx.control_panel.font_sources import Drive,scan,install_source
from win95lx.control_panel.display_preferences import install_palette_filter
from win95lx.shell.command_button import draw_command_button,outline,parse_label
from win95lx.shell.scrollbar import VerticalScrollbar,draw_scrollbar_face
from win95lx.shell.widgets import Painter,FACE,BLACK,LIGHT,SHADOW,NAVY
from win95lx.shell.window_bounds import fit_bounds
from win95lx.shell.system_menu import ARROWS,WindowOperation

BUTTONS={'ok':('OK',32),'cancel':('Cancel',61),'all':('&Select All',97),'help':('&Help',126)}
LISTS={'fonts':(12,48,287,95,13),'folders':(12,199,138,104,16)}
COMBO=(161,198,138,22)
GLYPHS=('caption','open','current','closed','fixed','floppy','cd')
YELLOW=(255,255,0)
ERRORS=(ValueError,RuntimeError,OSError,subprocess.SubprocessError)
HELP=('Double-click a folder or select it and press Enter. Pick fonts with Ctrl+click or Shift+click, '
      'then choose OK. Select All is available when this folder contains supported fonts.\n\n'
      'Clear Copy to register a link instead. A linked font needs its original file and drive. '
      'Deleting its registration leaves the original file alone. Use F5 to refresh the list.')

def local_drives(shell):
    # Use the same presentation boundary as Explorer. Never mount media here.
    root=shell._drive.view.root
    drives=[Drive('c',root)]
    mounts=[]
    for mount in Gio.VolumeMonitor.get().get_mounts():
        path=mount.get_root().get_path()
        if not path or not path.startswith(('/media/','/run/media/','/mnt/')):continue
        kind='cd' if 'optical' in mount.get_icon().to_string() else 'fixed'
        mounts.append((Path(path),kind,mount.get_name()))
    for path,kind,name in sorted(set(mounts)):
        if len(drives)>=24:break
        drives.append(Drive(chr(99+len(drives)),path,kind,name))
    return tuple(drives)

def inside(rect,x,y):
    a,b,w,h=rect[:4]
    return a<=x<a+w and b<=y<b+h

def text(p,label,x,y):
    value,index=parse_label(label)
    p.menu_text(value,x,y,BLACK,index)

def inset(p,x,y,w,h):
    p.fill(x,y,w,h,LIGHT)
    p.fill(x,y,w-1,1,SHADOW);p.fill(x,y,1,h-1,SHADOW)
    p.fill(x+1,y+1,w-3,1,BLACK);p.fill(x+1,y+1,1,h-3,BLACK)
    p.fill(x+w-2,y+1,1,h-2,FACE);p.fill(x+1,y+h-2,w-2,1,FACE)

def clip(p,x,y,w,h):
    p.cr.save();p.cr.rectangle(x,y,w,h);p.cr.clip()

def move(index,key,count,page):
    if key=='Home':return 0
    if key=='End':return count-1
    return min(count-1,max(0,index+{'Up':-1,'Down':1,'Left':-1,'Right':1,'Page_Up':-page,'Page_Down':page}[key]))

NAV=('Left','Right','Up','Down','Home','End','Page_Up','Page_Down')

class DrivePopup(ChoicePopup):
    """Owner-drawn drive icons require the measured 16-pixel combo row."""
    def __init__(self,parent):
        super().__init__(parent,COMBO,[d.title for d in parent.drives],parent.drive,parent.change_drive)
        self.height=16*self.visible+2;self.area.set_size_request(self.width,self.height)
        x,y=parent.get_position()
        top=y+COMBO[1]+COMBO[3]
        if top+self.height>parent.get_screen().get_height()-28:top=max(0,y+COMBO[1]-self.height)
        self.move(max(0,x+COMBO[0]),top)
    def finish(self,value,*,restore_focus=True):
        if self.finished:return False
        owner=self.parent
        result=super().finish(value,restore_focus=restore_focus)
        if restore_focus and owner.get_mapped() and Gtk.grab_get_current() in (None,owner):
            owner.get_window().focus(Gdk.CURRENT_TIME)
        return result
    def cleanup(self,*args):
        if self.parent:
            self.parent.popup=None;self.parent.area.queue_draw()
        super().cleanup(*args)
    def draw(self,area,cr):
        if self.finished:return False
        p=Painter(cr,self.shell.font);p.fill(0,0,self.width,self.height,BLACK)
        gutter=16 if len(self.choices)>self.visible else 0
        for row in range(self.visible):
            index=self.scroll+row
            self.parent.draw_drive(p,1,1+16*row,self.width-2-gutter,index,index==self.value,True)
        if gutter:VerticalScrollbar.for_page(self.height-2,len(self.choices)-self.visible,self.visible).draw(p,self.width-17,1,self.scroll)
        return False
    def press(self,area,event):
        if self.finished:return True
        x,y=local_point(self,event)
        if not 0<=x<self.width or not 0<=y<self.height:return self.outside(event)
        if event.button!=1 or (len(self.choices)>self.visible and x>=self.width-17):return super().press(area,event)
        if 1<=y<self.height-1:self.finish(self.scroll+int((y-1)//16))
        return True
    def motion(self,area,event):
        if self.finished:return True
        if 1<=event.x<self.width-1-(16 if len(self.choices)>self.visible else 0) and 1<=event.y<self.height-1:
            self.value=self.scroll+int((event.y-1)//16);self.area.queue_draw()
        return True
    def key(self,window,event):
        name=Gdk.keyval_name(event.keyval)
        if self.finished:return True
        if name in ('Up','Down') and event.state&Gdk.ModifierType.MOD1_MASK:self.finish(self.value);return True
        if name and len(name)==1:
            index=next((i for i,d in enumerate(self.parent.drives) if d.letter==name.casefold()),None)
            if index is not None:
                self.value=index;self.scroll=max(0,min(index,len(self.choices)-self.visible));self.area.queue_draw()
            return True
        return super().key(window,event)

class AddFontsMenu(FontMenu):
    def __init__(self,owner,pointer):
        super().__init__(owner,[('Move','move',True,''),('Close','close',True,'','Alt+F4')],3,applet_system_menu.WIDTH,top=21)
        self.value=-1 if pointer else 0
        self.height=applet_system_menu.HEIGHT;self.area.set_size_request(self.width,self.height)
        self.hits=[(3,0),(20,1)]
    def draw(self,area,cr):
        applet_system_menu.draw(Painter(cr,self.shell.font),self.value)
        return False

class AddFonts(Gtk.Window):
    def __init__(self,owner,*,drives=None,start=None):
        super().__init__(title='Add Fonts')
        self.owner=owner;self.shell=owner.shell;self.assets=owner.assets;self.catalog=owner.catalog
        self.drives=drives or local_drives(self.shell)
        self.drive=next((i for i,d in enumerate(self.drives) if d.letter=='c'),0);self.target=self.drive
        self.locations={i:d.root for i,d in enumerate(self.drives)}
        root=self.locations[self.drive]
        self.locations[self.drive]=start or (self.catalog.home if self.catalog.home.is_relative_to(root) else root)
        self.icons=cairo.ImageSurface.create_from_png(str(self.assets/'fonts-add-icons.png'))
        self.checks=[cairo.ImageSurface.create_from_png(str(self.assets/f'accessibility-check-{state}.png')) for state in ('unchecked','checked')]
        self.dead=False;self.pending=None;self.menu_popup=None;self.operation=None;self.busy=False;self.popup=None;self.listing=None;self.drag=None
        self.active=True;self.pressed=None;self.focus='ok';self.copy=True;self.selection=set()
        self.cursor={'fonts':0,'folders':0};self.scroll=self.cursor.copy();self.anchor=0;self.search='';self.last=0
        self.set_transient_for(owner);self.set_destroy_with_parent(True);self.set_modal(True)
        self.set_decorated(False);self.set_resizable(False);self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        self.area=Gtk.DrawingArea();self.area.set_size_request(402,314);self.add(self.area)
        self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|Gdk.EventMask.POINTER_MOTION_MASK|Gdk.EventMask.SCROLL_MASK)
        for event,handler in [('draw',self.draw),('button-press-event',self.press),('button-release-event',self.release),('motion-notify-event',self.motion),('scroll-event',self.wheel)]:
            self.area.connect(event,handler)
        bind_reserved_shortcuts(self,self.key);self.connect('destroy',self.cleanup)
        self.connect('realize',lambda *_:self.get_window().set_cursor(self.shell.cursor_for('arrow')))
        self.connect('map-event',self.mapped)
        self.connect('focus-in-event',lambda *_:self.activate_caption(True))
        self.connect('focus-out-event',lambda *_:self.activate_caption(False))
        install_palette_filter(self,lambda:self.shell.display_preferences.palette)
        self.load(self.drive,self.locations[self.drive])
    def mapped(self,*args):
        self.get_window().focus(Gdk.CURRENT_TIME);return False
    def activate_caption(self,active):
        self.active=active;self.area.queue_draw()
        if not active:self.drag=None;self.pressed=None
        return False
    def cleanup(self,*args):
        self.dead=True
        if self.pending:self.pending.set()
        if getattr(self.owner,'add_fonts',None) is self:self.owner.add_fonts=None
    def load(self,index,path):
        self.target=index
        if self.pending:
            self.pending.set();self.queued=(index,path)
            return
        self.pending=cancel=Event();self.queued=None;self.area.queue_draw()
        drive=self.drives[index];scanner=self.catalog.scanner
        def work():
            try:listing=scan(drive,path,scanner,cancel.is_set);error=None
            except Exception as exc:
                listing=None;error=str(exc) if isinstance(exc,ValueError) else 'This folder could not be read. Check that the drive is available.'
            GLib.idle_add(self.loaded,cancel,index,listing,error)
        Thread(target=work,daemon=True).start()
    def loaded(self,cancel,index,listing,error):
        if self.dead or cancel is not self.pending:return False
        self.pending=None
        if self.queued:
            self.load(*self.queued)
            return False
        if error:
            self.target=self.drive;self.area.queue_draw()
            self.notice(error)
            if not self.dead and not self.listing and self.locations[index]!=self.drives[index].root:self.load(index,self.drives[index].root)
            return False
        self.drive=index;self.locations[index]=listing.directory;self.listing=listing
        self.selection.clear();self.cursor={'fonts':0,'folders':listing.current};self.anchor=0
        self.scroll={'fonts':0,'folders':max(0,listing.current-5)}
        if not listing.sources and self.focus in ('fonts','all'):self.focus='folders'
        self.area.queue_draw()
        if listing.errors:self.notice(self.describe(listing.errors,'could not be used'))
        return False
    def describe(self,errors,reason):
        header='One font file' if len(errors)==1 else f'{len(errors)} font files'
        lines=[f'{header} {reason}.']
        for name,message in errors[:3]:
            if self.shell.font.width(name)>185:
                tail=name[-12:];name=name[:24]
                while name and self.shell.font.width(name+'...'+tail)>185:name=name[:-1]
                name+='...'+tail
            lines.append(f'{name} - {message[:180]}')
        return '\n'.join(lines)
    def change_drive(self,index):
        if self.pending or index!=self.drive:self.load(index,self.locations[index])
        self.area.queue_draw()
    def notice(self,label,kind=Gtk.MessageType.WARNING):
        from win95lx.apps.dialogs import message_box
        message_box(self,'Add Fonts',label,kind)
    def order(self):
        return [k for k in ('fonts','folders','drives','ok','cancel','all','help','copy')
                if k not in ('fonts','all') or (self.listing and self.listing.sources)]
    def focus_to(self,key):
        if self.focus=='folders' and key!='folders' and self.listing:self.choose('folders',self.listing.current)
        self.focus=key;self.search='';self.area.queue_draw()
    def sprite(self,p,kind,x,y):
        clip(p,x,y,16,16);p.image(self.icons,x-16*GLYPHS.index(kind),y);p.cr.restore()
    def draw_drive(self,p,x,y,w,index,selected,popup):
        drive=self.drives[index]
        clip(p,x,y,w,16);p.fill(x,y,w,16,NAVY if selected else LIGHT)
        self.sprite(p,drive.kind,x+4,y)
        p.text(drive.title,x+24,y+1,LIGHT if selected else BLACK)
        if selected:
            outline(p,(x,y,w,16),YELLOW if popup else BLACK)
            if popup and drive.kind=='cd':p.fill(x+10,y,5,1,FACE)
        p.cr.restore()
    def rows(self,key):
        if not self.listing:return ()
        return self.listing.sources if key=='fonts' else self.listing.folders
    def bar(self,key):
        x,y,w,h,step=LISTS[key];page=(h-4)//step
        return VerticalScrollbar.for_page(h-4,max(0,len(self.rows(key))-page),page)
    def draw_list(self,p,key):
        x,y,w,h,step=LISTS[key];inset(p,x,y,w,h)
        bar=self.bar(key);rows=self.rows(key);first=self.scroll[key]
        x+=2;y+=2;w-=20;h-=4;clip(p,x,y,w,h)
        if key=='fonts' and not rows:p.text('No fonts found.',x+2,y,SHADOW)
        for i,row in enumerate(rows[first:first+(h+step-1)//step],first):
            yy=y+(i-first)*step;focused=self.focus==key and self.cursor[key]==i
            selected=i in self.selection if key=='fonts' else focused
            if selected:p.fill(x,yy,w,step,NAVY)
            if key=='folders':
                left=x+4+min(4*row.level,56)
                self.sprite(p,row.kind,left,yy+(row.kind=='open'))
                p.text(row.label,left+20,yy+1,LIGHT if selected else BLACK)
            else:p.text(row.label,x+2,yy,LIGHT if selected else BLACK)
            if focused:
                outline(p,(x,yy,w,step),YELLOW if selected else BLACK)
                if key=='fonts':
                    # DrawFocusRect also inverts glyph descenders on the last row.
                    clip(p,x,yy+step-1,w,1)
                    p.text(row.label,x+2,yy,BLACK if selected else LIGHT)
                    p.cr.restore()
        p.cr.restore()
        if bar.maximum:bar.draw(p,x+w,y,first,track='window')
        else:
            for offset,spans in ((0,(1,3,5,7)),(h-16,(7,5,3,1))):
                draw_scrollbar_face(p,x+w,y+offset,16,16)
                for shift,color in ((1,LIGHT),(0,SHADOW)):
                    for i,n in enumerate(spans):p.fill(x+w+(16-n)//2+shift,y+offset+6+i+shift,n,1,color)
    def draw(self,area,cr):
        p=Painter(cr,self.shell.font);p.window_frame(0,0,402,314);p.fill(401,0,1,1,BLACK);p.fill(0,313,1,1,BLACK)
        active=self.active or self.popup is not None or self.menu_popup is not None
        p.fill(3,3,396,18,NAVY if active else SHADOW);self.sprite(p,'caption',5,4)
        p.text('Add Fonts',23,5,LIGHT if active else FACE,True);p.caption_button('close',381,5)
        text(p,'List of &fonts:',12,32);text(p,'Fol&ders:',12,163);text(p,'Dri&ves:',161,181)
        if self.listing:
            path=self.listing.path_label
            if p.font.width(path)>138:
                tail=path[-32:]
                while tail and p.font.width(path[:3]+'...'+tail)>138:tail=tail[1:]
                path=path[:3]+'...'+tail
            p.text(path,12,180)
        if self.pending or self.busy:p.text('Installing fonts...' if self.busy else 'Searching for fonts...',161,163)
        for key in LISTS:self.draw_list(p,key)
        inset(p,*COMBO);self.draw_drive(p,164,201,116,self.drive,self.focus=='drives' and not self.popup,False)
        draw_scrollbar_face(p,281,200,16,18)
        for i,n in enumerate((7,5,3,1)):p.fill(281+(16-n)//2,207+i,n,1,BLACK)
        p.image(self.checks[self.copy],161,287);text(p,'&Copy fonts to Fonts folder',179,287)
        if self.focus=='copy':outline(p,(178,286,p.font.width('Copy fonts to Fonts folder')+2,16),BLACK)
        order=self.order()
        for key,(label,y) in BUTTONS.items():
            draw_command_button(p,label,(315,y,75,23),enabled=key in order,pressed=self.pressed==key,
                                default=key==(self.focus if self.focus in BUTTONS else 'ok'),focused=self.focus==key)
        return False
    def system_menu(self,pointer=False):
        if not self.menu_popup:self.menu_popup=AddFontsMenu(self,pointer)
    def action(self,action):
        if action==('cancel',):self.invoke('cancel')
    def command(self,action):
        if action=='close':self.invoke('cancel')
        if action=='move':
            pos=self.get_display().get_default_seat().get_pointer().get_position()
            self.operation=WindowOperation.begin('move',(*self.get_position(),402,314),(pos.x,pos.y))
    def invoke(self,action):
        if action=='cancel':
            if self.busy:self.show_installed()
            self.destroy();return
        if self.busy:return
        if action=='help':self.notice(HELP,Gtk.MessageType.INFO)
        elif action=='copy':self.copy=not self.copy
        elif action=='drives':
            if self.popup is None:self.popup=DrivePopup(self)
        elif action=='all' and self.rows('fonts'):
            self.selection=set(range(len(self.rows('fonts'))));self.focus_to('fonts')
        elif action=='folders' and self.listing:
            self.load(self.drive,self.rows('folders')[self.cursor['folders']].path)
        elif action=='ok' and not self.pending:
            if not self.selection:
                self.notice('Select one or more fonts to install.' if self.rows('fonts') else 'Choose a folder that contains supported font files.')
                return
            self.batch=[(i,self.rows('fonts')[i]) for i in sorted(self.selection)]
            self.installed=[];self.failures=[];self.busy=True;GLib.idle_add(self.install_next)
        self.area.queue_draw()
    def install_next(self):
        if self.dead:return False
        if self.batch:
            index,source=self.batch.pop(0)
            try:
                self.installed.extend(install_source(self.catalog,self.drives[self.drive],source,self.copy))
                self.selection.discard(index)
            except ERRORS as error:
                msg=str(error) if not isinstance(error,OSError) or isinstance(error,FileExistsError) else 'The file could not be installed. Check the source and folder permissions.'
                self.failures.append((source.path.name,msg))
            return True
        self.busy=False
        self.show_installed()
        if self.failures:
            self.notice(self.describe(self.failures,'could not be installed'))
            self.focus_to('fonts')
        else:self.destroy()
        return False
    def show_installed(self):
        if not self.installed or not self.owner.get_visible():return
        try:
            self.owner.refresh();keys={f.key for f in self.installed}
            indices={i for i,f in enumerate(self.owner.faces) if f.key in keys}
            if indices:self.owner.select(min(indices))
            self.owner.selection=indices
            self.owner.area.queue_draw()
        except ERRORS:
            self.owner.error(RuntimeError('The files were installed but Fonts could not refresh the list. Press F5 to try again.'))
    def choose(self,key,index,shift=False,toggle=False):
        if not 0<=index<len(self.rows(key)):return
        self.cursor[key]=index
        if key=='fonts':
            if shift:self.selection=set(range(min(index,self.anchor),max(index,self.anchor)+1))
            else:
                if toggle:self.selection.symmetric_difference_update({index})
                else:self.selection={index}
                self.anchor=index
        page=(LISTS[key][3]-4)//LISTS[key][4]
        self.scroll[key]=max(index-page+1,min(index,self.scroll[key]))
        self.area.queue_draw()
    def scroll_to(self,key,value):
        self.scroll[key]=max(0,min(value,self.bar(key).maximum));self.area.queue_draw()
    def key(self,window,event):
        name=Gdk.keyval_name(event.keyval) or ''
        alt=bool(event.state&Gdk.ModifierType.MOD1_MASK);shift=bool(event.state&Gdk.ModifierType.SHIFT_MASK)
        if self.operation:
            if name=='Escape':self.move(*self.operation.original[:2]);self.operation=None
            elif name in ('Return','KP_Enter'):self.operation=None
            elif name in ARROWS:
                screen=self.get_screen()
                self.move(*self.operation.step(*ARROWS[name],(screen.get_width(),screen.get_height()))[:2])
            return True
        if name=='Escape' or (alt and name=='F4'):
            self.invoke('cancel');return True
        if self.busy:return True
        if alt and name=='space':self.system_menu();return True
        if name in ('Tab','ISO_Left_Tab'):
            order=self.order();index=order.index(self.focus)
            self.focus_to(order[(index+(-1 if shift or name=='ISO_Left_Tab' else 1))%len(order)])
            return True
        if alt and name.casefold() in ('f','d','v','s','h','c'):
            action={'f':'fonts' if self.rows('fonts') else 'folders','d':'folders','v':'drives',
                    's':'all','h':'help','c':'copy'}[name.casefold()]
            if action in self.order():
                self.focus_to(action)
                if action in ('copy','all','help'):self.invoke(action)
            return True
        if name=='F1':self.invoke('help');return True
        if name=='F5':self.load(self.drive,self.locations[self.drive]);return True
        key=self.focus
        if name in ('Return','KP_Enter'):
            self.invoke(key if key in BUTTONS or key=='folders' else 'ok');return True
        if name=='space' and (key in BUTTONS or key=='copy'):self.invoke(key);return True
        if key=='drives':
            if name=='F4' or (alt and name in ('Up','Down')):self.invoke('drives')
            elif name in NAV:self.change_drive(move(self.target,name,len(self.drives),12))
            elif len(name)==1:
                for i,drive in enumerate(self.drives):
                    if drive.letter==name.casefold():self.change_drive(i);break
            return True
        if key in LISTS and self.rows(key):
            count=len(self.rows(key));current=self.cursor[key]
            if name in NAV:
                self.choose(key,move(current,name,count,(LISTS[key][3]-4)//LISTS[key][4]),shift);return True
            if name=='space':self.choose(key,current,shift);return True
            if not alt and len(name)==1:
                now=time.monotonic();self.search=(self.search if now-self.last<.9 else '')+name.casefold();self.last=now
                for term in (self.search,name.casefold()):
                    index=next((j for j in range(count) if self.rows(key)[j].label.casefold().startswith(term)),None)
                    if index is not None:self.choose(key,index);break
                return True
        return False
    def hit(self,x,y):
        if inside((381,5,16,14),x,y):return 'close'
        if inside((161,284,195,20),x,y):return 'copy'
        if inside(COMBO,x,y):return 'drives'
        for key,(_,top) in BUTTONS.items():
            if inside((315,top,75,23),x,y):return key
        for key,rect in LISTS.items():
            if inside(rect,x,y):return key
        if 3<=y<21:return 'caption'
    def press(self,area,event):
        if self.operation:self.operation=None;return True
        if (event.button==3 and event.y<21) or (event.button==1 and inside((4,4,18,16),event.x,event.y)):
            if not self.busy:self.system_menu(pointer=True)
            return True
        if event.button!=1:return False
        key=self.hit(event.x,event.y)
        if self.busy and key not in ('cancel','close'):return True
        if key=='caption':
            self.drag=('caption',event.x,event.y);return True
        if key=='close':self.pressed=key;return True
        if key not in self.order():return True
        self.focus_to(key)
        if key in LISTS:
            x,y,w,h,step=LISTS[key];local=event.y-y-2
            if event.x>=x+w-18:
                bar=self.bar(key);offset=self.scroll[key];top=bar.thumb_top(offset)
                if not bar.maximum:return True
                if top<=local<top+bar.thumb:self.drag=(key,local-top)
                else:
                    page=(h-4)//step
                    delta=-1 if local<16 else 1 if local>=bar.height-16 else -page if local<top else page
                    self.scroll_to(key,offset+delta)
            elif 0<=local<h-4:
                index=self.scroll[key]+int(local//step)
                if index>=len(self.rows(key)):return True
                if event.type==Gdk.EventType._2BUTTON_PRESS:
                    self.invoke('folders' if key=='folders' else 'ok')
                else:self.choose(key,index,bool(event.state&Gdk.ModifierType.SHIFT_MASK),bool(event.state&Gdk.ModifierType.CONTROL_MASK))
        elif key=='drives':self.invoke(key)
        else:self.pressed=key
        self.area.queue_draw();return True
    def motion(self,area,event):
        if self.operation:
            screen=self.get_screen()
            self.move(*self.operation.motion(event.x_root,event.y_root,(screen.get_width(),screen.get_height()))[:2])
        elif self.drag:
            key=self.drag[0]
            if key=='caption':
                x=int(event.x_root-self.drag[1]);y=int(event.y_root-self.drag[2]);screen=self.get_screen()
                self.move(*fit_bounds((x,y,402,314),(screen.get_width(),screen.get_height()))[:2])
            else:self.scroll_to(key,self.bar(key).value_at(event.y-LISTS[key][1]-2-self.drag[1]))
        else:
            key=self.hit(event.x,event.y)
            tip='Choose a folder containing supported fonts first.' if key in ('fonts','all') and not self.rows('fonts') else None
            if key=='copy':tip='Clear this box to link to the original file. It must stay available.'
            if self.area.get_tooltip_text()!=tip:self.area.set_tooltip_text(tip)
        return True
    def release(self,area,event):
        key=self.pressed;self.pressed=None;self.drag=None
        if event.button==1 and key and self.hit(event.x,event.y)==key:self.invoke('cancel' if key=='close' else key)
        if not self.dead:self.area.queue_draw()
        return True
    def wheel(self,area,event):
        key=self.hit(event.x,event.y)
        if key in LISTS:self.scroll_to(key,self.scroll[key]+(3 if event.direction==Gdk.ScrollDirection.DOWN else -3))
        return True
