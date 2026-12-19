"""Measured Plus! theme dialogs, sharing ordinary file navigation and controls."""
import math
from fnmatch import fnmatchcase
import zlib
from hashlib import sha256
from functools import lru_cache
from pathlib import Path
import cairo
from gi.repository import Gtk,Gdk,GdkPixbuf
from win95lx.apps.dialogs import FileDialog,NamespaceDropDialog,run_dialog,fixed_canvas,artwork_button,install_style,NATIVE_STYLE
from win95lx.shell.widgets import Painter
from win95lx.apps.theme_frame import RoleFrame
from win95lx.apps.file_report import FileReport, DEFAULT_WIDTHS
from win95lx.apps.file_choices import FileChoices, folder_label
from win95lx.apps.file_columns import FileColumnList, FileEntry, label as display_stem
from win95lx.assets.live_regions import LiveContext, tagged_context
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.command_button import draw_command_button,resolve_default
from win95lx.shell.window_bounds import fit_bounds

THEME_FILTERS=(('Theme Files',('*.theme',),'.theme'),)

_ROLES_SHA = '9099b720dc9b81a36a745a8ee385cfcae6b6290bb026062023e8b48dde93f614'


@lru_cache(maxsize=2)
def _planes(assets):
    # Save/Open share geometry. Each has independently measured labels.
    with (assets/'theme-dialog-roles.bin.zlib').open('rb') as stream:
        data = stream.read(16385)
    if sha256(data).hexdigest() != _ROLES_SHA:
        raise ValueError('The theme dialog color data is missing or damaged.')
    n = 426*264
    length = n*2 + 366*119
    decoder = zlib.decompressobj()
    cells = decoder.decompress(data, length+1)
    if len(cells) != length or not decoder.eof or decoder.unused_data:
        raise ValueError('Invalid theme dialog color data.')
    return cells[:n], cells[n:n*2], cells[n*2:]


