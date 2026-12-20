"""Read-only Plus desktop theme resources. The checkboxes govern Apply, not this viewer."""
from dataclasses import dataclass
import json
from pathlib import Path
import shutil
import struct
import cairo
from gi.repository import Gtk, Gdk, GLib, GdkPixbuf
from win95lx.apps.property_sheet import PropertySheet
from win95lx.control_panel.theme_appearance import appearance
from win95lx.assets.qualified_palette import stock_system_palette
from win95lx.apps.reserved_shortcuts import bind
from win95lx.control_panel.sound_preferences import BUILTINS, sound_path, wave_details
from win95lx.control_panel.theme_icons import ROLES
from win95lx.shell.command_button import draw_command_button, outline
from win95lx.shell.scrollbar import VerticalScrollbar
from win95lx.shell.text_entry import ClassicEdit
from win95lx.shell.widgets import Painter
from win95lx.sound import SoundPlayer

POINTERS = (
    ('Normal select','arrow','arrow'), ('Help select','help','help'),
    ('Working in background','busy','appstarting'), ('Busy','wait','wait'),
    ('Precision select','cross','crosshair'), ('Text select','beam','ibeam'),
    ('Handwriting','pen','nwpen'), ('Unavailable','no','no'),
    ('Vertical resize','size4','sizens'), ('Horizontal resize','size3','sizewe'),
    ('Diagonal resize 1','size2','sizenwse'), ('Diagonal resize 2','size1','sizenesw'),
    ('Move','move','sizeall'), ('Alternate select','up','uparrow'))
SOUNDS = (
    ('Asterisk','SystemAsterisk'), ('Close program','Close'), ('Critical stop','SystemHand'),
    ('Default beep','SystemDefault'), ('Default sound','.Default'), ('Empty Recycle Bin','EmptyRecycleBin'),
    ('Exclamation','SystemExclamation'), ('Exit Windows','SystemExit'), ('Maximize','Maximize'),
    ('Menu command','MenuCommand'), ('Menu popup','MenuPopup'), ('Minimize','Minimize'),
    ('Open program','Open'), ('Program error','AppGPFault'), ('Question','SystemQuestion'),
    ('Restore down','RestoreDown'), ('Restore up','RestoreUp'), ('Ring in','RingIn'),
    ('Ring out','RingOut'), ('Start Windows','SystemStart'))
VISUALS = (
    ('Wallpaper bitmap','wallpaper'), ('My Computer icon','computer'),
    ('Network Neighborhood icon','network'), ('Recycle Bin full icon','recycle-full'),
    ('Recycle Bin empty icon','recycle-empty'), ('Screen saver','screensaver'))
TABS = (('Pointers',11,50), ('Sounds',61,48), ('Visuals',109,45))
CLOSE=(179,367,75,23)
CANCEL=(260,367,75,23)
PLAY=(112,285,23,21)
EDIT=(24,235,296,23)
CROSS=(323,5,16,14)
HELP=(305,5,16,14)


@dataclass(frozen=True)
class Row:
    label: str
    filename: str = ''
    path: Path | None = None
    scheme: str = ''
    role: str = ''
    icon: object = None
    reason: str = ''
    field_override: str | None = None

    @property
    def field(self):
        if self.field_override is not None:return self.field_override
        value=self.filename
        # Only hide a real extension. Icon-library indices are part of the name.
        if value.lower().endswith(('.ani','.cur','.bmp','.jpg','.jpeg','.png','.wav','.scr','.ico')):
            return value.rsplit('.',1)[0]
        return value


def playback_available():
    return any(shutil.which(name)for name in ('pw-play','paplay','aplay'))


def load_json(file):
    with file.open(encoding='utf-8') as stream:
        return json.load(stream)


