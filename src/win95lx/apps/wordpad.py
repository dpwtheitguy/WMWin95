"""WordPad-style GTK editor with plain text and a small RTF format."""
import argparse
import os
import re
import tempfile
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from win95lx.control_panel.wordpad_colors import draw_toolbar_button_border


@dataclass(frozen=True)
class Style:
    bold: bool = False
    italic: bool = False
    underline: bool = False
    half_points: int = 20


@dataclass(frozen=True)
class Run:
    text: str
    style: Style = Style()


@dataclass
class Group:
    style: Style = Style(half_points=24)
    skip: bool = False
    unicode_fallback: int = 1


TOKEN = re.compile(
    r"\\(?:(?P<word>[a-zA-Z]+)(?P<parameter>-?\d+)? ?"
    r"|'(?P<hex>[0-9a-fA-F]{2})|(?P<symbol>.))"
    r"|(?P<brace>[{}])|(?P<text>[^\\{}]+)",
    re.S,
)
HIDDEN_GROUPS = {
    'fonttbl', 'colortbl', 'stylesheet', 'info', 'pict', 'object',
    'filetbl', 'listtable', 'listoverridetable', 'generator',
    'header', 'headerl', 'headerr', 'footer', 'footerl', 'footerr',
    'fldinst', 'datastore', 'themedata',
}
TEXT_CONTROLS = {
    'par': '\n', 'line': '\n', 'tab': '\t', 'emdash': '\u2014',
    'endash': '\u2013', 'lquote': '\u2018', 'rquote': '\u2019',
    'ldblquote': '\u201c', 'rdblquote': '\u201d', 'bullet': '\u2022',
}
TEXT_SYMBOLS = {'{': '{', '}': '}', '\\': '\\', '~': '\u00a0', '_': '\u2011'}
ATTRIBUTES = {'b': 'bold', 'i': 'italic', 'ul': 'underline'}


def read_rtf(data):
    """Read text, character emphasis and size from Windows ANSI/Unicode RTF."""
    source = data.decode('latin-1').strip()
    if not source.startswith('{\\rtf'):
        raise ValueError('The file does not begin with an RTF header.')
    groups = []
    group = Group()
    chunks = []
    fallback = 0
    position = 0

    def emit(text):
        nonlocal fallback
        if group.skip or not text:
            return
        if fallback:
            consumed = min(fallback, len(text))
            fallback -= consumed
            text = text[consumed:]
        if text:
            if chunks and chunks[-1][0] == group.style:
                chunks[-1][1].append(text)
            else:
                chunks.append((group.style, [text]))

    while position < len(source):
        match = TOKEN.match(source, position)
        if not match:
            raise ValueError('The RTF file contains an incomplete escape.')
        position = match.end()
        brace, word, parameter, hex_byte, symbol, text = (
            match[name] for name in ('brace', 'word', 'parameter', 'hex', 'symbol', 'text')
        )
        value = int(parameter) if parameter is not None else None
        if brace == '{':
            groups.append(group)
            group = replace(group)
        elif brace == '}':
            if not groups:
                raise ValueError('The RTF file has an unmatched group.')
            group = groups.pop()
            if not groups and position != len(source):
                raise ValueError('Unexpected data after the RTF document.')
        elif word == 'bin':
            if value is None or value < 0 or position + value > len(source):
                raise ValueError('Invalid binary data in the RTF file.')
            position += value
        elif symbol == '*' or word in HIDDEN_GROUPS:
            group.skip = True
        elif group.skip:
            continue
        elif word == 'u' and value is not None:
            fallback = 0
            emit(chr(value & 0xffff))
            fallback = group.unicode_fallback
        elif word == 'uc' and value is not None:
            group.unicode_fallback = max(0, value)
        elif word in ATTRIBUTES:
            group.style = replace(group.style, **{ATTRIBUTES[word]: value != 0})
        elif word == 'ulnone':
            group.style = replace(group.style, underline=False)
        elif word == 'fs' and value is not None and 2 <= value <= 326:
            group.style = replace(group.style, half_points=value)
        elif word == 'plain':
            group.style = Style(half_points=24)
        elif word in TEXT_CONTROLS:
            emit(TEXT_CONTROLS[word])
        elif hex_byte:
            emit(bytes.fromhex(hex_byte).decode('cp1252', errors='replace'))
        elif symbol in TEXT_SYMBOLS:
            emit(TEXT_SYMBOLS[symbol])
        elif text:
            emit(text.replace('\r', '').replace('\n', '').encode('latin-1')
                 .decode('cp1252', errors='replace'))

    if groups:
        raise ValueError('The RTF document ends before its last group is closed.')
    return [
        Run(''.join(parts).encode('utf-16-le', errors='surrogatepass')
            .decode('utf-16-le', errors='replace'), style)
        for style, parts in chunks
    ]


def escape_rtf(text):
    escaped = []
    for char in text:
        if char in '\\{}':
            escaped.append('\\' + char)
        elif char == '\n':
            escaped.append(r'\par ' + '\n')
        elif char == '\t':
            escaped.append(r'\tab ')
        elif ' ' <= char <= '~':
            escaped.append(char)
        else:
            encoded = char.encode('utf-16-le')
            for offset in range(0, len(encoded), 2):
                value = int.from_bytes(encoded[offset:offset + 2], 'little', signed=True)
                escaped.append(f'\\u{value}?')
    return ''.join(escaped)


