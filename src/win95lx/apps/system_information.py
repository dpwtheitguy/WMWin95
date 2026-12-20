"""Office95-era System Information adapter for actual Linux session facts.

The four documented Office95 categories are retained. Kernel Modules is an
explicit Linux extension. Exact Office95 window/control pixels remain unverified.
"""
from threading import Event, Thread
import gi
gi.require_version('PangoCairo', '1.0')
from gi.repository import Gdk, GLib, Gtk, Pango
from win95lx.apps.dialogs import choose_file, message_box
from win95lx.control_panel.diagnostic_inventory import CATEGORIES, collect, write_report
from win95lx.control_panel.theme_appearance import appearance


class SystemInformationWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title='Microsoft System Information')
        self.set_default_size(650, 430)
        self.win95_role_frame = self.win95_caption_metrics_role = True
        self.win95_frame_spacing = 0
        self.snapshot = None; self.collecting = False; self.closed = False
        self.cancel_collection = Event(); self.generation = 0
        self.category = CATEGORIES[0]
        self.css = Gtk.CssProvider()
        self.css_screen = self.get_screen()
        Gtk.StyleContext.add_provider_for_screen(self.css_screen, self.css,
                                                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 3)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box.get_style_context().add_class('win95-sysinfo')
        self.add(box)
        self.root_box = box
        self.menus = []
        menu = Gtk.MenuBar(); box.pack_start(menu, False, False, 0)
        for label, entries in (
            ('_File', (('_Save As...', self.save), ('_Print...', self.print_report), ('E_xit', self.destroy))),
            ('_Edit', (('_Copy', self.copy),)),
            ('_View', (('_Refresh', self.refresh),)),
            ('_Help', (('_Contents', self.help), ('_About System Information', self.about)))):
            heading = Gtk.MenuItem.new_with_mnemonic(label); popup = Gtk.Menu()
            popup.get_style_context().add_class('win95-sysinfo'); self.menus.append(popup)
            heading.set_submenu(popup); menu.append(heading)
            for text, callback in entries:
                item = Gtk.MenuItem.new_with_mnemonic(text)
                item.connect('activate', lambda _item, cb=callback: cb())
                popup.append(item)
        self.description = Gtk.Label(label='Win95LX — Linux session information')
        self.description.set_xalign(0); self.description.set_margin_start(6)
        box.pack_start(self.description, False, False, 4)
        paned = Gtk.Paned.new(Gtk.Orientation.HORIZONTAL)
        box.pack_start(paned, True, True, 0)
        categories = Gtk.ListStore(str)
        for name in CATEGORIES: categories.append((name,))
        self.categories = Gtk.TreeView(model=categories)
        self.categories.set_headers_visible(False)
        renderer = Gtk.CellRendererText(xpad=2, ypad=0)
        self.categories.append_column(Gtk.TreeViewColumn('Category', renderer, text=0))
        self.categories.get_selection().connect('changed', self.category_changed)
        scroller = Gtk.ScrolledWindow(); scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scroller.add(self.categories); paned.pack1(scroller, False, False); paned.set_position(165)
        self.store = Gtk.ListStore(str, str)
        self.details = Gtk.TreeView(model=self.store)
        self.details.get_selection().set_mode(Gtk.SelectionMode.MULTIPLE)
        for index, name in enumerate(('Item', 'Value')):
            cell = Gtk.CellRendererText(xpad=2, ypad=0)
            column = Gtk.TreeViewColumn(name, cell, text=index)
            column.set_resizable(True); column.set_min_width(130 if index == 0 else 220)
            self.details.append_column(column)
        scroller = Gtk.ScrolledWindow(); scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scroller.add(self.details); paned.pack2(scroller, True, False)
        search = Gtk.Box(spacing=5); search.set_border_width(5)
        search.pack_start(Gtk.Label.new_with_mnemonic('_Find:'), False, False, 0)
        self.find = Gtk.Entry(); search.get_children()[0].set_mnemonic_widget(self.find)
        self.find.connect('changed', lambda *_: self.show_category())
        search.pack_start(self.find, True, True, 0); box.pack_start(search, False, False, 0)
        self.status = Gtk.Label(label='Collecting system information...'); self.status.set_xalign(0)
        self.status.get_style_context().add_class('sysinfo-status')
        box.pack_start(self.status, False, False, 3)
        self.categories.get_selection().select_path(Gtk.TreePath.new_from_indices([0]))
        self.categories.grab_focus()
        self.connect('key-press-event', self.key)
        self.connect('destroy', self.cleanup)
        self.connect('map-event', lambda *_: self.appearance_changed())
        appearance.listeners.append(self.appearance_changed)
        self.appearance_changed(); self.refresh()

    def appearance_changed(self):
        def color(role):
            return '#%02x%02x%02x' % tuple(appearance.values['colors'][role])
        font = appearance.values['fonts']['message']
        # GTK uses this font for the live searchable tables and their headers.
        family = str(font['family']).replace('\\', '\\\\').replace('"', '\\"')
        size = max(1, abs(int(font['height'])))
        italic = 'italic' if font['italic'] else 'normal'
        def font_css(role):
            record = appearance.values['fonts'][role]
            face = str(record['family']).replace('\\', '\\\\').replace('"', '\\"')
            return (f'font-family:"{face}";font-size:{max(1,abs(record["height"]))}px;'
                    f'font-weight:{record["weight"]};font-style:{"italic" if record["italic"] else "normal"};')
        css = f'''
        .win95-sysinfo, .win95-sysinfo * {{font-family:"{family}";font-size:{size}px;font-weight:{font['weight']};font-style:{italic};border-radius:0;box-shadow:none;text-shadow:none;}}
        .win95-accessory-frame.sysinfo-frame {{background:{color('ButtonFace')};border-color:{color('ButtonHilight')} {color('ButtonDkShadow')} {color('ButtonDkShadow')} {color('ButtonHilight')};}}
        .win95-sysinfo {{background:{color('ButtonFace')};color:{color('ButtonText')};}}
        .win95-sysinfo treeview, .win95-sysinfo entry {{background:{color('Window')};color:{color('WindowText')};}}
        .win95-sysinfo treeview {{-GtkTreeView-vertical-separator:0;-GtkTreeView-horizontal-separator:2;}}
        .win95-sysinfo entry {{min-height:18px;padding:0 3px;border:1px solid {color('ButtonShadow')};}}
        .win95-sysinfo treeview:selected, .win95-sysinfo entry selection {{background:{color('Hilight')};color:{color('HilightText')};}}
        .win95-sysinfo treeview header button {{background:{color('ButtonFace')};color:{color('ButtonText')};min-height:18px;padding:0 2px;border:1px solid;border-color:{color('ButtonHilight')} {color('ButtonDkShadow')} {color('ButtonDkShadow')} {color('ButtonHilight')};}}
        .win95-sysinfo treeview header button label, .win95-sysinfo treeview header button:disabled, .win95-sysinfo treeview header button label:disabled {{color:{color('ButtonText')};opacity:1;}}
        .win95-sysinfo menubar, .win95-sysinfo menuitem {{background:{color('Menu')};color:{color('MenuText')};}}
        .win95-sysinfo menubar, .win95-sysinfo menuitem, .win95-sysinfo menuitem label {{{font_css('menu')}}}
        .win95-sysinfo .sysinfo-status {{{font_css('status')}}}
        .win95-sysinfo menuitem:hover {{background:{color('Hilight')};color:{color('HilightText')};}}
        .win95-sysinfo scrollbar, .win95-sysinfo scrollbar trough {{background:{color('Scrollbar')};}}
        .win95-sysinfo scrollbar slider, .win95-sysinfo scrollbar button {{background:{color('ButtonFace')};color:{color('ButtonText')};border:1px solid;border-color:{color('ButtonHilight')} {color('ButtonDkShadow')} {color('ButtonDkShadow')} {color('ButtonHilight')};min-width:14px;min-height:14px;}}
        '''
        self.css.load_from_data(css.encode())
        # TreeView header gadgets are internal child nodes, not all exposed by
        # Gtk.Container.get_children(). One scoped screen provider reaches those
        # nodes and owned menus while leaving other app windows untouched.
        if self.get_child() is not self.root_box:
            self.get_child().get_style_context().add_class('sysinfo-frame')
        self.queue_draw()

    def display_facts(self):
        screen = self.get_screen(); root = screen.get_root_window()
        facts = [('X11 display', self.get_display().get_name()),
                 ('Desktop dimensions', f'{root.get_width()} x {root.get_height()} pixels'),
                 ('Root window color depth', f'{root.get_visual().get_depth()} bits'),
                 ('GTK scale factor', str(self.get_scale_factor()))]
        shell = getattr(self, 'shell', None)
        if shell is not None:
            facts.append(('Win95LX display palette', str(shell.display_preferences.palette)))
        return tuple(facts)

    def refresh(self):
        if self.closed or self.collecting: return
        self.collecting = True; self.generation += 1; generation = self.generation
        self.status.set_text('Collecting system information...')
        display = self.display_facts(); cancelled = self.cancel_collection
        def worker():
            try: result, error = collect(display=display, cancelled=cancelled), None
            except Exception as failure: result, error = None, str(failure)
            GLib.idle_add(self.collected, generation, result, error)
        Thread(target=worker, name='win95lx-system-information', daemon=True).start()

    def collected(self, generation, snapshot, error):
        if self.closed or generation != self.generation: return False
        self.collecting = False
        if error:
            self.status.set_text('Collection failed. Previous information has been kept.')
            message_box(self, self.get_title(), error, Gtk.MessageType.ERROR)
        else:
            self.snapshot = snapshot; self.show_category()
        return False

    def category_changed(self, selection):
        model, iterator = selection.get_selected()
        if iterator is not None:
            self.category = model[iterator][0]; self.show_category()

    def show_category(self):
        if not hasattr(self, 'find'): return
        selected = set()
        model, paths = self.details.get_selection().get_selected_rows()
        for path in paths: selected.add(tuple(model[path]))
        self.store.clear()
        if self.snapshot is None: return
        query = self.find.get_text().casefold()
        for row in self.snapshot.categories[self.category]:
            if not query or query in '\t'.join(row).casefold():
                iterator = self.store.append(row)
                if row in selected: self.details.get_selection().select_iter(iterator)
        notes = len(self.snapshot.warnings)
        self.status.set_text(f'{len(self.store)} items — collected {self.snapshot.collected}' +
                             (f' — {notes} collection notes (Help)' if notes else ''))

    def ready(self):
        if self.snapshot is not None: return True
        message_box(self, self.get_title(), 'Information is still being collected. Please try again.', Gtk.MessageType.INFO)
        return False

    def copy(self):
        if not self.ready(): return
        model, paths = self.details.get_selection().get_selected_rows()
        text = '\n'.join('\t'.join(model[path]) for path in paths) if paths else self.snapshot.report(self.category)
        Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(text, -1)

    def save(self):
        if not self.ready(): return
        path = choose_file(self, None, (('Text files (*.txt)', ('*.txt',), '.txt'),
                                      ('All files (*.*)', ('*',), '')),
                           saving=True, name='System Information.txt')
        if path is None: return
        try:
            write_report(path, self.snapshot)
            self.status.set_text('Report saved to ' + str(path))
        except (OSError, ValueError) as error:
            message_box(self, self.get_title(), 'The report could not be saved.\n\n' + str(error), Gtk.MessageType.ERROR)

    def create_print_operation(self):
        operation = Gtk.PrintOperation(); operation.set_job_name('Win95LX System Information')
        report = self.snapshot.report(); pages = []
        def begin(_operation, context):
            import textwrap
            count = max(1, int(context.get_height() // 12))
            columns = max(1, int(context.get_width() // 5))
            lines = [wrapped for line in report.splitlines()
                     for wrapped in (textwrap.wrap(line.expandtabs(4), columns) or [''])]
            pages.extend(lines[index:index + count] for index in range(0, len(lines), count))
            operation.set_n_pages(len(pages))
        def draw(_operation, context, number):
            layout = context.create_pango_layout(); layout.set_font_description(Pango.FontDescription('Monospace 8'))
            from gi.repository import PangoCairo
            cr = context.get_cairo_context()
            for index, line in enumerate(pages[number]):
                layout.set_text(line, -1); cr.move_to(0, index * 12); PangoCairo.show_layout(cr, layout)
        operation.connect('begin-print', begin); operation.connect('draw-page', draw)
        return operation

    def print_report(self):
        if not self.ready(): return
        operation = self.create_print_operation()
        try: operation.run(Gtk.PrintOperationAction.PRINT_DIALOG, self)
        except GLib.Error as error: message_box(self, self.get_title(), str(error), Gtk.MessageType.ERROR)

    def help(self):
        notes = '\n'.join(self.snapshot.warnings) if self.snapshot else 'Collection has not completed.'
        message_box(self, self.get_title(), 'Select a category, or type in Find to filter its items. '
                    'Refresh (F5) collects new information. Copy copies selected rows, or the whole category. '
                    'Save As and Print use a complete text report.\n\n'
                    'The data describes this Linux session. Running Applications lists readable process IDs '
                    'and names, not only visible windows. Kernel Modules is a Linux extension; built-in drivers '
                    'are not listed. Printing requires optional cups-client and a reachable CUPS server. '
                    'Collection does not change devices or settings.\n\nCollection notes:\n' + notes, Gtk.MessageType.INFO)

    def about(self):
        message_box(self, 'About System Information', 'Win95LX System Information\n\n'
                    'A Linux implementation using the categories documented for Office for Windows 95. '
                    'Microsoft supplied MSInfo32 with Office95; it was not a stock Windows 95 accessory. '
                    'Exact Office95 window appearance is not yet verified.', Gtk.MessageType.INFO)

    def key(self, _window, event):
        name = Gdk.keyval_name(event.keyval)
        if name == 'F5': self.refresh(); return True
        if name == 'F1': self.help(); return True
        if event.state & Gdk.ModifierType.CONTROL_MASK:
            if (name or '').lower() == 'f': self.find.grab_focus(); return True
            if (name or '').lower() == 'c' and not self.find.has_focus(): self.copy(); return True
            if (name or '').lower() == 's': self.save(); return True
            if (name or '').lower() == 'p': self.print_report(); return True
        return False

    def cleanup(self, *_args):
        self.closed = True; self.generation += 1; self.cancel_collection.set()
        Gtk.StyleContext.remove_provider_for_screen(self.css_screen, self.css)
        if self.appearance_changed in appearance.listeners: appearance.listeners.remove(self.appearance_changed)