def current_icon_resource_name(pair,assets,factories,current_names):
    """An original label needs a complete, unambiguous installed asset pair.

    The destination desktop role and pending theme are not the resource origin.
    External files, mixed-size pairs and unknown/ambiguous provenance retain
    their actual filename. This runs at model preparation, never during paint.
    """
    if not isinstance(pair,dict)or not isinstance(current_names,dict):return None
    paths={size:Path(pair[size])for size in ('large','small')if isinstance(pair.get(size),str)}
    if len(paths)!=2 or any(path.parent!=assets for path in paths.values()):return None
    labels=set()
    for theme,definition in factories.items():
        names=current_names.get(theme,{})
        if not isinstance(names,dict):continue
        for origin,original in definition.get('icons',{}).items():
            if all(original.get(size)==path.name for size,path in paths.items()):
                label=names.get(origin)
                if isinstance(label,dict)and all(isinstance(label.get(key),str)and label[key]for key in ('filename','field')):
                    labels.add((label['filename'],label['field']))
    return dict(zip(('filename','field'),next(iter(labels))))if len(labels)==1 else None


def build_previews(parent):
    controller=parent.controller
    shell=parent.shell
    library=shell.pointer_library
    assets=parent.assets
    pending=controller.pending
    title=parent.display_name(pending.name) if pending else 'Current Windows settings'
    # A named theme is an inventory of its own resources, even if unchecked.
    # Absent assignments are not silently replaced with the current theme.
    if pending:
        data=controller.themes[pending.name]
    else:
        data={k:p.export_current() for k,p in controller.providers.items()
              if k in ('pointers','sounds','icons','wallpaper','screensaver')}
    metadata=load_json(assets/'theme-previews.json')
    factories=load_json(assets/'themes-library.json')['themes']
    factory=factories.get(title,{})
    names=metadata['names'].get(title,{}) if pending else {}
    def resource(label,filename,path=None,**extra):
        if path is not None:
            try:
                if not path.is_file():raise OSError()
            except OSError:
                return Row(label,filename,reason='The referenced file is unavailable.')
        return Row(label,filename,path,**extra)

    pointers=data.get('pointers',{})
    if isinstance(pointers,str):pointers={'scheme':pointers}
    scheme=pointers.get('scheme','')
    rows=[]
    for label,role,key in POINTERS:
        override=pointers.get('overrides',{}).get(role)
        if override:
            row=resource(label,str(override),Path(override))
        elif scheme in library.names and role in library.data['schemes'][scheme]:
            desc=library.definition(scheme,role)
            filename=(names.get('pointer:'+key) if scheme==factory.get('pointers') else None) or desc.get('source','')
            row=resource(label,filename,assets/library.frame(scheme,role)['file'],scheme=scheme,role=role)
        else:row=Row(label,reason='This pointer is not available.' if scheme else '')
        rows.append(row)
    sounds=data.get('sounds',{})
    if isinstance(sounds,str):
        schemes=load_json(assets/'sound-library.json')['schemes']
        events=schemes.get(sounds,BUILTINS.get(sounds,{}))
    else:events=sounds.get('events',{})
    audio=[]
    for label,key in SOUNDS:
        value=events.get(key)
        if not value:
            audio.append(Row(label))
            continue
        alias=names.get('sound:'+key.lower()) if sounds==factory.get('sounds') else None
        audio.append(resource(label,alias or str(value),sound_path(value,assets)))
    visuals=[]
    for label,key in VISUALS:
        if key=='wallpaper':
            value=data.get(key,{}).get('file')
            stock=factory.get(key,{})
            match=value and Path(value).name in (stock.get('file'),(stock.get('native_256')or{}).get('file')) and Path(value).parent==assets
            alias=names.get(key) if match else None
            item=resource(label,alias or str(value),Path(value)) if value else Row(label)
        elif key=='screensaver':
            value=data.get(key,{}).get('saver')
            if value:
                catalog=load_json(assets/'screensavers/catalog.json')['presentations']
                record=catalog.get(value)
                if record:
                    path=assets/'screensavers'/record['directory']/record['executable']
                    alias=names.get(key) if value==factory.get(key,{}).get('saver') else None
                    item=resource(label,alias or path.name,path)
                else:item=Row(label,value,reason='This screen saver has no installed program file.')
            else:item=Row(label)
        else:
            file=data.get('icons',{}).get(key,{}).get('large')
            if file:
                path=Path(file)
                alias=names.get(key) if path.parent==assets and path.name==factory.get('icons',{}).get(key,{}).get('large') else None
                current=None
                if not pending:
                    current=current_icon_resource_name(data['icons'][key],assets,factories,metadata.get('current_names',{}))
                    if current:alias=current['filename']
                item=resource(label,alias or file,path,role=key,field_override=current['field']if current else None)
            elif not pending and shell.images.get(ROLES[key]) is not None:
                item=Row(label,'',icon=shell.images[ROLES[key]],role=key)
            else:item=Row(label)
        visuals.append(item)
    return 'Preview '+title,(tuple(rows),tuple(audio),tuple(visuals)),metadata['art']


