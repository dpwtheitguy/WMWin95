"""Plus! Desktop Themes dialog using the existing session preference providers."""
from dataclasses import replace
from pathlib import Path
import json
import cairo
from gi.repository import GdkPixbuf,Gdk
from win95lx.apps.property_sheet import PropertySheet
from win95lx.control_panel.theme_preferences import ThemeController, CurrentPreferenceProvider, PreferenceProvider, PointerThemeProvider, WallpaperProvider, COMPONENTS, UNSUPPORTED
from win95lx.shell.widgets import Painter, BLACK
from win95lx.apps.theme_frame import ThemeFrame, SIZE
from win95lx.assets.live_regions import LiveContext, tagged_context
from win95lx.apps.choice_dialog import ChoicePopup
from win95lx.shell.scrollbar import VerticalScrollbar, draw_scrollbar_face
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.command_button import draw_command_button, parse_label, outline
from win95lx.shell.system_menu import options, WindowOperation, ARROWS
from win95lx.apps.fonts import FontMenu


def controller_for(shell, config=None):
    from win95lx.control_panel.sound_preferences import SoundBackend, SoundPreferences, BUILTINS
    from win95lx.control_panel.preferences import PreferenceController
    config = Path(config) if config else Path.home()/'.config/win95lx'
    data = json.loads((shell.assets/'themes-library.json').read_text())['themes']
    from win95lx.control_panel.theme_store import ThemeStore
    from win95lx.control_panel.theme_icons import IconThemeProvider
    from win95lx.control_panel.theme_appearance import AppearanceProvider
    from win95lx.control_panel.theme_preferences import ScreensaverThemeProvider
    from win95lx.apps.screensaver_host import host_for
    import shutil
    saver_host=host_for(shell)
    saver_available=saver_host.runtime is not None and saver_host.catalog is not None and callable(getattr(saver_host,'restore_theme',None)) and all(shutil.which(command)for command in (saver_host.runtime.wine,saver_host.runtime.wineboot,saver_host.runtime.wineserver))
    themes = {}
    profile = [None]
    result = None
    def refresh_profile():
        palette=shell.display_preferences.palette
        if profile[0]==palette:return
        resolved={}
        for name,theme in data.items():
            wallpaper=theme['wallpaper'];file=wallpaper['file']
            resolved[name]={**theme,'wallpaper':{**wallpaper,'file':str(shell.assets/file) if file else ''}}
            if 'icons' in theme:
                resolved[name]['icons']={role:{size:str((shell.assets/path).resolve()) for size,path in sizes.items()} for role,sizes in theme['icons'].items()}
        if result is None:themes.update(resolved)
        else:result.refresh_catalog(builtins=resolved)
        profile[0]=palette
    refresh_profile()
    sounds = PreferenceController(config/'sounds.json', SoundBackend(shell.assets), SoundPreferences)
    factory = {**BUILTINS,**json.loads((shell.assets/'sound-library.json').read_text())['schemes']}
    def sound(value, previous):
        if isinstance(value,dict):return replace(previous,scheme=value['scheme'],events=dict(value['events'])).validate()
        return previous.select(value, factory)
    def refresh_wallpaper():
        # Persistence alone does not update the shell image cache. Decode before
        # repaint so Apply affects the actual desktop, including rollback.
        wallpaper = shell.wallpaper
        path = wallpaper.custom.get(wallpaper.name)
        if path:
            shell.wallpaper_images[wallpaper.name] = shell.load_background_image(path)
        shell.wallpaper_surface.cache_clear()
        shell.area.queue_draw()
    from win95lx.control_panel.theme_wallpaper_runtime import for_shell, CAPABILITIES
    prepare_wallpaper=for_shell(shell,config,data)
    result = ThemeController(themes, {'wallpaper': WallpaperProvider(shell.wallpaper, refresh_wallpaper, assets=shell.assets,prepare_wallpaper=prepare_wallpaper),
        'pointers': PointerThemeProvider(config/'mouse.json', lambda:shell.mouse_preferences, shell.apply_mouse_preferences, shell.pointer_library.names), 'sounds': CurrentPreferenceProvider(sounds, sound)}, config/'theme.json')
    result.wallpaper_capabilities=dict(CAPABILITIES)
    result.providers['icons']=IconThemeProvider(shell,config/'theme-icons.json')
    for component in ('colors','fonts','metrics'):
        result.providers[component]=AppearanceProvider(component,config/('theme-'+component+'.json'))
    if saver_available:result.providers['screensaver']=ScreensaverThemeProvider(saver_host)
    from win95lx.control_panel.theme_import import import_theme
    def legacy_loader(data,path):return import_theme(data,path,result.capture_current(),config/'theme-icon-cache',shell.assets)
    result.attach_store(ThemeStore(config/'themes',dict(themes),legacy_loader=legacy_loader))
    def preflight(components):
        refresh_profile()
        conflicts=[label for component,kind,label in (('pointers','mouse','Mouse Properties'),('sounds','sounds','Sounds Properties'))
                   if component in components and kind in shell.accessory_windows]
        if 'wallpaper' in components and any(window.kind=='display' for window in shell.state.windows):
            conflicts.append('Display Properties')
        if conflicts:
            raise ValueError('Close '+ ' and '.join(conflicts)+' before applying these theme components. Your pending settings have been kept.')
    from win95lx.control_panel.theme_components import appearance_effects,appearance_matches
    result.component_effects=appearance_effects
    result.component_matches=appearance_matches
    result.preflight=preflight
    result.refresh_profile=refresh_profile
    matches={
        'wallpaper':result.providers['wallpaper'].matches,
        'pointers':lambda value: shell.mouse_preferences.scheme==(value['scheme'] if isinstance(value,dict) else value) and shell.mouse_preferences.overrides==(value.get('overrides',{}) if isinstance(value,dict) else {}),
        'sounds':lambda value: sounds.applied.scheme==(value['scheme'] if isinstance(value,dict) else value) and sounds.applied.events==(value['events'] if isinstance(value,dict) else factory[value]),
        'icons':lambda value:result.providers['icons'].export_current()==value,
    }
    for component in ('colors','fonts','metrics'):matches[component]=result.providers[component].matches
    if 'screensaver'in result.providers:matches['screensaver']=result.providers['screensaver'].matches
    result.reconcile_current(matches)
    return result


