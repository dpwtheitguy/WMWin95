"""Taskbar Properties first slice: clock and auto-hide; remaining gates explicit."""
from dataclasses import replace
from types import SimpleNamespace
import cairo
from gi.repository import Gtk
from win95lx.apps.property_sheet import PropertySheet
from win95lx.shell.widgets import Painter,FACE,LIGHT,NAVY,BLACK,SHADOW

REASONS={'always_on_top':'Always on top is not available yet. Keeping the taskbar above every application is still being implemented.',
         'small_icons':'Small Start menu icons are not available yet. The compact layout is still being validated.'}
OPTIONS=(('always_on_top','Always on &top',226),('auto_hide','Auto &hide',257),('small_icons','Show small &icons in Start menu',288),('show_clock','Show &Clock',319))
class TaskbarProperties(PropertySheet):
    size=(344,400);title='Taskbar Properties';tabs=('options','programs');tab_rects=((9,28,93,22),(102,28,112,22));buttons=((98,367,75,23),(179,367,75,23),(260,367,75,23))
    def __init__(self,shell):
        self.applied=self.pending=shell.taskbar_preferences
        self.controller=SimpleNamespace(pending=self.pending,applied=self.applied,cancel=lambda:None)
        super().__init__(shell)
        body=self.assets/'taskbar-programs-body.png';self.programs_body=cairo.ImageSurface.create_from_png(str(body))if body.is_file()else None
        image=self.assets/'taskbar-preview-ie4.png';self.preview_image=cairo.ImageSurface.create_from_png(str(image))if image.is_file()else None
        self.checks={key:cairo.ImageSurface.create_from_png(str(self.assets/f'accessibility-check-{key}.png'))for key in ('checked','unchecked')}
    def load_frames(self):
        frames=[]
        for tab in range(2):
            surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,*self.size);p=Painter(cairo.Context(surface),self.shell.font);p.fill(0,0,*self.size,FACE);p.bevel(0,0,*self.size);p.fill(3,3,338,18,NAVY);p.text(self.title,5,4,LIGHT,bold=True);p.caption_button('close',323,4);p.bevel(305,4,16,14);p.text('?',309,4,BLACK,bold=True)
            p.bevel(9,48,326,313,True)
            for n,(x,y,w,h)in enumerate(self.tab_rects):
                p.bevel(x,y,w,h);p.text(('Taskbar Options','Start Menu Programs')[n],x+6,y+5)
                if n==tab:p.fill(x+1,y+h-2,w-2,3,FACE)
            frames.append(surface)
        return frames
    def draw_content(self,p):
        if self.tab:
            if self.programs_body is not None:p.image(self.programs_body,11,50)
            else:
                p.text('Customize Start Menu',24,73,bold=True)
                p.text('Organize shortcuts with Advanced.',24,104)
            # Source artwork includes old button bevels. Clear complete outer
            # bands before painting live controls, including old shadow pixels.
            p.fill(44,163,256,29,FACE);p.fill(207,277,97,29,FACE)
            reason='The shortcut Add/Remove wizard is not implemented yet. Use Advanced to organize existing shortcuts.'
            self.button(p,'&Add...',(47,166,75,23),('add',),False,reason)
            self.button(p,'&Remove...',(128,166,75,23),('remove',),False,reason)
            self.button(p,'&Advanced...',(209,166,75,23),('advanced',))
            self.button(p,'&Clear',(212,280,75,23),('clear',))
            return
        if self.preview_image is not None:
            p.image(self.preview_image,34,74)
            if not self.pending.show_clock:p.fill(222,180,80,20,FACE)
        else:self.preview(p)
        for key,label,y in OPTIONS:
            p.image(self.checks['checked'if getattr(self.pending,key)else'unchecked'],34,y);p.menu_text(label.replace('&',''),52,y+1,SHADOW if key in REASONS else BLACK)
            if key in REASONS:self.disabled.append(((34,y,288,16),REASONS[key]))
            else:self.hit((34,y,288,16),('check',key));self.command_mnemonics[('h'if key=='auto_hide'else'c')]=('check',key)
    def preview(self,p):
        p.bevel(34,74,276,132,True);p.fill(36,76,272,128,(0,128,128));p.fill(37,177,270,26,FACE);p.bevel(40,180,54,20);p.text('Start',55,183,bold=True)
        if self.pending.show_clock:p.bevel(222,180,80,20,True);p.text('12:45 PM',244,183)
    def draw(self,area,cr):
        self.controller.pending=self.pending;self.controller.applied=self.applied
        result=super().draw(area,cr)
        # The shared sheet has no generic controller here; disable unchanged Apply.
        return result
    def action(self,action):
        from win95lx.apps.dialogs import message_box
        if action[0]=='check':self.pending=replace(self.pending,**{action[1]:not getattr(self.pending,action[1])})
        elif action[0]in ('ok','apply'):
            try:self.shell.apply_taskbar_preferences(self.pending);self.applied=self.pending
            except OSError as error:self.error(error);return
            if action[0]=='ok':self.destroy();return
        elif action[0]=='advanced':
            self.shell.action(('start-folder',0));self.shell.present();return
        elif action[0]=='clear':
            from win95lx.recent_documents import RecentDocuments
            try:RecentDocuments().clear()
            except OSError as error:self.error(error)
        elif action[0]=='help':message_box(self,self.title,'Clock and auto-hide work.\n\n'+ '\n\n'.join(REASONS.values())+'\n\nThe complete Start Menu Programs workflow and taskbar edge dragging remain unfinished.',Gtk.MessageType.INFO);return
        else:super().action(action);return
        self.area.queue_draw()