def sound_picture(path):
    """Read bounded RIFF DISP/CF_DIB picture data without decoding audio."""
    with path.open('rb') as stream:
        head=stream.read(12)
        if len(head)!=12 or head[:4]!=b'RIFF' or head[8:]!=b'WAVE':return None
        end=8+struct.unpack_from('<I',head,4)[0]
        for _ in range(256):
            if stream.tell()+8>end:return None
            raw=stream.read(8)
            if len(raw)<8:return None
            kind,size=struct.unpack('<4sI',raw)
            if stream.tell()+size>end:return None
            if kind!=b'DISP':
                stream.seek(size+(size&1),1)
                continue
            if size!=2092:return None
            block=stream.read(size)
            if len(block)!=size or struct.unpack_from('<IIiiHHI',block)!=(8,40,32,32,1,8,0):return None
            surface=cairo.ImageSurface(cairo.FORMAT_RGB24,32,32)
            raw=surface.get_data()
            for y in range(32):
                for x in range(32):
                    off=44+4*block[1068+(31-y)*32+x]
                    p=4*(y*32+x)
                    raw[p:p+4]=block[off:off+4]
            surface.mark_dirty()
            return surface


def cursor_surface(path,palette):
    surface=cairo.ImageSurface.create_from_png(str(path))
    if palette!=1:return surface
    # DIB cursor entries are selected into the stock system palette in
    # the qualified 8-bit profile. Preserve transparency and source AND mask.
    ctx=stock_system_palette()
    surface.flush()
    pixels=memoryview(surface.get_data()).cast('I')
    colors={}
    for index,word in enumerate(pixels):
        if not word>>24:continue
        if word not in colors:
            r,g,b=ctx.physical_solid(((word>>16)&255,(word>>8)&255,word&255),'palette-rgb')
            colors[word]=(word&0xff000000)|(r<<16)|(g<<8)|b
        pixels[index]=colors[word]
    surface.mark_dirty()
    return surface


def open_previews(parent):
    live=getattr(parent,'previews_window',None)
    if live is None:
        model=build_previews(parent)
        live=ThemePreviews(parent,model)
        parent.previews_window=live
        parent.focus_action=('previews',)
        live.show_all()
    live.present()
    return live


