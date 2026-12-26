"""Desktop Enhancements options hosted by Add/Remove Programs."""
from dataclasses import replace
from gi.repository import Gdk
from win95lx.apps.property_sheet import PropertySheet
from win95lx.apps.desktop_themes import DesktopThemesWindow
from win95lx.control_panel.desktop_enhancements import EnhancementController


class DesktopEnhancementsWindow(PropertySheet):
    title='Desktop Enhancements';size=(367,218)
    buttons=((121,185,75,23),(202,185,75,23),(283,185,75,23))
    def load_frames(self):return []
    def _paint_frame(self,p,x=0,y=0):
        w,h=self.size;p.window_frame(x,y,w,h)
        p.fill(x+3,y+3,w-6,18,'ActiveTitle'if self.caption_active else'InactiveTitle')
        p.text(self.title,x+5,y+5,'TitleText'if self.caption_active else'InactiveTitleText',bold=True,role='caption')
        p.caption_button('close',x+w-21,y+5)
        p.bevel(x+w-39,y+5,16,14);p.text('?',x+w-34,y+5,'ButtonText',bold=True)
    def __init__(self,shell):
        self.controller=EnhancementController(shell.enhancements_path,shell.apply_enhancements)
        super().__init__(shell);self.focus_action=('toggle','ie4')
    def draw_content(self,p):
        p.text('Select the desktop components you want to use:',15,34,'WindowText')
        for key,label,y in (('ie4','&IE4 Desktop Update',63),('plus','Microsoft &Plus! Desktop Themes',109)):
            DesktopThemesWindow.draw_check(p,19,y,label,True,getattr(self.controller.pending,key),self.focus_action==('toggle',key))
            self.hit((18,y,330,17),('toggle',key))
        p.text('Explorer buttons, address bar and Web View.',37,83,'WindowText')
        p.text('Themes icon, colors, fonts, pointers and sounds.',37,129,'WindowText')
        p.text('Turning Plus! off restores Windows Default.',15,157,'WindowText')
    def action(self,action):
        if action[0]=='toggle':
            key=action[1];self.controller.pending=replace(self.controller.pending,**{key:not getattr(self.controller.pending,key)})
            self.area.queue_draw();return
        super().action(action)
    def key(self,window,event):
        name=Gdk.keyval_name(event.keyval)
        if event.state&Gdk.ModifierType.MOD1_MASK and(name or'').lower()in ('i','p'):
            self.action(('toggle','ie4'if name.lower()=='i'else'plus'));return True
        return super().key(window,event)
    def help(self):
        from pathlib import Path
        from hashlib import sha256
        import json
        from gi.repository import Gtk
        from win95lx.apps.dialogs import message_box
        text=('IE4 Desktop Update controls Explorer buttons, address bars, Web View and Favorites. '
              'Microsoft Plus! Desktop Themes controls the Themes icon. Turning it off restores Windows Default; saved themes are kept.\n\n'
              'Startup artwork follows these choices on the next boot. Plus! artwork takes precedence when both components are enabled.\n\n')
        try:
            with Path('/var/lib/win95lx/boot-branding.json').open('rb')as f:raw=f.read(16385)
            if len(raw)>16384:raise ValueError('Startup status is too large.')
            state=json.loads(raw)
            if state.get('passed')is False:text+='Startup artwork could not be updated: '+str(state.get('error','Check the setup service.'))
            elif self.controller.raw is not None and state.get('settings_sha256')==sha256(self.controller.raw).hexdigest():text+='Startup artwork is ready for the next restart.'
            else:text+='Startup artwork synchronization is pending.'
        except FileNotFoundError:text+='Startup artwork switching requires the boot-profile setup component.'
        except (OSError,ValueError):text+='Startup artwork status is unavailable. Check the boot-profile setup component.'
        message_box(self,self.title,text,Gtk.MessageType.INFO)
