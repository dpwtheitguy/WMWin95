"""Shared native-pixel property sheet, pending edits and accessible controls."""
from pathlib import Path
from types import SimpleNamespace
from win95lx.control_panel.theme_appearance import appearance, DEFAULT_COLORS, DEFAULT_FONTS
import cairo
import subprocess
from gi.repository import Gtk,Gdk,GLib,GdkPixbuf
from win95lx.apps.reserved_shortcuts import bind as bind_reserved_shortcuts
from win95lx.shell.widgets import Painter,FACE,BLACK,LIGHT,NAVY,SHADOW
from win95lx.shell.command_button import draw_command_button,parse_label,resolve_default

class PropertySheet(Gtk.Window):
    native_tab_navigation=False  # Opt in only after per-consumer native keyboard/art gates.
    size=(404,448)
    title='Properties'
    tabs=()
    tab_rects=()
    asset_prefix=''
    buttons=((158,415,75,23),(239,415,75,23),(320,415,75,23))

    def __init__(self,shell):
        super().__init__(title=self.title)
        self.shell=shell;self.assets=self.dialog_assets=shell.assets
        self.set_transient_for(shell);self.set_decorated(False);self.set_resizable(False)
        self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        self._frame_names=()
        self.frames=self.load_frames()
        from win95lx.control_panel.property_frames import load
        self._theme_frames=load(self.assets,self._frame_names,self.frames) if self._frame_names else None
        self._theme_models=[self._theme_frames] if self._theme_frames is not None else []
        icon=self.assets/f'cpl-{self.asset_prefix}-32.png'
        if icon.exists():self.set_icon(GdkPixbuf.Pixbuf.new_from_file(str(icon)))
        self.tab=0;self.hits=[];self.disabled=[];self.button_specs=[];self.command_mnemonics={};self.command_actions={('ok',),('cancel',)};self.focus_action=None;self.pressed=None;self.press_inside=True;self.dragging=None;self.caption_drag=None;self.caption_active=True
        self.area=Gtk.DrawingArea();self.area.set_size_request(*self.size);self.add(self.area)
        self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|Gdk.EventMask.POINTER_MOTION_MASK|Gdk.EventMask.SCROLL_MASK)
        for signal,handler in (('draw',self._appearance_draw),('button-press-event',lambda a,e:self._appearance_event(self.press,a,e)),('button-release-event',lambda a,e:self._appearance_event(self.release,a,e)),('motion-notify-event',lambda a,e:self._appearance_event(self.motion,a,e))):
            self.area.connect(signal,handler)
        bind_reserved_shortcuts(self,self.key)
        self.connect('focus-in-event',lambda *_:self.caption_focus(True));self.connect('focus-out-event',lambda *_:self.caption_focus(False))
        self.connect('realize',lambda *_:self.get_window().set_cursor(shell.cursor_for('arrow')))
        self.connect('map-event',self.mapped)
        appearance.listeners.append(self._appearance_changed)
        self.connect('destroy',self._appearance_destroyed)
        self._appearance_changed()
        from win95lx.control_panel.display_preferences import install_palette_filter
        self._qualified_palette_regions=[]
        install_palette_filter(self,lambda:shell.display_preferences.palette,
            qualified_regions=lambda:tuple(self._qualified_palette_regions),
            begin_frame=self._qualified_palette_regions.clear)

    def load_frames(self):
        self._frame_names=tuple(f'{self.asset_prefix}-{tab}-frame.png'for tab in self.tabs)
        return [cairo.ImageSurface.create_from_png(str(self.assets/name))for name in self._frame_names]

    def qualify_palette_region(self,region):
        """Register already-resolved pixels in physical window coordinates.

        Frame storage is cleared before every draw, including truecolor frames.
        Producers must account for body_offset just as their actual painting does.
        """
        from win95lx.assets.qualified_surface import PreparedRegion
        if type(region)is not PreparedRegion:raise TypeError('A prepared qualified region is required.')
        self._qualified_palette_regions.append(region)


    @property
    def body_offset(self):return max(0,appearance.metric('caption_height')-18)
    @property
    def physical_size(self):return self.size[0],self.size[1]+self.body_offset
    def logical_to_physical(self,rect):
        x,y,w,h=rect
        return (x,y+self.body_offset,w,h) if y>=22 else (x,y+self.body_offset//2,w,h)
    def _appearance_changed(self):
        from win95lx.control_panel.property_frames import prepare_all
        prepare_all(self._theme_models,appearance.values['colors'],appearance.color_state)
        self.area.set_size_request(*self.physical_size)
        if self.get_realized():self.resize(*self.physical_size)
        self.area.queue_draw()
    def register_theme_model(self,model):
        if model is not None:
            model.prepare(appearance.values['colors'],appearance.color_state)
            self._theme_models.append(model)
        return model

    def _appearance_destroyed(self,*_):
        for model in self._theme_models:model.close()
        self._theme_frames=None
        self._theme_models.clear()
        if hasattr(self,'_qualified_palette_regions'):self._qualified_palette_regions.clear()
        if self._appearance_changed in appearance.listeners:appearance.listeners.remove(self._appearance_changed)
    def _appearance_event(self,handler,area,event):
        if not self.body_offset:return handler(area,event)
        # Hit maps and subclass slider/entry math remain native logical pixels.
        # Convert once at the signal boundary; root coordinates stay physical.
        values={name:getattr(event,name) for name in ('x','y','x_root','y_root','button','state','time','type') if hasattr(event,name)}
        y=values.get('y',0)
        values['y']=y-self.body_offset if y>=22+self.body_offset else max(0,y-self.body_offset//2)
        return handler(area,SimpleNamespace(**values))
    def _appearance_draw(self,area,cr):
        delta=self.body_offset
        if not delta:
            result=self.draw(area,cr)
        else:
            w,h=self.size;surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);ctx=cairo.Context(surface)
            from win95lx.assets.live_regions import LiveContext
            if isinstance(cr,LiveContext):
                ctx=LiveContext(ctx,w,h)
                cr.register(surface,ctx.region.mask)
            result=self.draw(area,ctx)
            cr.save();cr.rectangle(0,0,w,22);cr.clip();cr.set_source_surface(surface,0,0);cr.paint();cr.restore()
            cr.save();cr.rectangle(0,22+delta,w,h-22);cr.clip();cr.set_source_surface(surface,0,delta);cr.paint();cr.restore()
            p=Painter(cr,self.shell.font)
            # Extend only native border strips; artwork/body retain their pixels.
            for x,width in ((0,3),(w-3,3)):
                cr.save();cr.rectangle(x,22,width,delta);cr.clip();cr.set_source_surface(surface,0,delta);cr.paint();cr.restore()
        themed=appearance.values['colors']!=DEFAULT_COLORS or appearance.values['fonts']!=DEFAULT_FONTS or delta
        if themed:
            w,h=self.size;p=Painter(cr,self.shell.font)
            p.fill(3,3,w-6,17+delta,'ActiveTitle' if self.caption_active else 'InactiveTitle')
            font=appearance.font('caption',self.shell.font)
            p.text(self.title,5,3+max(0,(17+delta-font.height)//2),'TitleText' if self.caption_active else 'InactiveTitleText',bold=font is self.shell.font,role='caption')
            # Original caption command glyphs stay centered and are never palette-swapped.
            for x in (w-39,w-21):
                p.cr.save();p.cr.rectangle(x,4+delta//2,16,15);p.cr.clip();self._paint_frame(p,0,delta//2);p.cr.restore()
        return result

    def mapped(self,*_):
        from win95lx.shell.window_bounds import fit_bounds
        screen=self.get_screen();x,y=self.get_position();w,h=self.size
        x,y,w,h=fit_bounds((x,y,w,h),(screen.get_width(),screen.get_height()))
        self.move(x,y)
        self.get_window().focus(Gdk.CURRENT_TIME);return False
    def caption_focus(self,active):self.caption_active=active;self.area.queue_draw();return False
    def hit(self,rect,action,*,command=False):
        self.hits.append((rect,action))
        if command:self.command_actions.add(action)
    @staticmethod
    def contains(rect,x,y):a,b,w,h=rect;return a<=x<a+w and b<=y<b+h
    def _paint_frame(self,p,x=0,y=0):
        if self._theme_frames is None:p.image(self.frames[self.tab],x,y)
        else:self._theme_frames.draw(p,self.tab,x,y)

    def sprite(self,p,rect,x,y):
        sx,sy,w,h=rect;p.cr.save();p.cr.rectangle(x,y,w,h);p.cr.clip();self._paint_frame(p,x-sx,y-sy);p.cr.restore()

    def button(self,p,label,rect,action,enabled=True,reason=None):
        # Defer painting until every command is registered: native sheets have
        # one default button, and moving focus transfers its black border.
        self.button_specs.append((label,rect,action,bool(enabled)))
        if enabled:self.hit(rect,action,command=True)
        elif reason:self.disabled.append((rect,reason))

    def draw(self,_area,cr):
        self.hits=[];self.disabled=[];self.button_specs=[];self.command_mnemonics={};self.command_actions=set();p=Painter(cr,self.shell.font)
        self._paint_frame(p)
        w,h=self.size
        if not self.caption_active:
            p.fill(3,3,w-6,17,SHADOW);p.text(self.title,5,4,LIGHT,bold=True)
            self.sprite(p,(w-39,4,16,15),w-39,4);self.sprite(p,(w-21,4,16,15),w-21,4)
        self.hit((3,3,w-45,20),('caption',));self.hit((w-21,4,16,15),('cancel',));self.hit((w-39,4,16,15),('help',))
        for index,rect in enumerate(self.tab_rects):self.hit(rect,('tab',index))
        self.draw_content(p)
        changed=not hasattr(self,'controller') or self.controller.pending!=self.controller.applied or getattr(self.controller,'edited',None) is not None
        for rect,label,name in zip(self.buttons,('OK','Cancel','&Apply'),('ok','cancel','apply')):
            self.button(p,label,rect,(name,),name!='apply' or changed)
        enabled={action:active for _,_,action,active in self.button_specs}
        default=resolve_default(('ok',),self.focus_action,enabled)
        for label,rect,action,active in self.button_specs:
            draw_command_button(p,label,rect,enabled=active,default=action==default,
                                focused=bool(self.caption_active and action==self.focus_action),
                                pressed=action==self.pressed and self.press_inside)
            text,index=parse_label(label)
            if active and index is not None:self.command_mnemonics[text[index].casefold()]=action
        if self.native_tab_navigation and self.caption_active and self.focus_action==('tab',self.tab) and self.tab_rects:
            rects=getattr(self,'tab_focus_rects',())
            if rects:
                x,y,w,h=rects[self.tab]
                p.fill(x,y,w,1,BLACK);p.fill(x,y+h-1,w,1,BLACK)
                p.fill(x,y,1,h,BLACK);p.fill(x+w-1,y,1,h,BLACK)
        return False

    def draw_content(self,p):pass
    def error(self,error):
        from win95lx.apps.dialogs import message_box
        text=str(error)
        if isinstance(error,subprocess.CalledProcessError):
            detail=(error.stderr or '').casefold()
            text='These settings could not be applied. The previous settings have been kept.'
            if 'authentication' in detail or 'permission' in detail or 'access denied' in detail:text='Access to the requested setting was denied. The previous settings have been kept.'
        message_box(self,self.title,text,Gtk.MessageType.ERROR)
    def help(self):
        from win95lx.apps.dialogs import message_box
        reasons=list(dict.fromkeys(reason for rect,reason in self.disabled))
        message_box(self,self.title,'Changes take effect when you choose Apply. Cancel discards changes that have not been applied.'+('\n\n'+'\n\n'.join(reasons) if reasons else ''),Gtk.MessageType.INFO)
    def action(self,action):
        kind=action[0]
        if kind=='tab':self.tab=action[1];self.tab_changed()
        elif kind=='cancel':
            if hasattr(self,'controller'):self.controller.cancel()
            self.destroy();return
        elif kind in ('ok','apply'):
            try:
                if hasattr(self,'controller'):self.controller.apply()
            except (OSError,ValueError,RuntimeError,GLib.Error,subprocess.SubprocessError) as error:self.error(error);return
            if kind=='ok':self.destroy();return
        elif kind=='help':self.help()
        self.area.queue_draw()

    def press(self,_area,event):
        if event.button!=1:return False
        for rect,action in reversed(self.hits):
            if self.contains(rect,event.x,event.y):
                if action[0]=='caption':self.caption_drag=(event.x,event.y);return True
                self.focus_action=self.pressed=action;self.press_inside=True
                if action[0]=='slider':self.dragging=action;self.slider_at(action,event.x)
                if action[0]=='entry':self.entry_click(action,event)
                self.area.queue_draw();return True
        return False
    def entry_click(self,action,event):pass
    def release(self,_area,event):
        action=self.pressed;self.pressed=None;self.dragging=None;self.caption_drag=None
        if action and any(a==action and self.contains(rect,event.x,event.y) for rect,a in self.hits):self.action(action)
        self.area.queue_draw();return True
    def motion(self,_area,event):
        if self.pressed in self.command_actions:
            inside=any(action==self.pressed and self.contains(rect,event.x,event.y) for rect,action in self.hits)
            if inside!=self.press_inside:self.press_inside=inside;self.area.queue_draw()
        self.area.set_tooltip_text(next((reason for rect,reason in self.disabled if self.contains(rect,event.x,event.y)),None))
        if self.caption_drag:
            screen=self.get_screen();w,h=self.size
            self.move(max(0,min(int(event.x_root-self.caption_drag[0]),max(0,screen.get_width()-w))),max(0,min(int(event.y_root-self.caption_drag[1]),max(0,screen.get_height()-h-28))));return True
        if self.dragging:self.slider_at(self.dragging,event.x)
        return False
    def slider_at(self,action,x):pass
    def tab_changed(self):self.focus_action=None
    def focus_order(self):
        return list(dict.fromkeys(action for _,action in self.hits if action[0] not in ('caption','help','tab','choices','year-step','time-step','scroll')))
    def focus_changed(self):pass
    def key(self,_window,event):
        name=Gdk.keyval_name(event.keyval);ctrl=bool(event.state&Gdk.ModifierType.CONTROL_MASK);shift=bool(event.state&Gdk.ModifierType.SHIFT_MASK);alt=bool(event.state&Gdk.ModifierType.MOD1_MASK)
        if ctrl and name=='Escape':
            # Start must not discard the user's pending property-sheet edits.
            self.shell.key(self.shell,event);return True
        if alt and name and name.casefold() in self.command_mnemonics:
            action=self.command_mnemonics[name.casefold()];self.focus_action=action;self.action(action);return True
        if name=='Escape' or alt and name=='F4':self.action(('cancel',));return True
        if name=='F1':self.help();return True
        page_key=not alt and ctrl and (name in ('Tab','ISO_Left_Tab') or not shift and name in ('Page_Up','Page_Down'))
        tab_arrow=not alt and self.focus_action==('tab',self.tab) and name in ('Left','Right')
        if self.native_tab_navigation and self.tab_rects and (page_key or tab_arrow):
            keep_tab_focus=self.focus_action==('tab',self.tab)
            backwards=(shift if name in ('Tab','ISO_Left_Tab') else name=='Page_Up') if page_key else name=='Left'
            target=self.tab+(-1 if backwards else 1)
            target=target%len(self.tabs) if page_key else max(0,min(len(self.tabs)-1,target))
            self.action(('tab',target))
            if keep_tab_focus:self.focus_action=('tab',self.tab)
            self.area.queue_draw();return True
        if ctrl and name in ('Tab','ISO_Left_Tab'):self.action(('tab',(self.tab+(-1 if shift else 1))%len(self.tabs)));return True
        if name in ('Tab','ISO_Left_Tab'):
            order=self.focus_order()
            if self.native_tab_navigation and self.tab_rects and ('tab',self.tab) not in order:order=[*order,('tab',self.tab)]
            if order:
                index=order.index(self.focus_action) if self.focus_action in order else (-1 if not shift else 0)
                self.focus_action=order[(index+(-1 if shift else 1))%len(order)];self.area.queue_draw()
                self.focus_changed()
            return True
        if name in ('Return','KP_Enter'):self.action(self.focus_action if self.focus_action and self.focus_action in self.command_actions else ('ok',));return True
        if name=='space' and self.focus_action:self.action(self.focus_action);return True
        return False