def write_rtf(runs):
    pieces = [r'{\rtf1\ansi\ansicpg1252\uc1\deff0{\fonttbl{\f0 Times New Roman;}}\f0 ']
    for run in runs:
        style = run.style
        controls = f'\\fs{style.half_points}\\b{int(style.bold)}\\i{int(style.italic)}\\ul{int(style.underline)} '
        pieces.append(controls + escape_rtf(run.text))
    return (''.join(pieces) + '}\n').encode('ascii')


def atomic_write(path, data):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            file.write(data)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


CSS = b"""
.win95-wordpad {
    background-color: #c0c0c0; color: #000000;
    font-family: "MS Sans Serif", "Liberation Sans", sans-serif; font-size: 11px;
}
.win95-wordpad menubar, .win95-wordpad .toolbar, .win95-wordpad .status {
    background: #c0c0c0; color: #000000;
}
.win95-wordpad menubar { padding: 0; min-height: 19px; }
.win95-wordpad menubar > menuitem { padding: 0 6px; min-height: 19px; }
.win95-wordpad .toolbar {
    border-top: 1px solid white; border-bottom: 1px solid #808080; padding: 3px 5px;
}
.win95-wordpad .toolbar button, .win95-wordpad .toolbar entry {
    color: #000000; border-radius: 0;
    border: 1px solid; border-color: white #404040 #404040 white;
    min-height: 18px; min-width: 0; padding: 0 2px; box-shadow: none;
}
.win95-wordpad .toolbar button { background: #c0c0c0; }
.win95-wordpad .toolbar button:checked, .win95-wordpad .toolbar button:active {
    background: #c0c0c0; border-color: #404040 white white #404040;
}
.win95-wordpad .toolbar entry { background: white; border-color: #404040 white white #404040; }
.win95-wordpad .toolbar .wordpad-family button { background: white; }
.win95-wordpad .toolbar .wordpad-family arrow { background: #c0c0c0; }
.win95-wordpad textview, .win95-wordpad textview text {
    background: white; color: black; font-family: "Times New Roman", "Liberation Serif", serif;
    font-size: 10pt;
}
.win95-wordpad textview text selection { background: #000080; color: white; }
.win95-wordpad .status { border-top: 1px solid #808080; padding: 0 3px; }

.win95-wordpad .wordpad-files { padding-left: 6px; padding-right: 6px; }
.win95-wordpad .wordpad-format { padding-left: 4px; padding-right: 4px; }
.win95-wordpad .toolbar button.wordpad-command {
    border: 0; padding: 0; margin: 0;
    min-width: 23px; min-height: 22px; background: #c0c0c0; box-shadow: none;
}
.win95-wordpad .toolbar button.wordpad-command:disabled { opacity: 1; }
.win95-wordpad .toolbar button.wordpad-command:disabled drawingarea { opacity: 1; }

.win95-wordpad .wordpad-native-field button, .win95-wordpad .wordpad-native-field entry {
    min-height: 0; min-width: 0; padding: 0; border: 0; box-shadow: none;
}
.win95-wordpad scrolledwindow.wordpad-editor {
    border: 1px solid; border-color: #000 #c0c0c0 #c0c0c0 #000;
    border-radius: 0; padding: 0; box-shadow: none; border-bottom-width: 0;
}
.win95-wordpad .wordpad-editor-frame {
    border: 1px solid; border-top-width: 0;
    border-color: #808080 #fff #c0c0c0 #808080;
    border-radius: 0; padding: 0; box-shadow: none;
}
"""