class ThemePreviews(Gtk.Window):
    """The native fixed-size, owner-modal resource browser."""
    contains=staticmethod(PropertySheet.contains)
    size=(344,400)
    def __init__(self,parent,model,player=None):
        title,self.pages,self.art=model
        super().__init__(title=title)
        self.owner=parent
        self.shell=parent.shell
        self.assets=parent.assets
        self.set_transient_for(parent)
        self.set_destroy_with_parent(True)
        self.set_modal(True)
        self.set_resizable(False)
        self.set_decorated(False)
        self.area=Gtk.DrawingArea()
        self.area.set_size_request(*self.size)
        self.add(self.area)
        self.player=player or SoundPlayer()
        self.can_play=playback_available()
        self.focus='list'
        self.tab=0
        self.selection=[0]*3
        self.scroll=[0]*3
        self.pressed=self.drag=None
        self.close_space_armed=False
        self.live=True
        self.caret=True
        self.preview_timer=self.play_timer=self.caret_timer=0
        self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|
                             Gdk.EventMask.POINTER_MOTION_MASK|Gdk.EventMask.SCROLL_MASK)
        for event,callback in (('draw',self.draw),('button-press-event',self.press),
                               ('button-release-event',self.release),('motion-notify-event',self.motion),
                               ('scroll-event',self.wheel)):
            self.area.connect(event,callback)
        self.area.set_has_tooltip(True)
        self.area.connect('query-tooltip',self.tooltip)
        self.connect('destroy',self.dispose)
        self.connect('map-event',self.mapped)
        self.connect('focus-in-event',self.active)
        self.connect('focus-out-event',self.active)
        bind(self,self.key)
        self.connect('key-release-event',self.key_release)
        self.watch_appearance()
        self.move_to_owner()
        self.refresh()

    def move_to_owner(self):
        from win95lx.shell.window_bounds import fit_bounds
        x,y=self.owner.get_position()
        screen=self.get_screen()
        x,y,_,_=fit_bounds((x+16,y+16,*self.size),(screen.get_width(),screen.get_height()))
        self.move(x,y)

    def mapped(self,*_):
        self.move_to_owner()
        self.get_window().focus(Gdk.CURRENT_TIME)
        return False

    def active(self,_widget,event):
        if not event.in_:self.close_space_armed=False
        self.area.queue_draw()
        return False

    def watch_appearance(self):
        if getattr(self,'appearance_redraw',None) is None:
            self.appearance_redraw=self.redraw_appearance
            appearance.listeners.append(self.appearance_redraw)

    def redraw_appearance(self):
        if self.live:self.area.queue_draw()

    def unwatch_appearance(self):
        callback=getattr(self,'appearance_redraw',None)
        if callback is not None and callback in appearance.listeners:
            appearance.listeners.remove(callback)
        self.appearance_redraw=None

    def dispose(self,*_):
        self.unwatch_appearance()
        self.close_space_armed=False
        self.live=False
        self.stop()
        if self.caret_timer:GLib.source_remove(self.caret_timer)
        owner=self.owner
        if getattr(owner,'previews_window',None) is self:
            owner.previews_window=None
            if owner.get_mapped() and not owner.in_destruction():
                owner.focus_action=('previews',)
                owner.get_window().focus(Gdk.CURRENT_TIME)
                owner.area.queue_draw()

    def stop(self):
        for source in (self.preview_timer,self.play_timer):
            if source:GLib.source_remove(source)
        self.preview_timer=self.play_timer=0
        try:self.player.stop()
        except OSError:pass  # The child process may have exited between poll and terminate.

    @property
    def row(self):return self.pages[self.tab][self.selection[self.tab]]

    @property
    def play_reason(self):
        if self.tab!=1:return ''
        if self.issue:return self.issue
        if not self.row.path:return 'No sound is assigned to this event.'
        if not self.can_play:return 'No sound playback program is installed.'
        return ''

    def tooltip(self,widget,x,y,keyboard,tip):
        if self.contains(CANCEL,x,y):text='Close this read-only preview with Close.'
        elif self.tab==1 and self.contains(PLAY,x,y):text=self.play_reason or 'Play sound'
        else:text=self.issue or self.row.filename
        if not text:return False
        tip.set_text(text)
        return True

    def refresh(self):
        self.stop()
        self.image=None
        self.frames={}
        self.invert=()
        self.issue=self.row.reason
        self.edit=ClassicEdit(self.row.field,read_only=True,limit=30000)
        self.edit.select_all()
        self.text_first=0
        try:
            if self.row.icon is not None:self.image=self.row.icon
            elif self.row.path:
                if self.tab==0:
                    if self.row.scheme:
                        library=self.shell.pointer_library
                        desc=library.definition(self.row.scheme,self.row.role)
                        self.frames={frame['file']:cursor_surface(self.assets/frame['file'],self.shell.display_preferences.palette) for frame in desc['frames']}
                        self.epoch=GLib.get_monotonic_time()
                        self.animate()
                        if len(desc['sequence'])>1:self.preview_timer=GLib.timeout_add(max(16,min(50,int(min(desc['durations_ms'])))),self.animate)
                    else:
                        pix=GdkPixbuf.Pixbuf.new_from_file_at_scale(str(self.row.path),32,32,True)
                        self.image=Gdk.cairo_surface_create_from_pixbuf(pix,1,None)
                elif self.tab==1:
                    wave_details(self.row.path)
                    self.image=sound_picture(self.row.path)
                elif self.row.role:
                    path=self.row.path
                    if self.shell.display_preferences.palette==1 and path.parent==self.assets and path.name.endswith('-32-8.png'):
                        small=path.with_name(path.name[:-5]+'4.png')
                        if small.is_file():path=small
                    self.image=cairo.ImageSurface.create_from_png(str(path))
        except (OSError,ValueError,KeyError,GLib.Error,cairo.Error):
            self.issue='The selected file could not be previewed.'
        reason=self.play_reason
        self.area.get_accessible().set_name(self.row.label+' '+(self.issue or self.row.filename))
        self.area.get_accessible().set_description((reason+' ' if reason else '')+'Read-only preview. Close returns to Desktop Themes. Cancel is unavailable.')
        self.area.queue_draw()

    def animate(self):
        frame=self.shell.pointer_library.frame(self.row.scheme,self.row.role,(GLib.get_monotonic_time()-self.epoch)//1000)
        image=self.frames[frame['file']]
        if self.image is not image:
            self.image=image
            self.invert=frame.get('invert',())
            self.area.queue_draw_area(24,285,78,62)
        return True

    def play(self):
        if self.tab!=1 or self.play_reason:return
        if self.player.playing:
            if self.play_timer:GLib.source_remove(self.play_timer)
            self.play_timer=0
            self.player.stop()
            self.area.queue_draw()
            return
        try:
            process=self.player.play(self.row.path)
        except (ValueError,RuntimeError,OSError) as error:
            self.error(error)
            return
        def poll():
            status=process.poll()
            if status is None:return True
            self.play_timer=0
            if status:self.error('This sound could not be played.')
            self.area.queue_draw()
            return False
        if self.play_timer:GLib.source_remove(self.play_timer)
        self.play_timer=GLib.timeout_add(100,poll)
        self.area.queue_draw()

    def error(self,error):
        from win95lx.apps.dialogs import message_box
        message_box(self,self.get_title(),str(error),Gtk.MessageType.ERROR)

    def set_focus_item(self,name):
        if name!='close':self.close_space_armed=False
        self.focus=name
        self.caret=True
        if self.caret_timer:
            GLib.source_remove(self.caret_timer)
            self.caret_timer=0
        if name=='edit':
            def blink():
                self.caret=not self.caret
                self.area.queue_draw()
                return True
            self.caret_timer=GLib.timeout_add(530,blink)
        self.area.queue_draw()

    def page(self,tab,by_tab=False):
        self.tab=tab%3
        self.set_focus_item('tabs' if by_tab else 'list')
        self.refresh()

    def choose(self,index):
        index=max(0,min(index,len(self.pages[self.tab])-1))
        self.selection[self.tab]=index
        self.scroll[self.tab]=max(0,min(index,max(self.scroll[self.tab],index-6)))
        self.refresh()

    def order(self):
        return ['list','edit']+(['play'] if self.tab==1 and not self.play_reason else [])+['close','tabs']

    def key(self,widget,event):
        name=Gdk.keyval_name(event.keyval) or ''
        ctrl=bool(event.state&Gdk.ModifierType.CONTROL_MASK)
        shift=bool(event.state&Gdk.ModifierType.SHIFT_MASK)
        alt=bool(event.state&Gdk.ModifierType.MOD1_MASK)
        if name in ('Tab','ISO_Left_Tab'):
            step=-1 if shift or name=='ISO_Left_Tab' else 1
            if ctrl:self.page(self.tab+step)
            else:
                order=self.order()
                self.set_focus_item(order[(order.index(self.focus)+step)%len(order)])
        elif name=='Escape':
            self.close_space_armed=False
            return True
        elif alt and name.lower()==('m','s','v')[self.tab]:self.set_focus_item('list')
        elif name=='space' and self.focus=='close':
            # Native command buttons activate Space on release, not key-down.
            if not ctrl and not alt:self.close_space_armed=True
            self.area.queue_draw()
        elif name in ('Return','KP_Enter') or name=='space' and self.focus=='play':
            if self.focus=='play':self.play()
            else:self.destroy()
        elif self.focus=='tabs' and name in ('Left','Right','Home','End'):
            self.page({'Left':self.tab-1,'Right':self.tab+1,'Home':0,'End':2}[name],True)
        elif self.focus=='edit':
            if self.edit.clipboard_command(name,ctrl,shift)=='copy':
                self.edit.copy(lambda text:Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(text,-1))
            else:self.edit.key(name,ctrl=ctrl,shift=shift)
            self.set_focus_item('edit')
        elif self.focus=='list':
            value=self.selection[self.tab]
            rows=self.pages[self.tab]
            targets={'Down':value+1,'Up':value-1,'Home':0,'End':len(rows)-1,'Page_Down':value+7,'Page_Up':value-7}
            if name in targets:self.choose(targets[name])
            elif len(name)==1 and not ctrl and not alt:
                for i in range(1,len(rows)+1):
                    select=(value+i)%len(rows)
                    if rows[select].label.casefold().startswith(name.casefold()):
                        self.choose(select)
                        break
        return True

    def key_release(self,widget,event):
        if Gdk.keyval_name(event.keyval)!='space':return False
        armed=self.close_space_armed
        self.close_space_armed=False
        self.area.queue_draw()
        if armed and self.live and self.focus=='close':self.destroy()
        return armed

    def bar(self):
        return VerticalScrollbar.for_page(126,len(self.pages[self.tab])-7,7)

    def shift(self,value):
        self.scroll[self.tab]=max(0,min(value,len(self.pages[self.tab])-7))
        self.area.queue_draw()

    def wheel(self,area,event):
        if event.direction in (Gdk.ScrollDirection.UP,Gdk.ScrollDirection.DOWN):
            self.shift(self.scroll[self.tab]+(-3 if event.direction==Gdk.ScrollDirection.UP else 3))
        return True

    def point(self,x,y):
        for name,rect in (('close',CLOSE),('cross',CROSS),('help',HELP),('edit',EDIT)):
            if self.contains(rect,x,y):return name
        if self.tab==1 and not self.play_reason and self.contains(PLAY,x,y):return 'play'
        if self.contains((3,3,338,18),x,y):return 'caption'
        for i,(_,start,width) in enumerate(TABS):
            if self.contains((start,29,width,20),x,y):return i
        if self.contains((26,81,296 if not self.tab else 292,126),x,y):
            if self.tab<2 and x>=(306 if self.tab==0 else 302):return 'bar'
            return 'list'
        return None

    def cursor_from_x(self,x):
        font=self.shell.font
        i=self.text_first
        left=27
        while i<len(self.edit.text):
            w=font.width(self.edit.text[i])
            if x<=left+w/2:break
            left+=w
            i+=1
        return i

    def press(self,area,event):
        if event.button!=1:return False
        self.close_space_armed=False
        target=self.point(event.x,event.y)
        if isinstance(target,int):self.page(target,True)
        elif target=='caption':self.begin_move_drag(1,int(event.x_root),int(event.y_root),event.time)
        elif target=='list':
            self.set_focus_item('list')
            n=self.scroll[self.tab]+int((event.y-81)//16)
            if n<len(self.pages[self.tab]):
                self.choose(n)
                self.drag='list'
        elif target=='bar':
            bar=self.bar()
            value=self.scroll[self.tab]
            top=bar.thumb_top(value)
            y=event.y-81
            if top<=y<top+bar.thumb:self.drag=('thumb',y-top)
            else:self.shift(value+(-1 if y<16 else 1 if y>=110 else -7 if y<top else 7))
        elif target=='edit':
            self.set_focus_item('edit')
            i=self.cursor_from_x(event.x)
            self.edit.cursor=i
            if not event.state&Gdk.ModifierType.SHIFT_MASK:self.edit.anchor=i
            self.drag='edit'
        elif target:
            if target in ('close','play'):self.set_focus_item(target)
            self.pressed=target
            self.inside=True
        self.area.queue_draw()
        return True

    def motion(self,area,event):
        if self.drag=='edit':self.edit.cursor=self.cursor_from_x(event.x)
        elif self.drag=='list':
            idx=self.scroll[self.tab]+int((event.y-81)//16)
            if idx!=self.selection[self.tab]:self.choose(idx)
        elif self.drag:self.shift(self.bar().value_at(event.y-81-self.drag[1]))
        elif self.pressed:self.inside=self.point(event.x,event.y)==self.pressed
        else:return False
        self.area.queue_draw()
        return True

    def release(self,area,event):
        if event.button!=1:return False
        action=self.pressed
        self.drag=self.pressed=None
        self.area.queue_draw()
        if action and self.point(event.x,event.y)==action:
            if action in ('close','cross'):self.destroy()
            elif action=='play':self.play()
            elif action=='help':
                from win95lx.apps.dialogs import message_box
                message_box(self,self.get_title(),'Select a pointer, sound event or visual element to preview its file. Close returns to Desktop Themes.',Gtk.MessageType.INFO)
        return True

    def held(self,target):
        return (target=='close' and self.close_space_armed) or self.pressed==target and self.inside

    def draw_close(self,p):
        state=draw_command_button(p,'Close',CLOSE,default=True,
                                  focused=self.focus=='close',pressed=self.held('close'))
        # This Plus preview uses the measured alternating focus border. Keep
        # its exception scoped until other command-button consumers are gated.
        if state.focus_rect:
            x,y,w,h=state.focus_rect
            for py in range(y,y+h):
                for px in range(x,x+w):
                    if (px in (x,x+w-1) or py in (y,y+h-1)) and (px+py)%2==0:
                        p.fill(px,py,1,1,'ButtonFace')

    def draw_tabs(self,p):
        p.bevel(9,49,326,312)
        for i in [j for j in range(3) if j!=self.tab]+[self.tab]:
            label,x,w=TABS[i]
            selected=i==self.tab
            y=29 if selected else 31
            if selected:x-=2;w+=4
            p.fill(x+1,y+1,w-2,48-y+selected,'ButtonFace')
            p.fill(x+2,y,w-4,1,'ButtonHilight')
            p.fill(x+1,y+1,1,1,'ButtonHilight')
            p.fill(x,y+2,1,49-y-2+selected,'ButtonHilight')
            p.fill(x+w-2,y+1,1,1,'ButtonDkShadow')
            p.fill(x+w-1,y+2,1,49-y-2+selected,'ButtonDkShadow')
            p.fill(x+w-2,y+2,1,49-y-2+selected,'ButtonShadow')
            p.text(label,x+(w-p.font.width(label))//2,32 if selected else 34,'ButtonText')
            if selected and self.focus=='tabs':outline(p,(x+3,y+3,w-6,16),'ButtonText')

    def draw_rows(self,p):
        width=300 if self.tab==0 else 296
        p.bevel(24,79,width,130,True)
        outline(p,(25,80,width-2,128),'ButtonDkShadow')
        p.fill(25,207,width-2,1,'ButtonLight')
        p.fill(24+width-2,80,1,128,'ButtonLight')
        p.fill(26,81,width-4,126,'Window')
        if self.tab<2:
            bar=self.bar()
            x=24+width-18
            bar.draw(p,x,81,self.scroll[self.tab],track='window')
            if self.tab==1:
                # Track starts on a screen-anchored dither phase in this list.
                from win95lx.shell.scrollbar import draw_track
                thumb=81+bar.thumb_top(self.scroll[self.tab])
                for y,h in ((97,thumb-97),(thumb+bar.thumb,191-thumb-bar.thumb)):
                    if h>0:
                        p.cr.save();p.cr.rectangle(x,y,16,h);p.cr.clip()
                        start=y-(y%2)
                        draw_track(p,x,start,16,h+1)
                        p.cr.restore()
        body=width-4-(16 if self.tab<2 else 0)
        p.cr.save();p.cr.rectangle(26,81,body,126);p.cr.clip()
        for j,row in enumerate(self.pages[self.tab]):
            y=81+16*(j-self.scroll[self.tab])
            if y<81 or y>=207:continue
            selected=j==self.selection[self.tab]
            color='HilightText' if selected else 'WindowText'
            if selected:
                p.fill(26,y,body,16,'Hilight')
                if self.focus=='list':
                    # Native Plus Visuals uses a solid black frame, including
                    # when competing black system-color roles are changed.
                    outline(p,(26,y,body,16),(0,0,0) if self.tab==2 else 'WindowText')
                    if self.tab==1:
                        for x in range(26,26+body,2):
                            p.fill(x,y,1,1,(255,255,0));p.fill(x+1,y+15,1,1,(255,255,0))
                        for offset in range(2,16,2):
                            p.fill(26,y+offset,1,1,(255,255,0));p.fill(25+body,y+offset-1,1,1,(255,255,0))
            if row.reason:
                for dx,dy in self.art['2']:p.fill(27+dx,y+3+dy,1,1,color)
            elif row.path or row.icon is not None:
                for x,dy in enumerate((2,3,4,3,2,1,0)):p.fill(28+x,y+4+dy,1,3,color)
            p.text(row.label,48,y+1,color)
        p.cr.restore()

    def draw_edit(self,p):
        p.bevel(*EDIT,True)
        outline(p,(25,236,294,21),'ButtonDkShadow')
        p.fill(25,256,294,1,'ButtonLight')
        p.fill(318,236,1,21,'ButtonLight')
        e=self.edit
        left,right=e.selection
        index=min(self.text_first,e.cursor)
        while index<e.cursor and p.font.width(e.text[index:e.cursor])>EDIT[2]-6:index+=1
        self.text_first=index
        text=e.text[index:]
        p.cr.save();p.cr.rectangle(27,238,EDIT[2]-6,13);p.cr.clip()
        p.text(text,27,238,'WindowText')
        if self.focus=='edit':
            if left!=right:
                x=27+p.font.width(text[:max(0,left-index)])
                part=e.text[max(index,left):right]
                p.fill(x,238,p.font.width(part),13,'Hilight')
                p.text(part,x,238,'HilightText')
            if self.caret:p.fill(27+p.font.width(text[:e.cursor-index]),238,1,13,'ButtonShadow')
        p.cr.restore()

    def draw(self,area,cr):
        p=Painter(cr,self.shell.font)
        p.window_frame(0,0,*self.size)
        p.fill(343,0,1,1,'ButtonDkShadow')
        p.fill(0,399,1,1,'ButtonDkShadow')
        active=self.is_active()
        p.fill(3,3,338,18,'ActiveTitle' if active else 'InactiveTitle')
        cr.save();cr.rectangle(5,3,296,18);cr.clip()
        p.text(self.get_title(),5,5,'TitleText' if active else 'InactiveTitleText',bold=True)
        cr.restore()
        for name,(x,y,w,h) in (('cross',CROSS),('help',HELP)):
            p.bevel(x,y,w,h,self.held(name))
            offset=int(self.held(name))
            if name=='cross':
                for n,dx in enumerate((0,1,2,3,2,1,0)):
                    for col in (4+dx,10-dx):p.fill(x+col+offset,y+3+n+offset,2,1,'ButtonText')
            else:
                for j,starts in enumerate(((6,8),(5,9),(5,9),(8,),(7,),(7,),(),(7,),(7,))):
                    for start in starts:p.fill(x+start+offset,y+2+j+offset,2,1,'ButtonText')
        self.draw_tabs(p)
        p.menu_text(('Mouse pointer type:','Sound event:','Visual element:')[self.tab],24,62,'WindowText',0)
        p.text('File Name:',24,220,'WindowText')
        p.text(('Preview:','Icon:','Picture:')[self.tab],24,269,'WindowText')
        self.draw_rows(p)
        self.draw_edit(p)
        p.bevel(24,285,78,62,True)
        if self.image is not None:
            if self.tab==1:p.fill(25,286,76,60,'Window')
            cr.save();cr.rectangle(25,286,76,60);cr.clip()
            p.image(self.image,63-self.image.get_width()//2,316-self.image.get_height()//2)
            if self.tab==0 and self.row.scheme:
                for x,y in self.invert:p.fill(47+x,300+y,1,1,'ButtonShadow')
            cr.restore()
        if self.tab==1:
            p.bevel(*PLAY,self.held('play'))
            enabled=not self.play_reason
            x,y=112+int(self.held('play')),284+int(self.held('play'))
            if self.play_timer:
                p.fill(x+9,y+8,7,7,'ButtonText')
            else:
                if not enabled:
                    for dx,dy in self.art['1']:p.fill(x+dx+1,y+dy+1,1,1,'ButtonHilight')
                for dx,dy in self.art['1']:p.fill(x+dx,y+dy,1,1,'ButtonText' if enabled else 'ButtonShadow')
            if self.focus=='play':outline(p,(115,288,17,15),'ButtonText')
        self.draw_close(p)
        draw_command_button(p,'Cancel',CANCEL,enabled=False)
        return False