class ThemeChoicePopup(ChoicePopup):
    """Keep popup lifetime, hit testing, keyboard and dismissal in ChoicePopup."""
    def draw(self, _area, cr):
        p = Painter(cr, self.shell.font)
        p.fill(0, 0, self.width, self.height, 'WindowFrame')
        p.fill(1, 1, self.width-2, self.height-2, 'Window')
        maximum = len(self.choices) - self.visible
        for row, label in enumerate(self.choices[self.scroll:self.scroll+self.visible]):
            y = 1 + row * 13
            selected = self.scroll + row == self.value
            if selected:p.fill(1, y, self.width-2-(16 if maximum else 0), 13, 'Hilight')
            p.text(label, 3, y, 'HilightText' if selected else 'WindowText')
        if maximum:
            bar = VerticalScrollbar.for_page(self.height-2, maximum, self.visible)
            x = self.width - 17
            p.fill(x, 1, 16, bar.height, 'ButtonHilight')
            for top,h,direction in ((1,16,-1),(1+bar.thumb_top(self.scroll),bar.thumb,0),
                                     (self.height-17,16,1)):
                draw_scrollbar_face(p, x, top, 16, h)
                p.fill(x,top,15,1,'ButtonLight')
                p.fill(x,top,1,h-1,'ButtonLight')
                if direction:
                    for row,width in enumerate((1,3,5,7) if direction < 0 else (7,5,3,1)):
                        p.fill(x+(16-width)//2,top+6+row,width,1,'ButtonText')
        return False

    def key(self, window, event):
        # A letter chooses a list row. Return commits it, Escape cancels.
        if not self.finished and not event.state & (Gdk.ModifierType.MOD1_MASK | Gdk.ModifierType.CONTROL_MASK):
            char = Gdk.keyval_to_unicode(event.keyval)
            if char and chr(char).isalnum():
                for step in range(1, len(self.choices)+1):
                    i = (self.value + step) % len(self.choices)
                    if self.choices[i].casefold().startswith(chr(char).casefold()):
                        self.value = i
                        self.scroll = max(i-self.visible+1, min(self.scroll, i))
                        self.area.queue_draw()
                        break
                return True
        return super().key(window, event)

    def cleanup(self, *_):
        parent = self.parent
        super().cleanup()
        if parent is not None and parent.popup_window is self:
            parent.popup_window = None
            parent.area.queue_draw()


class ThemePainter(Painter):
    """Disabled Win95 dialog labels use a ButtonShadow embossed foreground."""
    def text(self, text, x, y, color=BLACK, **kwargs):
        super().text(text, x, y, 'ButtonShadow' if color == 'GrayText' else color, **kwargs)

    def fill(self, x, y, w, h, color):
        super().fill(x, y, w, h, 'ButtonShadow' if color == 'GrayText' else color)


class DesktopThemesWindow(PropertySheet):
    title = 'Desktop Themes'
    size = SIZE
    asset_prefix = 'themes'
    tabs = ('main',)
    tab_rects = ()
    buttons = ((339,414,75,23),(420,414,75,23),(501,414,75,23))

    def __init__(self, shell, controller=None):
        super().__init__(shell)
        # THEMES.EXE centers its outer size using SPI_GETWORKAREA dimensions;
        # it does not use its (absent) native owner or the full desktop height.
        from gi.repository import Gtk
        from win95lx.shell.dialog_placement import InitialPlacement
        self._native_initial_placement=InitialPlacement()
        self.set_position(Gtk.WindowPosition.NONE)
        self.connect('realize',self._place_native_initial)

        self.controller = controller or controller_for(shell)
        from win95lx.control_panel.theme_session import ThemeSession
        self.theme_session=ThemeSession(self.controller)
        self.refresh_names()
        self.focus_action = ('theme',)
        self.menu_popup = None
        self.operation = None
        self.frame = ThemeFrame(self.assets, self.frames[0])
        self.preview_images = {}
        from win95lx.apps.theme_preview_session import ThemePreviewSession
        self.preview_session = ThemePreviewSession(self)
        self.popup_window = None
        self.saver_host=self.controller.providers['screensaver'].host if 'screensaver'in self.controller.providers else None
        self.saver_listener=self.saver_host.subscribe(self.area.queue_draw) if self.saver_host else None
        self.warm_saver()
        self.connect('destroy', self.cleanup)

    def error(self, error):
        from win95lx.apps.theme_errors import theme_error_text
        text = theme_error_text(error)
        super().error(error if text is None else text)

    def refresh_names(self):
        from win95lx.control_panel.theme_session import PREVIOUS_KEY,PREVIOUS_LABEL
        rows=[(None,'Current Windows settings')]
        if self.theme_session.previous is not None:rows.append((PREVIOUS_KEY,PREVIOUS_LABEL))
        rows.extend((name,name)for name in sorted(self.controller.themes,key=str.casefold)if name!=PREVIOUS_KEY)
        rows.append(('\x00win95lx.other','Other...'))
        self.entry_keys=tuple(key for key,label in rows);self.names=tuple(label for key,label in rows)

    def display_name(self,key):return self.theme_session.display_name(key)

    def selected_index(self):
        current=self.controller.pending
        return self.entry_keys.index(current.name)if current is not None and current.name in self.entry_keys else 0

    def cleanup(self, *_):
        self.preview_session.close()
        self.theme_session.close()
        if self.saver_host and self.saver_listener:self.saver_host.unsubscribe(self.saver_listener)
        if self.popup_window: self.popup_window.destroy(); self.popup_window = None
        if self.menu_popup: self.menu_popup.destroy(); self.menu_popup = None
        if hasattr(self.controller, 'close'): self.controller.close()

    def _place_native_initial(self,*_):
        from win95lx.shell.dialog_placement import Policy,Rect
        # This is the existing shell's normal bottom-taskbar work area.
        # Other dock/auto-hide policies need their independently measured area.
        width,height=self.shell.get_size()
        area=Rect(0,0,width,max(1,height-28))
        point=self._native_initial_placement.prepare(self.physical_size,
            policy=Policy.THEMES_LEGACY_EXTENT_CENTER,work_area=area)
        if point is not None:self.move(*point)
        return False

    def selected_saver(self):
        current=self.controller.pending
        if current is not None:return self.controller.themes[current.name].get('screensaver',{}).get('saver','')
        return self.saver_host.applied.saver if self.saver_host else ''

    def warm_saver(self):
        host=self.saver_host
        identity=self.selected_saver()
        if host and identity and host.session_mode is None and not host.runtime.ready(identity):
            available,reason=host.available('fullscreen',identity)
            if available:host.warm(identity)

    def saver_preparing(self):
        current=self.controller.pending
        return bool(self.saver_host and current is not None and 'screensaver'in current.components and self.selected_saver() and not self.saver_host.runtime.ready(self.selected_saver()))

    def button(self,p,label,rect,action,enabled=True,reason=None):
        if action[0]in('ok','apply')and self.saver_preparing():
            enabled=False
            reason='The selected screen saver is being prepared. Other theme options remain available.' if self.saver_host.busy else 'The selected screen saver could not be prepared. Clear Screen saver to apply the other theme options.'
        return super().button(p,label,rect,action,enabled,reason)

    def _appearance_draw(self, area, cr):
        # THEMES.EXE has an icon, Minimize, disabled Maximize and Close.
        # The generic CPL caption overlay would remove two of those controls.
        cr=tagged_context(cr,*self.physical_size,appearance.color_state)
        if isinstance(cr,LiveContext):
            self._qualified_palette_regions.append(cr.region)
        if not self.body_offset:
            return self.draw(area, cr)
        result = super()._appearance_draw(area, cr)
        self.draw_caption(Painter(cr, self.shell.font), self.body_offset)
        return result

    def draw_caption(self, p, delta):
        dy = delta // 2
        p.fill(3, 3, 585, 18 + delta, 'ActiveTitle' if self.caption_active else 'InactiveTitle')
        self.sprite(p, (3, 3, 19, 18), 3, 3 + dy)
        self.sprite(p, (536, 5, 50, 14), 536, 5 + dy)
        font = appearance.font('caption', self.shell.font)
        p.text(self.title, 23, 3 + max(0, (18 + delta - font.height) // 2),
               'TitleText' if self.caption_active else 'InactiveTitleText',
               bold=font is self.shell.font, role='caption')
        if self.pressed in (('minimize',), ('caption-close',)) and self.press_inside:
            x = 536 if self.pressed == ('minimize',) else 570
            p.bevel(x, 5 + dy, 16, 14, sunken=True)
            self.sprite(p, (x + 2, 7, 11, 9), x + 3, 8 + dy)

    def draw(self, area, cr):
        if hasattr(self.controller,'refresh_profile'):self.controller.refresh_profile()
        self.frames[0] = self.frame.surface(appearance.values['colors'], self.caption_active, state=appearance.color_state)
        if isinstance(cr,LiveContext):
            cr.register(self.frames[0],self.frame.coverage)
        p = ThemePainter(cr, self.shell.font)
        p.image(self.frames[0], 0, 0)
        self.draw_caption(p, 0)
        self.hits, self.disabled, self.button_specs = [], [], []
        self.command_mnemonics, self.command_actions = {}, set()
        self.hit((22,3,514,18),('caption',))
        self.hit((3,3,19,18),('system',))
        self.hit((536,5,16,14),('minimize',))
        self.hit((570,5,16,14),('caption-close',))
        self.disabled.append(((552,5,16,14),'This window has a fixed size and cannot be maximized.'))
        self.draw_content(p)
        changed = self.controller.pending is not None
        for rect,label,name in zip(self.buttons, ('OK','Cancel','&Apply'), ('ok','cancel','apply')):
            self.button(p, label, rect, (name,), name != 'apply' or changed)
        for label,rect,action,active in self.button_specs:
            focused = active and self.caption_active and action == self.focus_action
            pressed = action == self.pressed and self.press_inside
            default = focused or (action==('ok',) and active and self.controller.pending is not None
                                  and self.focus_action not in self.command_actions)
            state = draw_command_button(p, label, rect, enabled=active, default=default,
                                        focused=focused, pressed=pressed)
            x,y,w,h = rect
            if default:
                outline(p, rect, 'WindowFrame')
                x,y,w,h = x+1,y+1,w-2,h-2
                if focused:outline(p, state.focus_rect, BLACK)
            if not pressed:
                p.fill(x+1,y+1,w-3,1,'ButtonLight')
                p.fill(x+1,y+1,1,h-3,'ButtonLight')
            if active and state.mnemonic is not None:
                self.command_mnemonics[state.text[state.mnemonic].casefold()] = action
        return False

    def caption_focus(self, active):
        if not active and (self.menu_popup is not None or self.popup_window is not None):return False
        return super().caption_focus(active)

    def system_menu(self):
        if self.menu_popup is not None:self.menu_popup.finish()
        rows=[(label,('system',command),enabled,
               'This window has a fixed size.' if command in ('size','maximize') else '',
               'Alt+F4' if command=='close' else '')
              for command,label,mnemonic,enabled in options(resizable=False,minimizable=True,maximized=False)]
        rows.insert(len(rows)-1,None)
        self.menu_popup=ThemeSystemMenu(self,rows,3,126,top=21)

    def command(self, command):
        if isinstance(command,tuple) and command[0]=='system':command=command[1]
        if command=='minimize':
            self.focus_action=getattr(self,'caption_client_focus',self.focus_action)
            self.hide()
            self.shell.get_window().focus(Gdk.CURRENT_TIME)
            self.shell.area.queue_draw()
        elif command=='move':
            pointer=self.get_display().get_default_seat().get_pointer().get_position()
            self.operation=WindowOperation.begin('move',(*self.get_position(),*self.get_size()),(pointer.x,pointer.y))
        elif command=='close':self.action(('cancel',))
        self.area.queue_draw()

    def press(self, area, event):
        if event.button==1 and self.contains((3,3,19,18),event.x,event.y):
            self.system_menu();return True
        if event.button==1 and self.pressed is None and any(self.contains((x,5,16,14),event.x,event.y) for x in (536,570)):
            # GTK can send a second double-click press for the same hold.
            self.caption_client_focus=self.focus_action
        if self.operation is not None and event.button==1:
            self.operation=None;return True
        result = super().press(area,event)
        if self.pressed in (('minimize',),('caption-close',)):
            self.focus_action = self.caption_client_focus
        return result

    def release(self, area, event):
        action=self.pressed
        result=super().release(area,event)
        if action in (('minimize',),('caption-close',)):
            self.focus_action=getattr(self,'caption_client_focus',self.focus_action)
            self.area.queue_draw()
        return result

    def motion(self, area, event):
        if self.operation is not None:
            screen=self.get_screen();x,y,w,h=self.operation.motion(event.x_root,event.y_root,(screen.get_width(),screen.get_height()))
            self.move(x,y);return True
        if self.pressed in (('minimize',),('caption-close',)):
            inside=self.contains((536 if self.pressed==('minimize',) else 570,5,16,14),event.x,event.y)
            if inside!=self.press_inside:self.press_inside=inside;self.area.queue_draw()
        return super().motion(area,event)

    def focus_order(self):
        # Caption close shares Cancel's command ID, but must not place Cancel
        # before the native Theme field in keyboard tab order.
        enabled={action for rect,action in self.hits}
        return [action for action in [('theme',),('save',),('delete',),('theme-saver-preview',),('previews',),*((('component',name) for name in COMPONENTS)),('ok',),('cancel',),('apply',)] if action in enabled]

    @staticmethod
    def draw_check(p, x, y, label, active, selected, focused):
        p.fill(x,y,135,16,'ButtonFace')
        for inset, light, shadow in ((0,'ButtonHilight','ButtonShadow'), (1,'ButtonLight','ButtonDkShadow')):
            left, top, side = x+inset, y+1+inset, 13-2*inset
            p.fill(left,top,side-1,1,shadow)
            p.fill(left,top,1,side-1,shadow)
            p.fill(left+side-1,top,1,side,light)
            p.fill(left,top+side-1,side,1,light)
        if active:p.fill(x+2,y+3,9,9,'Window')
        if selected:
            for col, top in enumerate((6,7,8,7,6,5,4)):
                p.fill(x+3+col,y+top,1,3,'WindowText' if active else 'ButtonShadow')
        text, index = parse_label(label)
        for dx,role in ([(0,'WindowText')] if active else [(1,'ButtonHilight'),(0,'ButtonShadow')]):
            p.text(text,x+18+dx,y+1+dx,role)
            p.fill(x+18+dx+p.font.width(text[:index]),y+13+dx,p.font.width(text[index]),1,role)
        if focused and active:outline(p,(x+17,y,p.font.width(text)+2,16),BLACK)

    def draw_content(self, p):
        current = self.controller.pending
        theme = self.controller.themes[current.name] if current else {}
        if not self.preview_session.paint(p):
            # Preview uses the same palette-bound specimen as the surrounding
            # controls. Only measured desktop pixels admit the live wallpaper.
            image = None
            if current:
                theme = self.controller.themes[current.name]
                path = theme['wallpaper']['file']
                if path not in self.preview_images:
                    try:self.preview_images[path]=GdkPixbuf.Pixbuf.new_from_file(path).scale_simple(392,332,GdkPixbuf.InterpType.NEAREST) if path else None
                    except Exception:self.preview_images[path]=None
                pixbuf = self.preview_images[path]
                if pixbuf is not None:
                    Gdk.cairo_set_source_pixbuf(getattr(p.cr,"native",p.cr), pixbuf, 16, 70)
                    image = p.cr.get_source()
            else:
                live = self.shell.wallpaper_surface(self.shell.wallpaper.name, self.shell.display_preferences.palette)
                if live is not None:
                    image = cairo.SurfacePattern(live)
                    matrix = cairo.Matrix()
                    matrix.scale(live.get_width()/392, live.get_height()/332)
                    matrix.translate(-16, -70)
                    image.set_matrix(matrix)
            if image is not None:self.frame.wallpaper(p.cr, image)
        if current:
            label="Preview of '"+self.display_name(current.name)+"'"
            p.cr.save();p.cr.rectangle(18,417,306,16);p.cr.clip()
            p.text(label,18+(306-p.font.width(label))//2,417,'WindowText')
            p.cr.restore()
        p.fill(62,37,183,17,'Window')
        label=self.display_name(current.name) if current else 'Current Windows settings'
        if self.focus_action==('theme',) and self.popup_window is None:
            p.fill(63,38,181,15,BLACK);p.fill(64,39,179,13,'Hilight')
            p.text(label,64,39,'HilightText')
        else:p.text(label,64,39,'WindowText')
        self.hit((60,35,203,21),('theme',))
        for index, (label, component) in enumerate((('Screen sa&ver','screensaver'),('Sound &events','sounds'),('&Mouse pointers','pointers'),('Desktop &wallpaper','wallpaper'),('&Icons','icons'),('&Colors','colors'),('&Font names and styles','fonts'),('Font and window si&zes','metrics'))):
            x,y=438,(186,211,235,259,284,308,332,357)[index]
            active = current is not None and component in self.controller.providers and component in theme
            selected = component in self.theme_session.mask if current is None else component in current.components
            self.draw_check(p, x, y, label, active, selected, self.focus_action == ('component',component))
            if active:self.hit((x,y,135,16),('component',component))
            else:
                reason=UNSUPPORTED.get('fonts' if component=='metrics' else component,'Select a theme first.')
                if component=='screensaver':reason='Select a theme first.' if current is None else 'Windows screen saver support is not installed on this computer.' if component not in self.controller.providers else 'This theme does not include a screen saver.'
                self.disabled.append(((x,y,135,16),reason))
        self.button(p,'&Save As...',(270,33,69,23),('save',),enabled=current is None,reason='Select Current Windows settings to save your desktop.')
        self.button(p,'&Delete',(345,33,69,23),('delete',),enabled=current is not None and not self.theme_session.is_previous(current.name),reason='Current and Previous Windows settings cannot be deleted.')
        identity=self.selected_saver()
        saver_enabled=bool(self.saver_host and identity and self.saver_host.runtime.ready(identity))
        self.button(p,'Sc&reen Saver',(434,51,134,23),('theme-saver-preview',),enabled=saver_enabled,reason='Select a theme with an available screen saver and wait for preparation to finish.')
        self.button(p,'&Pointers, Sounds, etc...',(434,81,134,23),('previews',))

    def action(self, action):
        if self.theme_session.closed:return
        if action[0]=='component':self.preview_session.refresh_current()
        if action[0]=='previews':
            from win95lx.apps.theme_previews import open_previews
            try:open_previews(self)
            except (OSError,ValueError,KeyError,RuntimeError) as error:self.error(error)
            return
        if action[0]=='theme-saver-preview':
            if self.saver_host:self.saver_host.launch('fullscreen',self.selected_saver(),self)
            return
        if action[0] in ('save','delete'):
            from win95lx.apps.theme_dialogs import choose_theme_file,confirm_theme_delete,ThemeQuestion,run_dialog,Gtk
            from win95lx.control_panel.theme_store import ThemeExistsError
            store=self.controller.store
            try:
                if action[0]=='delete':
                    current=self.controller.pending
                    if current is None or self.theme_session.is_previous(current.name):return
                    token=store.token(current.name)
                    if confirm_theme_delete(self,current.name):self.controller.delete_theme(current.name,expected=token)
                else:
                    if self.controller.pending is not None:return
                    store.directory.mkdir(parents=True,exist_ok=True)
                    path=choose_theme_file(self,store.directory,saving=True,store=store)
                    if not path:return
                    token=store.token_path(path)
                    try:self.controller.save_current(path=path)
                    except ThemeExistsError:
                        question=ThemeQuestion(self,'This theme already exists. Do you want to replace it?')
                        try:answer=run_dialog(question)==Gtk.ResponseType.YES
                        finally:question.destroy()
                        if answer:self.controller.save_current(path=path,overwrite=True,expected=token)
                self.refresh_names()
                if action[0]=='save' and self.controller.pending is not None:self.theme_session.select(self.controller.pending.name)
            except OSError as error:self.error(error)
            except (ValueError,RuntimeError) as error:self.error(error)
            self.area.queue_draw();return
        if action[0]=='caption-close':self.command('close');return
        if action[0]=='system':self.system_menu();return
        if action[0]=='minimize':self.command('minimize');return
        if action[0]=='theme':
            index=self.selected_index()
            self.popup_window=ThemeChoicePopup(self,self.logical_to_physical((60,35,203,21)),self.names,index,self.choose,max_rows=13)
            self.area.queue_draw()
            return
        if action[0]=='component':
            try:self.theme_session.toggle(action[1])
            except (OSError,ValueError,RuntimeError)as error:self.error(error);return
            self.warm_saver();self.area.queue_draw();return
        if action[0] in ('ok','apply') and self.controller.pending is None:
            if action[0]=='ok': self.destroy()
            else: self.area.queue_draw()
            return
        super().action(action)
        if action[0]=='apply' and not self.theme_session.closed:
            self.refresh_names();self.preview_session.user_selection();self.renderer_images_after_apply()

    def renderer_images_after_apply(self):
        self.preview_session.renderer.images.clear()

    def choose(self, index):
        if self.theme_session.closed:return
        self.preview_session.user_selection()
        if index == 0:
            self.controller.pending = None
        elif self.entry_keys[index]=='\x00win95lx.other':
            from win95lx.apps.theme_dialogs import choose_theme_file
            store=self.controller.store
            try:
                if store.is_default_directory:store.directory.mkdir(parents=True,exist_ok=True)
            except OSError as error:
                self.error(error);return
            path=choose_theme_file(self,store.directory,saving=False,store=store)
            if path:
                try:
                    store=self.controller.store
                    if path.parent.resolve()==store.default_directory.resolve() and path.stem in store.builtins and not path.exists():
                        store.use_directory(store.default_directory);self.controller.refresh_catalog();self.controller.select(path.stem)
                    else:self.controller.open_theme(path)
                    self.refresh_names()
                    if self.controller.pending is not None:self.theme_session.select(self.controller.pending.name)
                except OSError as error:self.error(error)
                except ValueError as error:self.error(error)
        else:
            self.theme_session.select(self.entry_keys[index])
        self.warm_saver();self.area.queue_draw()

    def key(self,window,event):
        name=Gdk.keyval_name(event.keyval)
        if self.saver_host and self.saver_host.busy and self.saver_host.session_mode=='fullscreen':
            self.saver_host.stop_preview();return True
        if self.operation is not None:
            if name=='Escape':
                self.move(*self.operation.original[:2]);self.operation=None;return True
            if name in ('Return','KP_Enter'):
                self.operation=None;return True
            if name in ARROWS:
                screen=self.get_screen();x,y,w,h=self.operation.step(*ARROWS[name],(screen.get_width(),screen.get_height()))
                self.move(x,y);return True
        if event.state&Gdk.ModifierType.MOD1_MASK and name=='space':
            self.system_menu();return True
        if event.state&Gdk.ModifierType.MOD1_MASK and name and name.casefold()=='p':
            self.action(('previews',));return True
        if event.state&Gdk.ModifierType.MOD1_MASK and name and name.casefold()=='t':
            self.focus_action=('theme',);self.area.queue_draw();return True
        if self.focus_action==('theme',) and name in ('Up','Down','Home','End') and not event.state&Gdk.ModifierType.MOD1_MASK:
            current=self.selected_index()
            index=0 if name=='Home' else len(self.names)-1 if name=='End' else min(len(self.names)-1,max(0,current+(1 if name=='Down' else -1)))
            self.choose(index);return True
        if self.focus_action==('theme',) and (name=='F4' or name=='Down' and event.state&Gdk.ModifierType.MOD1_MASK):
            self.action(('theme',));return True
        return super().key(window,event)


class ThemeSystemMenu(FontMenu):
    """Use the shared popup, with native system-menu mnemonic distinctions."""
    def key(self, window, event):
        name=Gdk.keyval_name(event.keyval)
        if name=='F4' and event.state&Gdk.ModifierType.MOD1_MASK:
            parent=self.parent;self.finish(restore_focus=False);parent.command('close');return True
        if name=='Escape' and event.state&Gdk.ModifierType.CONTROL_MASK:
            parent=self.parent;self.finish(restore_focus=False);parent.shell.key(parent.shell,event);return True
        if name=='space' and event.state&Gdk.ModifierType.MOD1_MASK:return self.finish()
        if name and len(name)==1:
            command=next((command for command,label,mnemonic,enabled in options(resizable=False,minimizable=True,maximized=False)
                          if enabled and mnemonic==name.casefold()),None)
            if command:
                index=next(index for index,row in enumerate(self.rows) if row and row[1]==('system',command))
                return self.finish(index)
        return super().key(window,event)