def build_window(assets=None):
    import gi
    gi.require_version('Gdk', '3.0')
    gi.require_version('Gtk', '3.0')
    gi.require_version('PangoCairo', '1.0')
    try:
        gi.require_foreign('cairo')
        ruler_available = True
    except ImportError:
        ruler_available = False
    from gi.repository import Gdk, Gtk, Pango, PangoCairo
    import cairo
    from win95lx.assets.bitmap import BitmapFont
    from win95lx.shell.widgets import Painter, FACE, widget_painter
    from win95lx.shell.accessories import SCROLLBAR_STYLE,style_scrollbars
    from win95lx.recent_documents import record_document
    from win95lx.apps.dialogs import SAVE_CHANGES, about_dialog, choose_file, message_box, run_dialog

    class WordPad(Gtk.Window):
        def __init__(self):
            super().__init__()
            self.set_default_size(610, 420)
            self.get_style_context().add_class('win95-wordpad')
            self.win95_caption_font_role=True
            self.win95_caption_metrics_role=True
            self.win95_role_frame=True
            self.win95_frame_spacing=1
            self.win95_caption_spacer_role=True
            provider = Gtk.CssProvider()
            provider.load_from_data(CSS+SCROLLBAR_STYLE)
            Gtk.StyleContext.add_provider_for_screen(
                self.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )
            self.accelerators = Gtk.AccelGroup()
            self.add_accel_group(self.accelerators)
            self.path = None
            self._art_images={};self._theme_art=None;self._theme_art_index={}
            self._control_font=BitmapFont((assets/'ms-sans-serif-8.fnt').read_bytes())if assets else None
            from win95lx.control_panel.theme_appearance import appearance
            self._combo_scroll_width=appearance.values['metrics']['scroll_width']
            self.win95_combo_metrics_qualified=self._combo_scroll_width in (13,16)
            self.load_theme_art()
            from win95lx.control_panel.palette_icon import load_caption_icon
            self._caption_icon=load_caption_icon(assets)
            self.external_rtf = None
            self.style_tags = {}
            self.tag_styles = {}
            self.pending_style = Style()
            self.loading = False
            self.syncing = False
            self.undo_stack = []
            self.before_edit = None
            self.saved = []
            self.buffer = Gtk.TextBuffer()
            self.clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
            self.view = Gtk.TextView(buffer=self.buffer)
            self.view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
            self.view.set_left_margin(8)
            self.view.set_right_margin(8)
            self.view.set_top_margin(6)
            self.view.set_bottom_margin(6)
            self.buffer.connect('begin-user-action', self.begin_edit)
            self.buffer.connect('end-user-action', self.end_edit)
            self.buffer.connect_after('insert-text', self.style_inserted_text)

            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            self.add(box)
            bar = Gtk.MenuBar()
            self.menubar=bar
            bar.get_style_context().add_class('wordpad-menubar')
            self.add_menu(bar, '_File', (
                ('_New', '<Control>n', self.new),
                ('_Open...', '<Control>o', self.open_dialog),
                ('_Save', '<Control>s', self.save),
                ('Save _As...', '<Control><Shift>s', self.save_as),
                None, ('E_xit', '<Alt>F4', self.close),
            ))
            self.add_menu(bar, '_Edit', (
                ('_Undo', '<Control>z', self.undo), None,
                ('Cu_t', '<Control>x', lambda: self.buffer.cut_clipboard(self.clipboard, True)),
                ('_Copy', '<Control>c', lambda: self.buffer.copy_clipboard(self.clipboard)),
                ('_Paste', '<Control>v', lambda: self.buffer.paste_clipboard(self.clipboard, None, True)),
                None, ('Select _All', '<Control>a', self.select_all),
            ))
            self.add_menu(bar, '_View', (
                ('_Toolbar', '', lambda: self.toggle_widget(files)),
                ('_Format Bar', '', lambda: self.toggle_widget(formatting)),
                ('_Ruler', '', lambda: self.toggle_widget(ruler)),
            ))
            self.add_menu(bar, '_Insert', (
                ('_Date and Time', '', self.insert_datetime),
            ))
            self.add_menu(bar, 'F_ormat', (
                ('_Bold', '<Control>b', lambda: self.toggle_format('bold')),
                ('_Italic', '<Control>i', lambda: self.toggle_format('italic')),
                ('_Underline', '<Control>u', lambda: self.toggle_format('underline')),
            ))
            self.add_menu(bar, '_Help', (
                ('_About WordPad', None, self.about),
            ))
            from win95lx.control_panel.menu_typography import install_wordpad_headings
            if self._control_font:install_wordpad_headings(bar,self._control_font)
            box.pack_start(bar, False, False, 0)

            files = self.toolbar(box)
            files.get_style_context().add_class('wordpad-files')
            self.style_toolbar_band(files,299,bottom_extent=520)
            self.command_buttons = {}
            for icon, label, callback, gap in (
                ('new', 'New', self.new, 0), ('open', 'Open', self.open_dialog, 0),
                ('save', 'Save', self.save, 0), ('print', 'Print', None, 8),
                ('preview', 'Print Preview', None, 0), ('find', 'Find', None, 8),
                ('cut', 'Cut', lambda: self.buffer.cut_clipboard(self.clipboard, True), 8),
                ('copy', 'Copy', lambda: self.buffer.copy_clipboard(self.clipboard), 0),
                ('paste', 'Paste', lambda: self.buffer.paste_clipboard(self.clipboard, None, True), 0),
                ('undo', 'Undo', self.undo, 0),
                ('datetime', 'Date and Time', self.insert_datetime, 8),
            ):
                button = self.toolbar_button(icon, label)
                button.set_margin_start(gap)
                button.set_sensitive(callback is not None)
                if callback:
                    button.connect('clicked', lambda _, function=callback: function())
                files.pack_start(button, False, False, 0)
                self.command_buttons[icon] = button

            formatting = self.toolbar(box)
            formatting.get_style_context().add_class('wordpad-format')
            self.style_toolbar_band(formatting,520,top_extent=520)
            family = Gtk.ComboBoxText()
            family.get_style_context().add_class('wordpad-family')
            family.append_text('Times New Roman')
            family.set_active(0)
            family.set_size_request(239, 21)
            formatting.pack_start(self.native_combo(family,'family-field',240,lambda:'Times New Roman'),False,False,0)
            self.size = Gtk.ComboBoxText.new_with_entry()
            self.point_sizes=(8,9,10,11,12,14,16,18,20,22,24,26,28,36,48,72)
            for points in self.point_sizes:
                self.size.append_text(str(points))
            self.size.set_size_request(49,21)
            self.size.get_child().set_width_chars(3)

            self.size.set_tooltip_text('Font size in points')
            self.size.connect('changed', self.size_changed)
            self.size.get_child().connect('activate', self.size_entered)
            self.size.get_child().connect('focus-out-event', self.size_entered)
            size_control=self.native_combo(self.size,'size-field',50,lambda:self.size.get_child().get_text())
            size_control.set_margin_start(8)
            size_control.set_margin_end(10)
            formatting.pack_start(size_control,False,False,0)
            self.format_buttons = {}
            for attribute in ('bold', 'italic', 'underline'):
                button = self.toolbar_button(attribute, attribute.capitalize(), toggle=True)
                button.connect('toggled', self.format_toggled, attribute)
                formatting.pack_start(button, False, False, 0)
                self.format_buttons[attribute] = button
            for icon, label, gap in (
                ('color', 'Text Color', 0), ('left', 'Align Left', 8),
                ('center', 'Center', 0), ('right', 'Align Right', 0),
                ('bullets', 'Bullets', 8),
            ):
                button = self.toolbar_button(icon, label)
                button.set_sensitive(False)
                button.set_margin_start(gap)
                formatting.pack_start(button, False, False, 0)

            ruler = Gtk.DrawingArea() if ruler_available else Gtk.Box()
            self.ruler = ruler
            ruler_path=assets/'wordpad-native-ruler.png'if assets else None
            self.ruler_image=self.art_image(ruler_path.name)if ruler_path and ruler_path.is_file()else None
            ruler.set_size_request(-1, 23)
            if ruler_available:
                ruler.connect('draw', self.draw_ruler)
            box.pack_start(ruler, False, False, 0)

            viewport = Gtk.ScrolledWindow()
            viewport.set_overlay_scrolling(False)
            viewport.set_shadow_type(Gtk.ShadowType.NONE)
            viewport.get_style_context().add_class('wordpad-editor')
            viewport.add(self.view)
            style_scrollbars(viewport)
            editor_frame=Gtk.Frame(shadow_type=Gtk.ShadowType.NONE)
            editor_frame.get_style_context().add_class('wordpad-editor-frame')
            editor_frame.add(viewport)
            edge_path=assets/'wordpad-native-editor-top.png' if assets else None
            edge=self.art_image(edge_path.name)if edge_path and edge_path.is_file()else None
            def editor_edge(widget,context):
                from win95lx.control_panel.wordpad_colors import draw_editor_bottom,draw_editor_side
                width,height=widget.get_allocated_width(),widget.get_allocated_height()
                if edge is not None:
                    extent=edge.get_height()
                    index=self._theme_art_index.get(edge_path.name)
                    if index is not None:
                        frame=self._theme_art.current[index]
                        extent=max(extent,*(sprite.y+sprite.surface.get_height()for sprite in frame.extras))if frame.extras else extent
                    p=widget_painter(widget,context,self._control_font,indexed_art=True,
                        bounds=(0,0,width,min(height,extent)))
                    self.paint_art(p,edge_path.name,edge)
                top=min(height-1,edge.get_height()if edge is not None else 0)
                if height-1>top and width>=3:
                    for x,w,right in ((0,1,False),(width-2,2,True)):
                        p=widget_painter(widget,context,self._control_font,bounds=(x,top,w,height-1-top))
                        draw_editor_side(p,width,top,height-1-top,right=right)
                p=widget_painter(widget,context,self._control_font,bounds=(0,height-1,width,1))
                draw_editor_bottom(p,width,height-1)
                return False
            editor_frame.connect_after('draw',editor_edge)
            box.pack_start(editor_frame,True,True,0)
            self.view.set_left_margin(9)
            self.status=Gtk.Box()
            self.status_label=Gtk.Label(label='For Help, press F1',xalign=0)
            self.status_label.set_opacity(0)
            self.status.pack_start(self.status_label,True,True,0)
            self.status.set_size_request(-1,18)
            self.status.get_style_context().add_class('status')
            self.status.get_accessible().set_name('For Help, press F1')
            if self._control_font:
                from win95lx.control_panel.status_bar import draw_wordpad_status
                def status_draw(widget,context):
                    draw_wordpad_status(widget_painter(widget,context,self._control_font),self.status_label.get_text(),widget.get_allocated_width())
                    return False
                self.status.connect_after('draw',status_draw)
            else:self.status_label.set_opacity(1)
            box.pack_start(self.status, False, False, 0)
            self.set_focus(self.view)
            self.sync_formatting()
            self.buffer.connect('mark-set', self.mark_moved)
            self.connect('delete-event', lambda *_: not self.confirm_discard())
            self.update_title()
            self.buffer.connect('mark-set',lambda *_:self.update_command_states())
            self.buffer.connect('changed',lambda *_:self.update_command_states())
            self.update_command_states()
            self.install_theme_colors()

        def install_theme_colors(self):
            from win95lx.control_panel.theme_appearance import appearance
            from win95lx.control_panel.wordpad_colors import css
            provider=Gtk.CssProvider();screen=self.get_screen()
            Gtk.StyleContext.add_provider_for_screen(screen,provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION+5)
            context=self.view.get_pango_context()
            original=PangoCairo.context_get_font_options(context)
            original=original.copy()if original is not None else None
            mode=None;previous=None
            def changed():
                nonlocal mode,previous
                frames=self._theme_art.build(appearance.values['colors'],appearance.color_state)if self._theme_art is not None else None
                caption=self._caption_icon.prepare(appearance.color_state)if self._caption_icon is not None else None
                data=css(appearance)
                if data!=previous:provider.load_from_data(data);previous=data
                indexed=appearance.color_state is not None
                if indexed!=mode:
                    options=cairo.FontOptions();options.set_antialias(cairo.ANTIALIAS_NONE)
                    PangoCairo.context_set_font_options(context,options if indexed else original)
                    mode=indexed
                if frames is not None:
                    self._theme_art.current=frames
                    name='wordpad-native-ruler.png'
                    if name in self._theme_art_index:self.ruler_image=frames[self._theme_art_index[name]].surface
                self.win95_caption_art=caption
                self.queue_draw()
            def closed(*_):
                if changed in appearance.listeners:appearance.listeners.remove(changed)
                Gtk.StyleContext.remove_provider_for_screen(screen,provider)
                if self._theme_art is not None:self._theme_art.close()
                self._art_images.clear();self.ruler_image=None
                self._caption_icon=None;self.win95_caption_art=None
            appearance.listeners.append(changed);self.connect('destroy',closed);changed()

        def art_image(self,name):
            if Path(name).name!=name:raise ValueError('Invalid WordPad artwork name.')
            if name not in self._art_images:self._art_images[name]=cairo.ImageSurface.create_from_png(str(assets/name))
            return self._art_images[name]

        def load_theme_art(self):
            if not assets or not(assets/'wordpad-color-roles.json').is_file():return
            import json
            from win95lx.control_panel.wordpad_art import load,control_names
            document=json.loads((assets/'wordpad-color-roles.json').read_bytes());names=control_names(document,self._combo_scroll_width)
            self._theme_art=load(assets,names,[self.art_image(document['frames'][name].get('source',name))for name in names])
            self._theme_art_index={name:index for index,name in enumerate(names)}

        def paint_art(self,p,name,original,x=0,y=0):
            index=self._theme_art_index.get(name)
            if index is None:p.image(original,x,y)
            else:self._theme_art.draw(p,index,x,y)

        def update_command_states(self):
            selected = self.buffer.get_has_selection()
            for name in ('cut','copy'):
                self.command_buttons[name].set_sensitive(selected)
            self.command_buttons['undo'].set_sensitive(bool(self.undo_stack))
            self.command_buttons['paste'].set_sensitive(self.clipboard.wait_is_text_available())

        def add_menu(self, bar, label, entries):
            menu_item = Gtk.MenuItem.new_with_mnemonic(label)
            menu = Gtk.Menu()
            menu_item.set_submenu(menu)
            bar.append(menu_item)
            for entry in entries:
                if entry is None:
                    menu.append(Gtk.SeparatorMenuItem())
                    continue
                label, shortcut, callback = entry
                item = Gtk.MenuItem.new_with_mnemonic(label)
                item.connect('activate', lambda _, function=callback: function())
                if shortcut:
                    key, modifiers = Gtk.accelerator_parse(shortcut)
                    item.add_accelerator('activate', self.accelerators, key, modifiers, Gtk.AccelFlags.VISIBLE)
                menu.append(item)

        def toolbar(self, parent):
            toolbar = Gtk.Box()
            toolbar.get_style_context().add_class('toolbar')
            parent.pack_start(toolbar, False, False, 0)
            return toolbar

        def style_toolbar_band(self,toolbar,raised_width,top_extent=None,bottom_extent=None):
            if not assets:
                return
            font=self._control_font
            def draw(widget,context):
                from win95lx.control_panel.wordpad_colors import draw_toolbar_background
                p=widget_painter(widget,context,font)
                children=[]
                for child in widget.get_children():
                    if child.get_visible():
                        xy=child.translate_coordinates(widget,0,0)
                        if xy is not None:
                            children.append((*xy,child.get_allocated_width(),child.get_allocated_height()))
                draw_toolbar_background(p,widget.get_allocated_width(),widget.get_allocated_height(),children)
                p.toolbar_band_edges(widget.get_allocated_width(),widget.get_allocated_height(),
                                     raised_width,top_extent,bottom_extent)
                return False
            toolbar.connect_after('draw',draw)

        def native_combo(self,combo,name,width,get_text):
            path=assets/f'wordpad-native-{name}.png' if assets else None
            if not path or not path.is_file():
                return combo
            frame=self.art_image(path.name)
            art_name=path.name
            if self._combo_scroll_width==13:
                variant=path.stem+'-scroll13.png'
                if variant in self._theme_art_index:art_name=variant
                else:self.win95_combo_metrics_qualified=False
            button_width=13 if art_name!=path.name else 16
            font=self._control_font
            overlay=Gtk.Overlay()
            overlay.set_size_request(width,21)
            area=Gtk.DrawingArea()
            area.set_size_request(width,21)
            overlay.add(area)
            combo.get_style_context().add_class('wordpad-native-field')
            combo.set_opacity(0)
            combo.set_size_request(width,21)
            overlay.add_overlay(combo)
            entry=combo.get_child() if combo.get_has_entry() else None
            caret=None
            if entry is not None:
                from win95lx.apps.entry_caret import EntryCaret
                caret=EntryCaret(self,combo,entry,area)
            if name=='size-field':
                from win95lx.apps.combo_popup import install
                install(self,combo,font,width,button_width,return_focus=self.view)
            def draw(widget,context):
                p=widget_painter(widget,context,font,indexed_art=True)
                self.paint_art(p,art_name,frame)
                text=get_text()
                default='10' if name=='size-field' else 'Times New Roman'
                popup=getattr(self,'win95_combo_popup',None)
                entry_active=entry is not None and(entry.has_focus()or popup is not None and popup.combo is combo and not popup.finished)
                if text != default or entry_active:
                    p.fill(3,2,width-button_width-6,17,'Window')
                    p.cr.save()
                    p.cr.rectangle(3,2,width-button_width-6,17)
                    p.cr.clip()
                    p.text(text,3,3,'WindowText')
                    if entry_active:
                        selection=entry.get_selection_bounds()
                        if selection:
                            start,end=selection
                            left=3+font.width(text[:start])
                            p.fill(left,3,font.width(text[start:end]),font.height,'Hilight')
                            p.text(text[start:end],left,3,'HilightText')
                        if caret is not None and caret.visible:
                            left=3+font.width(text[:entry.get_position()])
                            from win95lx.control_panel.wordpad_colors import caret_color
                            from win95lx.control_panel.theme_appearance import appearance
                            p.fill(left,3,1,font.height,caret_color(appearance))
                    p.cr.restore()
                return False
            area.connect('draw',draw)
            combo.connect('changed',lambda *_:area.queue_draw())
            if entry:
                entry.connect('changed',lambda *_:area.queue_draw())
                entry.connect('notify::has-focus',lambda *_:area.queue_draw())
                entry.connect('notify::cursor-position',lambda *_:area.queue_draw())
                entry.connect('notify::selection-bound',lambda *_:area.queue_draw())
            return overlay

        def toolbar_button(self, icon, label, toggle=False):
            button = Gtk.ToggleButton() if toggle else Gtk.Button()
            button.set_tooltip_text(label)
            button.set_focus_on_click(False)
            button.get_style_context().add_class('wordpad-command')
            image_path = assets/f'wordpad-toolbar-{icon}.png' if assets else None
            if image_path and image_path.is_file():
                sprite = self.art_image(image_path.name)
                font = self._control_font
                disabled_path = assets/f'wordpad-native-disabled-{icon}.png'
                disabled = self.art_image(disabled_path.name) if disabled_path.is_file() else None
                active_path = assets/'wordpad-native-left-active.png'
                left_active = self.art_image(active_path.name) if icon=='left' and active_path.is_file() else None
                area = Gtk.DrawingArea()
                area.set_size_request(23,22)
                button.add(area)
                def draw(widget,context):
                    p=widget_painter(widget,context,font,indexed_art=True)
                    pressed = bool(button.get_state_flags() & (Gtk.StateFlags.ACTIVE|Gtk.StateFlags.CHECKED))
                    if left_active:
                        self.paint_art(p,active_path.name,left_active)
                    elif not button.get_sensitive() and disabled:
                        self.paint_art(p,disabled_path.name,disabled)
                    else:
                        draw_toolbar_button_border(p,pressed)
                        self.paint_art(p,image_path.name,sprite,3+int(pressed),3+int(pressed))
                    return False
                area.connect('draw',draw)
                button.connect('notify::sensitive',lambda *_:area.queue_draw())
                button.connect('pressed',lambda *_:area.queue_draw())
                button.connect('released',lambda *_:area.queue_draw())
                button.set_size_request(23,22)
            else:
                button.set_label(label[0] if toggle else label)
            return button

        def draw_ruler(self, widget, cr):
            image=self.ruler_image
            if image is not None:
                width = widget.get_allocated_width()
                p=widget_painter(widget,cr,self._control_font,indexed_art=True)
                cr=p.cr
                cr.save()
                cr.rectangle(0,0,width,23)
                cr.clip()
                cr.set_source_rgb(.75,.75,.75)
                cr.paint()
                self.paint_art(p,'wordpad-native-ruler.png',image)
                if width != image.get_width():
                    cr.rectangle(width-10,0,10,23)
                    cr.clip()
                    self.paint_art(p,'wordpad-native-ruler.png',image,width-image.get_width(),0)
                cr.restore()
                return
            width = widget.get_allocated_width()
            cr.set_source_rgb(0.5, 0.5, 0.5)
            cr.rectangle(5, 3, width - 10, 17)
            cr.fill()
            cr.set_source_rgb(1, 1, 1)
            cr.rectangle(6, 4, width - 12, 14)
            cr.fill()
            cr.select_font_face('sans-serif')
            cr.set_font_size(9)
            cr.set_source_rgb(0, 0, 0)
            for x in range(11, width - 5, 12):
                inch, division = divmod(x - 11, 96)
                if division == 0 and inch:
                    cr.move_to(x - 2, 15)
                    cr.show_text(str(inch))
                else:
                    cr.rectangle(x, 8, 1, 6 if division == 48 else 3)
                    cr.fill()
            for x, upper in ((10, True), (10, False), (width - 7, False)):
                tip = 10 if upper else 11
                base = 2 if upper else 18
                cr.move_to(x, tip)
                cr.line_to(x - 4, base)
                cr.line_to(x + 4, base)
                cr.close_path()
                cr.set_source_rgb(0.75, 0.75, 0.75)
                cr.fill_preserve()
                cr.set_source_rgb(0, 0, 0)
                cr.set_line_width(1)
                cr.stroke()

        def toggle_widget(self, widget):
            widget.set_visible(not widget.get_visible())

        def insert_datetime(self):
            self.buffer.begin_user_action()
            try:
                self.buffer.delete_selection(True, True)
                from win95lx.control_panel.regional_preferences import current
                self.buffer.insert_at_cursor(current().date(datetime.now()))
            finally:
                self.buffer.end_user_action()

        def about(self):
            about_dialog(self, 'WordPad')

        def style_at(self, iterator):
            return next((self.tag_styles[tag] for tag in iterator.get_tags() if tag in self.tag_styles), Style())

        def apply_style(self, start, end, style):
            for tag in self.style_tags.values():
                self.buffer.remove_tag(tag, start, end)
            if style == Style():
                return
            tag = self.style_tags.get(style)
            if tag is None:
                tag = self.buffer.create_tag(
                    None, weight=Pango.Weight.BOLD if style.bold else Pango.Weight.NORMAL,
                    style=Pango.Style.ITALIC if style.italic else Pango.Style.NORMAL,
                    underline=Pango.Underline.SINGLE if style.underline else Pango.Underline.NONE,
                    size_points=style.half_points / 2,
                )
                self.style_tags[style] = tag
                self.tag_styles[tag] = style
            self.buffer.apply_tag(tag, start, end)

        def snapshot(self, start=None, end=None):
            cursor = (start or self.buffer.get_start_iter()).copy()
            limit = end or self.buffer.get_end_iter()
            runs = []
            while cursor.compare(limit) < 0:
                style = self.style_at(cursor)
                stop = cursor.copy()
                if not stop.forward_to_tag_toggle(None) or stop.compare(limit) > 0:
                    stop = limit.copy()
                text = self.buffer.get_text(cursor, stop, True)
                if runs and runs[-1].style == style:
                    runs[-1] = Run(runs[-1].text + text, style)
                else:
                    runs.append(Run(text, style))
                cursor = stop
            return runs

        def set_runs(self, runs):
            self.loading = True
            try:
                self.buffer.set_text(''.join(run.text for run in runs))
                offset = 0
                for run in runs:
                    stop = offset + len(run.text)
                    self.apply_style(self.buffer.get_iter_at_offset(offset),
                                     self.buffer.get_iter_at_offset(stop), run.style)
                    offset = stop
                self.buffer.place_cursor(self.buffer.get_start_iter())
            finally:
                self.loading = False
            self.pending_style = runs[0].style if runs else Style()
            self.sync_formatting()

        def begin_edit(self, _buffer):
            if not self.loading:
                self.before_edit = self.snapshot()

        def end_edit(self, _buffer):
            if self.loading or self.before_edit is None:
                return
            current = self.snapshot()
            if current != self.before_edit:
                self.undo_stack.append(self.before_edit)
                if len(self.undo_stack) > 50:
                    self.undo_stack.pop(0)
                self.update_title(current)
            self.before_edit = None

        def style_inserted_text(self, _buffer, location, text, _length):
            if not self.loading:
                start = self.buffer.get_iter_at_offset(location.get_offset() - len(text))
                self.apply_style(start, location, self.pending_style)

        def mark_moved(self, _buffer, location, mark):
            if self.loading or self.before_edit is not None or mark.get_name() != 'insert':
                return
            bounds = self.buffer.get_selection_bounds()
            iterator = bounds[0] if bounds else location.copy()
            if not bounds and not iterator.starts_line():
                iterator.backward_char()
            self.pending_style = self.style_at(iterator)
            self.sync_formatting()

        def sync_formatting(self):
            self.syncing = True
            try:
                for name, button in self.format_buttons.items():
                    button.set_active(getattr(self.pending_style, name))
                points=self.pending_style.half_points/2
                if points in self.point_sizes:
                    self.size.set_active(self.point_sizes.index(points))
                else:
                    self.size.set_active(-1)
                    self.size.get_child().set_text(f'{points:g}')
            finally:
                self.syncing = False

        def format_toggled(self, button, attribute):
            if not self.syncing:
                self.change_format(**{attribute: button.get_active()})

        def size_changed(self, combo):
            if combo.get_active() >= 0:
                self.size_entered(combo.get_child())

        def size_entered(self, entry, *_):
            if self.syncing:
                return False
            try:
                half_points = round(float(entry.get_text()) * 2)
            except (OverflowError, ValueError):
                half_points = 0
            if 2 <= half_points <= 326 and half_points != self.pending_style.half_points:
                self.change_format(half_points=half_points)
            elif not 2 <= half_points <= 326:
                self.sync_formatting()
            else:
                # Editing an unchanged standard size clears GTK's active row.
                # Restore it so reopening the list selects the displayed size.
                self.sync_formatting()
            return False

        def toggle_format(self, attribute):
            self.change_format(**{attribute: not getattr(self.pending_style, attribute)})

        def change_format(self, **attributes):
            self.pending_style = replace(self.pending_style, **attributes)
            bounds = self.buffer.get_selection_bounds()
            if bounds:
                start, end = bounds
                offset = start.get_offset()
                runs = self.snapshot(start, end)
                self.buffer.begin_user_action()
                try:
                    for run in runs:
                        stop = offset + len(run.text)
                        self.apply_style(self.buffer.get_iter_at_offset(offset),
                                         self.buffer.get_iter_at_offset(stop),
                                         replace(run.style, **attributes))
                        offset = stop
                finally:
                    self.buffer.end_user_action()
            self.sync_formatting()
            self.view.grab_focus()

        def select_all(self):
            focus=self.get_focus()
            if isinstance(focus,Gtk.Editable):
                focus.select_region(0,-1)
                return
            self.buffer.select_range(self.buffer.get_end_iter(), self.buffer.get_start_iter())

        def undo(self):
            if self.undo_stack:
                self.set_runs(self.undo_stack.pop())
                self.update_title()

        def update_title(self, runs=None):
            runs = self.snapshot() if runs is None else runs
            self.dirty = runs != self.saved
            name = self.path.name if self.path else 'Document'
            self.set_title(f'{name} - WordPad')
            self.status_label.set_text('For Help, press F1')

        def message(self, title, detail):
            message_box(self, 'WordPad', f'{title}\n\n{detail}', Gtk.MessageType.ERROR)

        def confirm_discard(self):
            self.update_title()
            if not self.dirty:
                return True
            name = self.path.name if self.path else 'Document'
            response = message_box(self, 'WordPad', f'Save changes to {name}?',
                                   Gtk.MessageType.QUESTION, SAVE_CHANGES, Gtk.ResponseType.YES)
            return response == Gtk.ResponseType.NO or response == Gtk.ResponseType.YES and self.save()

        def new(self):
            if self.confirm_discard():
                self.path = None
                self.external_rtf = None
                self.saved = []
                self.undo_stack.clear()
                self.set_runs([])
                self.update_title()

        def chooser(self, save=False):
            filters = (
                ('Rich Text Format (*.rtf)', ('*.rtf',), '.rtf'),
                ('Text Documents (*.txt)', ('*.txt',), '.txt'),
                ('All Files (*.*)', ('*',), ''),
            )
            name = self.path.name if self.path else 'Document.rtf'
            return choose_file(self, self.path, filters, save, name if save else '')

        def open_dialog(self):
            if not self.confirm_discard():
                return
            path = self.chooser()
            if path is not None:
                self.load(path)

        def load(self, path):
            try:
                data = path.read_bytes()
                external_rtf = None
                if path.suffix.lower() == '.rtf' or data.lstrip().startswith(b'{\\rtf'):
                    runs = read_rtf(data)
                    if data != write_rtf(runs):
                        external_rtf = path.resolve()
                else:
                    try:
                        text = data.decode('utf-8-sig')
                    except UnicodeDecodeError:
                        text = data.decode('cp1252', errors='replace')
                    if '\0' in text:
                        raise ValueError('This file is neither plain text nor supported RTF.')
                    text = text.replace('\r\n', '\n').replace('\r', '\n')
                    runs = [Run(text)] if text else []
            except (OSError, ValueError) as error:
                self.message('Could not open the document', error)
                return
            self.set_runs(runs)
            self.path = path
            self.external_rtf = external_rtf
            self.saved = self.snapshot()
            self.undo_stack.clear()
            self.update_title()
            record_document(path)

        def save(self):
            if self.path is None:
                return self.save_as()
            runs = self.snapshot()
            if self.path.suffix.lower() != '.rtf' and any(run.style != Style() for run in runs):
                return self.save_as()
            return self.save_to(self.path, runs)

        def save_as(self):
            path = self.chooser(save=True)
            return path is not None and self.save_to(path, self.snapshot())

        def save_to(self, path, runs):
            extension = path.suffix.lower()
            if extension not in ('.rtf', '.txt'):
                self.message('Choose a file format', 'Use .rtf for rich text or .txt for plain text.')
                return False
            if extension == '.txt' and any(run.style != Style() for run in runs):
                self.message('The document contains formatting', 'Save as .rtf to keep formatting.')
                return False
            data = (write_rtf(runs) if extension == '.rtf' else
                    ''.join(run.text for run in runs).replace('\n', '\r\n').encode('utf-8'))
            try:
                if self.external_rtf == path.resolve():
                    dialog = Gtk.MessageDialog(
                        transient_for=self, modal=True, message_type=Gtk.MessageType.WARNING,
                        buttons=Gtk.ButtonsType.OK_CANCEL, text='Replace the original RTF document?',
                    )
                    dialog.format_secondary_text(
                        'This version of WordPad keeps text, bold, italic, underline, and point size. '
                        'Use Save As to keep the original and save a separate copy.'
                    )
                    dialog.set_default_response(Gtk.ResponseType.CANCEL)
                    response = run_dialog(dialog)
                    dialog.destroy()
                    if response != Gtk.ResponseType.OK:
                        return False
                atomic_write(path, data)
            except OSError as error:
                self.message('Could not save the document', error)
                return False
            self.path = path
            self.external_rtf = None
            self.saved = runs
            self.update_title(runs)
            record_document(path)
            return True

    return WordPad()


def run_editor(initial_path, assets=None):
    window = build_window(assets)
    from gi.repository import Gtk
    window.connect('destroy', Gtk.main_quit)
    window.show_all()
    window.view.grab_focus()
    if initial_path:
        window.load(initial_path)
    Gtk.main()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', nargs='?', type=Path)
    parser.add_argument('--assets', type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    run_editor(args.file, args.assets)


if __name__ == '__main__':
    main()
