"""Taskbar Properties first slice: clock and auto-hide; remaining gates explicit."""
from dataclasses import replace
from types import SimpleNamespace
import cairo
from gi.repository import Gtk,Gdk
from win95lx.apps.property_sheet import PropertySheet
from win95lx.shell.command_button import parse_label,outline
from win95lx.shell.widgets import Painter,FACE,LIGHT,NAVY,BLACK,SHADOW

REASONS={}
OPTIONS=(('always_on_top','Always on &top',226),('auto_hide','A&uto hide',257),('small_icons','Show &small icons in Start menu',288),('show_clock','Show &clock',319))
class TaskbarProperties(PropertySheet):
    size=(344,400);title='Taskbar Properties';tabs=('options','programs');buttons=((98,367,75,23),(179,367,75,23),(260,367,75,23))
    @property
    def tab_rects(self):
        return ((11,31,91,20),(99,29,115,22)) if getattr(self,'tab',0) else ((9,29,94,22),(101,31,111,20))
    def __init__(self,shell):
        self.applied=self.pending=shell.taskbar_preferences
        self.controller=SimpleNamespace(pending=self.pending,applied=self.applied,cancel=lambda:None)
        super().__init__(shell)
        self.set_skip_taskbar_hint(True)
        self.tab_art={(tab,state):cairo.ImageSurface.create_from_png(str(self.assets/f'taskbar-tabs-ie4-{tab}-{state}.png')) for tab in range(2) for state in ('normal','focus')}
        self.focus_action=('check','always_on_top')
        image=self.assets/'taskbar-preview-ie4.png';self.preview_image=cairo.ImageSurface.create_from_png(str(image))if image.is_file()else None
        self.compact_preview_image=cairo.ImageSurface.create_from_png(str(self.assets/'taskbar-preview-ie4-small.png'))
        self.checks={key:cairo.ImageSurface.create_from_png(str(self.assets/f'accessibility-check-{key}.png'))for key in ('checked','unchecked')}
    def mapped(self,*args):
        super().mapped(*args)
        if not getattr(self,"initial_placement_done",False):
            self.initial_placement_done=True
            scale=self.shell.display_preferences.dpi/96
            self.move(2,max(0,int((self.shell.height-28-self.size[1]-3)*scale)))

    def load_frames(self):
        return [cairo.ImageSurface.create_from_png(str(self.assets/f'taskbar-{page}-frame.png')) for page in self.tabs]
    def draw_content(self,p):
        if self.tab:
            # Source artwork includes old button bevels. Clear complete outer
            # bands before painting live controls, including old shadow pixels.
            p.fill(44,163,256,29,FACE);p.fill(207,277,97,29,FACE)
            self.button(p,'&Add...',(48,166,78,23),('add',))
            self.button(p,'&Remove...',(132,166,80,23),('remove',))
            self.button(p,'A&dvanced...',(217,166,78,23),('advanced',))
            self.button(p,'&Clear',(217,280,78,23),('clear',))
            return
        if self.preview_image is not None:
            p.image(self.compact_preview_image if self.pending.small_icons else self.preview_image,34,74)
            if not self.pending.show_clock:p.fill(222,180,80,20,FACE)
        else:self.preview(p)
        p.fill(34,225,183,109,FACE)
        for key,label,y in OPTIONS:
            text,mnemonic=parse_label(label)
            p.image(self.checks['checked'if getattr(self.pending,key)else'unchecked'],34,y)
            p.menu_text(text,52,y,SHADOW if key in REASONS else BLACK,mnemonic)
            rect=(34,y-1,183,16)
            if key in REASONS:self.disabled.append((rect,REASONS[key]))
            else:
                action=('check',key);self.hit(rect,action)
                self.command_mnemonics[text[mnemonic].casefold()]=action
                if self.caption_active and self.focus_action==action:
                    outline(p,(51,y-1,self.shell.font.width(text)+2,16),BLACK)
    def preview(self,p):
        p.bevel(34,74,276,132,True);p.fill(36,76,272,128,(0,128,128));p.fill(37,177,270,26,FACE);p.bevel(40,180,54,20);p.text('Start',55,183,bold=True)
        if self.pending.show_clock:p.bevel(222,180,80,20,True);p.text('12:45 PM',244,183)
    def draw(self,area,cr):
        self.controller.pending=self.pending;self.controller.applied=self.applied
        result=super().draw(area,cr)
        state='focus' if self.caption_active and self.focus_action==('tab',self.tab) else 'normal'
        Painter(cr,self.shell.font).image(self.tab_art[self.tab,state],9,27)
        # The shared sheet has no generic controller here; disable unchanged Apply.
        return result
    def focus_order(self):
        # The caption Close hit uses the same action as the footer Cancel;
        # it is not a tab stop and must not pull Cancel ahead of page controls.
        return [('tab',self.tab),*dict.fromkeys(action for rect,action in self.hits
                if rect[1]>=51 and action[0]not in ('caption','help','tab'))]
    def key(self,window,event):
        name=Gdk.keyval_name(event.keyval)
        if event.state&Gdk.ModifierType.CONTROL_MASK and name in ('Tab','ISO_Left_Tab'):
            backwards=bool(event.state&Gdk.ModifierType.SHIFT_MASK)
            self.action(('tab',(self.tab+(-1 if backwards else 1))%len(self.tabs)))
            self.focus_action=('add',) if self.tab else ('check','always_on_top')
            self.area.queue_draw();return True
        if self.focus_action==('tab',self.tab) and name in ('Left','Right'):
            self.action(('tab',(self.tab+(-1 if name=='Left' else 1))%len(self.tabs)))
            return True
        return super().key(window,event)
    def tab_changed(self):
        self.focus_action=('tab',self.tab)
    def action(self,action):
        from win95lx.apps.dialogs import message_box
        if action[0]=='check':self.pending=replace(self.pending,**{action[1]:not getattr(self.pending,action[1])})
        elif action[0]in ('ok','apply'):
            try:self.shell.apply_taskbar_preferences(self.pending);self.applied=self.pending
            except OSError as error:self.error(error);return
            if action[0]=='ok':self.destroy();return
        elif action[0]in ('add','remove'):
            from win95lx.apps.start_customization import show_start_customization
            show_start_customization(self.shell,self,removing=action[0]=='remove');return
        elif action[0]=='advanced':
            self.shell.action(('start-folder',0));self.shell.present();return
        elif action[0]=='clear':
            from win95lx.recent_documents import RecentDocuments
            try:RecentDocuments().clear()
            except OSError as error:self.error(error)
        elif action[0]=='help':message_box(self,self.title,'Taskbar stacking, clock, auto-hide and compact Start menu work.\n\n'+ '\n\n'.join(REASONS.values())+'\n\nThe complete Start Menu Programs workflow and taskbar edge dragging remain unfinished.',Gtk.MessageType.INFO);return
        else:super().action(action);return
        self.area.queue_draw()