def _painter(dialog, cr, font, size, title_end):
    cr = tagged_context(cr, *size, appearance.color_state)
    active = dialog.has_toplevel_focus()
    frame = dialog.role_frame
    surface = frame.surface(appearance.values['colors'], active, state=appearance.color_state)
    if isinstance(cr, LiveContext):
        dialog._qualified_palette_regions[:] = [cr.region]
        cr.register(surface, frame.coverage)
    p = Painter(cr, font)
    width, height = size
    template_width = surface.get_width()
    if template_width == 426:
        p.image(surface, 0, 0)
    else:
        p.window_frame(0, 0, width, height)
        p.fill(0, height-1, 1, 1, 'ButtonDkShadow')
        p.fill(width-1, 0, 1, 1, 'ButtonDkShadow')
        p.fill(3, 3, width-6, 18, 'ActiveTitle' if active else 'InactiveTitle')
        # Only the measured caption, disabled close command and icon belong
        # to the message template. The message and its buttons stay live.
        for x,y,w,h,origin in ((3,3,150,18,0), (width-35,0,35,22,width-template_width), (14,33,32,32,0)):
            cr.save()
            cr.rectangle(x, y, w, h)
            cr.clip()
            p.image(surface, origin, 0)
            cr.restore()
    caption = appearance.font('caption',font)
    if caption is not font or (template_width != 426 and dialog.get_title() != 'Desktop Themes'):
        cr.save()
        cr.rectangle(3, 3, title_end-3, 18)
        cr.clip()
        p.fill(3, 3, title_end-3, 18, 'ActiveTitle' if active else 'InactiveTitle')
        p.text(dialog.get_title(),5,3+max(0,(18-caption.height)//2),
               'TitleText' if active else 'InactiveTitleText',bold=caption is font,role='caption')
        cr.restore()
    return p


class ThemeFileDialog(FileDialog):
    """The native426×264 Plus profile of the shared common file dialog.

    Filesystem operations remain the shared implementation. Save confirmation
    belongs to ThemeStore, which rechecks an identity token after the prompt.
    """
    def __init__(self,parent,folder,*,saving=True,store=None):
        self.file_popup = None
        self.columns=None;self.selection_path=None
        self.theme_parent=parent;self.store=store
        self._qualified_palette_regions=[]
        super().__init__(parent,Path(folder),THEME_FILTERS,saving,'Untitled' if saving else '*.Theme')
        self.set_title('Save Theme' if saving else 'Open Theme')
        self.set_position(Gtk.WindowPosition.NONE)
        self.connect('map-event',self.place_native)
        for signal in ('unmap','destroy','focus-out-event'):
            self.connect(signal,self.cancel_transient)

    def cancel_transient(self, *_):
        if self.file_popup:
            self.file_popup.finish()
        if self.columns:
            self.columns.end()
        return False

    def field(self, name):
        return next(b for b,_ in self.buttons if b.get_accessible().get_name() == name)

    def choose_field(self, button, folder):
        if self.file_popup is not None:
            self.file_popup.finish()
            return
        rect = next(r for b,r in self.buttons if b is button)
        FileChoices(self,button,rect,folder)

    def press_field(self, button, event, folder):
        if event.button != 1:
            return False
        # Both lists open on button down. A held drag can select a row
        # without a second press. Keep keyboard activation on clicked.
        if event.type == Gdk.EventType.BUTTON_PRESS:
            self.choose_field(button, folder)
            if self.file_popup:
                self.file_popup.opening = True
        return True

    def folder_menu(self, button):
        self.choose_field(button,True)

    def type_menu(self, button):
        self.choose_field(button,False)

    def next_field(self, back):
        controls = [self.field('Folder'), self.field('Up One Level'), self.columns, self.filename,
                    self.field('File type'), self.field('Save' if self.saving else 'Open'), self.field('Cancel')]
        current = self.get_focus()
        first = controls.index(current) if current in controls else 1
        target = controls[(first+(-1 if back else 1))%len(controls)]
        target.grab_focus()
        if target is self.filename:
            target.select_region(0,-1)

    def place_native(self,*_):
        owner=self.theme_parent;left,top=owner.get_position()
        offset=getattr(owner,'body_offset',0)
        screen=self.get_screen();x,y,_,_=fit_bounds((left+3,top+22+offset,426,264),(screen.get_width(),screen.get_height()),resizable=False)
        self.move(x,y);self.get_window().focus(Gdk.CURRENT_TIME)
        self.filename.grab_focus();self.filename.select_region(0,-1);return False

    def build_native(self,path,name):
        assets=self.theme_parent.assets
        image=cairo.ImageSurface.create_from_png(str(assets/('theme-file-save-frame.png' if self.saving else 'theme-file-open-frame.png')))
        self.role_frame=RoleFrame(image,(426,264),_planes(assets)[0 if self.saving else 1])
        self.folder_art=cairo.ImageSurface.create_from_png(str(assets/'fonts-add-icons.png'))
        self.native_art=(assets,image,self.theme_parent.shell.font)
        super().build_native(path,name)
        self.fixed.set_size_request(426,264);self.canvas.set_size_request(426,264);self.set_default_size(426,264)
        self.fixed.move(self.filename,86,203)
        for child in self.fixed.get_children():
            if isinstance(child,Gtk.ScrolledWindow):
                child.set_size_request(404,134)
                child.set_no_show_all(True);child.hide()
        revised=[]
        for button,rect in self.buttons:
            label=button.get_accessible().get_name()
            rect={'Folder':(78,27,207,22),'Save':(336,201,75,23),'Open':(336,201,75,23),'Cancel':(336,230,75,23),'File type':(84,227,233,21)}.get(label,rect)
            if label in ('List','Details'):button.set_focus_on_click(False)
            if label in ('Folder','File type'):
                button.connect('button-press-event', self.press_field, label=='Folder')
            self.fixed.move(button,rect[0],rect[1]);button.set_size_request(*rect[2:]);revised.append((button,rect))
        self.buttons=revised
        icon=assets/'cpl-themes-16.png'
        if icon.is_file():self.file_icons[False]=GdkPixbuf.Pixbuf.new_from_file(str(icon))
        self.change_folder(path)
        self.columns=FileColumnList(self,self.native_art[2])
        self.fixed.put(self.columns,11,57)
        self.columns.show()
        self.file_entry=FileEntry(self.filename,self.native_art[2])
        self.filename.connect('changed', self.entry_changed)

    def file_icon_for(self,path,directory):
        if not directory and path.suffix.casefold()==".theme":
            return self.file_icons.get(False)
        return super().file_icon_for(path,directory)

    def entry_changed(self,*_):
        self.selection_path=None

    def set_details(self,enabled):
        if self.details == enabled:return
        self.columns.end()
        self.details = enabled
        self.columns.report = FileReport(self.columns) if enabled else None
        self.columns.queue_draw()
        self.canvas.queue_draw()

    def select_file(self,selection):
        model,it=selection.get_selected()
        self.selection_path=None
        if it is not None and not model[it][2]:
            self.filename.set_text(display_stem(model[it]))
            self.filename.set_position(0)
            self.selection_path=Path(model[it][1])

    def activate_row(self,view,row,column):
        if self.files[row][2]:
            self.change_folder(Path(self.files[row][1]))
        else:
            self.select_file(view.get_selection())
            self.accept()

    def change_folder(self,folder,wildcard=None):
        previous = self.folder
        super().change_folder(folder,wildcard)
        if self.feedback.get_text():
            # A location may disappear between showing and selecting it.
            # Keep the displayed list, selection and widths intact on failure.
            if previous is not None:
                return
            error = self.feedback.get_text()
            super().change_folder(Path.home())
            self.feedback.set_text(error)
        if self.columns and self.folder != previous:
            self.columns.column_widths = DEFAULT_WIDTHS
        self.selection_path=None
        if self.folder is not None and self.store is not None and self.folder==self.store.default_directory.resolve():
            present={row[0].casefold()for row in self.files}
            from win95lx.control_panel.theme_store import ThemeStore
            try:
                definitions = ThemeStore(self.store.default_directory,self.store.builtins).catalog()
            except (OSError, ValueError):
                # The physical directory is still usable. A malformed catalog
                # must not reveal hidden built-ins or strand the modal owner.
                self.feedback.set_text('The theme catalog could not be read.')
                definitions = ()
            for name in definitions:
                filename=name+'.theme'
                if wildcard and not fnmatchcase(filename.casefold(), wildcard.casefold()):continue
                if filename.casefold()not in present:
                    self.files.append((filename,str(self.folder/filename),False,self.file_icons.get(False),''))
            self.files.set_sort_column_id(0,Gtk.SortType.ASCENDING)
        self.folder_title = folder_label(self, self.folder) if self.folder else ''
        if self.columns:self.columns.reload()

    def draw_native(self,widget,context):
        _,_,font=self.native_art;p=_painter(self,context,font,(426,264),384)
        if self.columns:self.columns.lip(p)
        held = self.field('Details').get_state_flags() & Gtk.StateFlags.ACTIVE
        if self.details or held:
            # Move the existing stock List/Details glyphs by one pixel, just
            # as the two toolbar faces exchange their checked state.
            image=self.role_frame.surface(appearance.values['colors'], self.has_toplevel_focus(),state=appearance.color_state)
            for x,down in ((355,False),(378,True)):
                if x==355 and not self.details:
                    continue
                light='ButtonDkShadow' if down else 'ButtonHilight'
                dark='ButtonHilight' if down else 'ButtonDkShadow'
                p.fill(x,27,23,22,'ButtonFace')
                p.fill(x,27,22,1,light);p.fill(x,27,1,21,light)
                p.fill(x+22,27,1,22,dark);p.fill(x,48,23,1,dark)
                if down:
                    p.fill(x+1,28,20,1,'ButtonShadow');p.fill(x+1,28,1,19,'ButtonShadow')
                else:
                    p.fill(x+21,28,1,20,'ButtonShadow');p.fill(x+1,47,21,1,'ButtonShadow')
                delta=1 if down else -1
                p.cr.save();p.cr.rectangle(x+3,31,17,16);p.cr.clip()
                p.image(image,delta,delta);p.cr.restore()
        chooser = self.file_popup
        folder = self.folder_title
        sprite = 1
        if chooser and chooser.folder:
            folder, _, _, sprite = chooser.rows[chooser.location]
        folder_focus = self.field('Folder').has_focus() and chooser is None
        p.cr.save();p.cr.rectangle(84,30,16,16);p.cr.clip()
        # SHELL32 icon 15, second 16px cell of the existing Add Fonts atlas.
        draw = p.selected_image if folder_focus else p.image
        draw(self.folder_art,84-16*sprite,30);p.cr.restore()
        p.cr.save();p.cr.rectangle(102,29,165,18);p.cr.clip()
        if folder_focus:
            width = font.width(folder)
            p.fill(103,30,width+2,16,'WindowText')
            p.fill(104,31,width,14,'Hilight')
        p.text(folder,104,31,'HilightText' if folder_focus else 'WindowText');p.cr.restore()
        if any(self.field(name).has_focus() for name in ('Up One Level','List','Details','Create New Folder')):
            for button,rect in self.buttons:
                if button.has_focus():
                    x,y,w,h = rect
                    for dx in range(2,w-2,2):
                        p.fill(x+dx,y+2,1,1,'WindowText');p.fill(x+dx,y+h-3,1,1,'WindowText')
                    for dy in range(2,h-2,2):
                        p.fill(x+2,y+dy,1,1,'WindowText');p.fill(x+w-3,y+dy,1,1,'WindowText')
        for button,_ in self.buttons:
            if chooser is None and button.has_focus() and button.get_accessible().get_name()=='File type':
                p.fill(87,230,211,15,'WindowText')
                p.fill(88,231,209,13,'Hilight')
                p.text(self.filters[self.type_index][0],88,231,'HilightText')
        if chooser and chooser.opening:
            y = chooser.rect[1]
            x = 267 if chooser.folder else 299
            y += 2
            p.fill(x,y,16,17,'ButtonShadow')
            p.fill(x+1,y+1,14,15,'ButtonFace')
            for j in range(4):
                p.fill(x+5+j,y+7+j,7-2*j,1,'ButtonText')
        commands={}
        for button,rect in self.buttons:
            label=button.get_accessible().get_name()
            if label in('Save','Open','Cancel'):commands[label]=button
        focused=next((name for name,button in commands.items()if button.has_focus()),None)
        default=focused or('Save'if self.saving else'Open')
        for button,rect in self.buttons:
            label=button.get_accessible().get_name()
            if label in commands:
                p.fill(rect[0]-1,rect[1]-1,rect[2]+2,rect[3]+2,'ButtonFace')
                draw_command_button(p,{'Save':'&Save','Open':'&Open','Cancel':'Cancel'}[label],rect,font=appearance.font('message',p.font),default=label==default,focused=button.has_focus(),pressed=bool(button.get_state_flags()&Gtk.StateFlags.ACTIVE))
        return False

    def accept(self):
        name = self.filename.get_text().strip()
        if name.startswith('~') and self.selection_path is None:
            try:
                Path(name).expanduser()
            except RuntimeError:
                self.feedback.set_text('That home folder could not be found.')
                return
        if self.selection_path is not None and self.selection_path.parent==self.folder:
            candidate=self.selection_path
            if self.saving or candidate.is_file() or (self.store is not None and
                    self.folder==self.store.default_directory.resolve() and candidate.stem in self.store.builtins):
                self.path=candidate;self.response(Gtk.ResponseType.OK);return
        if not self.saving:
            name=self.filename.get_text().strip()
            if self.folder is not None and name and not any(c in name for c in "*?"):
                possible=self.folder/Path(name)
                if not possible.suffix and not possible.exists():
                    if possible.with_suffix(".theme").is_file():
                        self.path=possible.with_suffix(".theme");self.response(Gtk.ResponseType.OK);return
            candidate=self.folder/ self.filename.get_text().strip() if self.folder is not None else None
            if candidate is not None and self.store is not None and self.folder==self.store.default_directory.resolve() and candidate.stem in self.store.builtins and not candidate.exists():
                self.path=candidate;self.response(Gtk.ResponseType.OK);return
            return super().accept()
        name=self.filename.get_text().strip()
        if not name or self.folder is None:return
        candidate=self.folder/Path(name).expanduser()
        if candidate.is_dir():self.change_folder(candidate);return
        if not candidate.suffix:candidate=candidate.with_suffix('.theme')
        if not candidate.parent.is_dir():self.feedback.set_text('Choose an existing folder and a theme name.');return
        self.path=candidate;self.response(Gtk.ResponseType.OK)

    def handle_key(self,dialog,event):
        name=Gdk.keyval_name(event.keyval)or''
        if self.file_popup is not None:
            return self.file_popup.key(event)
        report = self.columns.report
        if report and report.resizing is not None:
            if name == 'Escape':
                report.cancel_resize()
                self.response(Gtk.ResponseType.CANCEL)
            return True
        if name in ('Tab','ISO_Left_Tab'):
            self.next_field(bool(event.state & Gdk.ModifierType.SHIFT_MASK))
            return True
        alt = bool(event.state & Gdk.ModifierType.MOD1_MASK)
        if name == 'F4' and not (alt or event.state & Gdk.ModifierType.CONTROL_MASK):
            self.folder_menu(self.field('Folder'))
            return True
        if alt:
            if name.casefold()=='n':
                self.filename.grab_focus();self.filename.select_region(0,-1);return True
            if name.casefold() in ('i','t'):
                self.field('Folder' if name.casefold()=='i' else 'File type').grab_focus()
                return True
            if name.casefold()==('s' if self.saving else 'o'):
                self.accept();return True
        focus = self.get_focus()
        toolbar = [self.field(k) for k in ('Up One Level','Create New Folder','List','Details')]
        if focus in toolbar and name in ('Right','Left'):
            toolbar[(toolbar.index(focus)+(1 if name=='Right' else -1)) % len(toolbar)].grab_focus()
            return True
        if focus in (self.field('Folder'),self.field('File type')):
            if (not alt and name == 'space') or (alt and name in ('Down','Up')):
                self.choose_field(focus,focus is self.field('Folder'))
                return True
            if name in ('Return','KP_Enter'):
                self.accept()
                return True
        if self.columns.has_focus() and self.columns.navigate(event):return True
        if self.filename.has_focus() and self.file_entry.key(event):return True
        return super().handle_key(dialog,event)


def choose_theme_file(parent,folder,*,saving=True,store=None):
    dialog=ThemeFileDialog(parent,folder,saving=saving,store=store)
    try:return dialog.path if run_dialog(dialog)==Gtk.ResponseType.OK else None
    finally:dialog.destroy()


class ThemeQuestion(NamespaceDropDialog):
    """Native MB_YESNO geometry; Escape/Close do not invent a Cancel response."""
    def __init__(self,parent,text,*,title='Desktop Themes',default=Gtk.ResponseType.YES):
        super().__init__(title=title,transient_for=parent,modal=True)
        self.set_decorated(False);self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        self._qualified_palette_regions=[]
        self.assets=parent.assets;self.dialog_assets=self.assets;self.font=parent.shell.font
        message=appearance.font('message',self.font)
        width=max(260,min(600,message.width(text)+75));text_width=width-75
        self.lines=[]
        for paragraph in text.splitlines():
            line=''
            words=[]
            for word in paragraph.split():
                piece=''
                for char in word:
                    if piece and message.width(piece+char)>text_width:words.append(piece);piece=''
                    piece+=char
                if piece:words.append(piece)
            for word in words:
                value=(line+' '+word).strip()
                if line and message.width(value)>text_width:self.lines.append(line);line=word
                else:line=value
            self.lines.append(line)
        body=max(32,len(self.lines)*message.height+2);height=33+body+17+23+14
        self.size=(width,height);self.text=text;self.body=body;self.selected=default
        self.frame=cairo.ImageSurface.create_from_png(str(self.assets/'theme-delete-frame.png'))
        self.role_frame=RoleFrame(self.frame,(366,119),_planes(self.assets)[2])
        self.controls=[];self.button_y=height-37
        # Native message box uses the dialog's6px horizontal font base.
        du=math.ceil((width-6)/1.5);left=3+math.floor(((du-104)/2)*1.5+.5)
        fixed,self.canvas=fixed_canvas(self,width,height,self.draw)
        install_style(self,NATIVE_STYLE)
        for label,response,x in (('&Yes',Gtk.ResponseType.YES,left),('&No',Gtk.ResponseType.NO,left+81)):
            button=artwork_button(fixed,self.canvas,label.replace('&',''),(x,self.button_y,75,23),lambda _b,r=response:self.response(r))
            button.connect('notify::has-focus',lambda b,_pspec,r=response:self.focused(b,r));self.controls.append((label,response,button,x))
        self.connect('key-press-event',self.key);self.get_content_area().show_all()
        self.connect('map-event',lambda *_:self.focus_default())
        for _,response,button,_ in self.controls:
            if response==default:button.grab_focus()

    def focus_default(self):
        for _,response,button,_ in self.controls:
            if response==self.selected:button.grab_focus()
        return False

    def focused(self,button,response):
        if button.has_focus():self.selected=response;self.canvas.queue_draw()

    def draw(self,_area,cr):
        width,height=self.size
        p=_painter(self,cr,self.font,self.size,width-35)
        message=appearance.font('message',self.font)
        top=33+math.ceil((self.body-(len(self.lines)*message.height+2))/2)
        for index,line in enumerate(self.lines):p.text(line,62,top+index*message.height,'WindowText',role='message')
        for label,response,button,x in self.controls:
            draw_command_button(p,label,(x,self.button_y,75,23),font=message,default=response==self.selected,focused=button.has_focus(),pressed=bool(button.get_state_flags()&Gtk.StateFlags.ACTIVE))
        return False

    def key(self,_dialog,event):
        name=Gdk.keyval_name(event.keyval)or''
        if name=='Escape'or name=='F4'and event.state&Gdk.ModifierType.MOD1_MASK:return True
        if name in('Return','KP_Enter'):self.response(self.selected);return True
        if name.casefold()in('y','n'):self.response(Gtk.ResponseType.YES if name.casefold()=='y'else Gtk.ResponseType.NO);return True
        return False


def confirm_theme_delete(parent,name):
    dialog=ThemeQuestion(parent,"Are you sure you want to delete the '"+name+"' theme?")
    try:return run_dialog(dialog)==Gtk.ResponseType.YES
    finally:dialog.destroy()
