"""Read-only Win95LX diagnostics console, also packaged as win95lx_optional.diagnostics."""
from datetime import datetime
import json
import os
from pathlib import Path
import tempfile
from threading import Thread
import time

from gi.repository import Gdk, GdkPixbuf, GLib, Gtk, Pango
from win95lx.apps.choice_dialog import ChoicePopup
from win95lx.apps.dialogs import choose_file, message_box, run_dialog
from win95lx.logging.events import DEFAULT_PATH, ReadResult, read_events
from win95lx.logging.model import EventIndex
from win95lx.logging.service import LogClient
from win95lx.logging.sources import SOURCES
from win95lx.shell.accessories import MENU_STYLE, style_menus, style_scrollbars
from win95lx.shell.widgets import FACE, LIGHT, NAVY, Painter

# All selectors are specific to the viewer, including private GTK combobox children.
STYLE = b"""
.event-console, .event-console * {
    font: 11px "Liberation Sans", sans-serif; border-radius:0; text-shadow:none;
    transition:none; animation:none;
}
.event-console {background:#c0c0c0;color:black;}
.event-console .event-bar {border:1px solid; border-color:#808080 #fff #fff #808080; padding:3px;}
.event-console .event-status {border:1px solid; border-color:#808080 white white #808080; padding:1px 4px; min-height:14px;}
.event-console .event-head {background:#808080; color:white; font-weight:bold; padding:2px 5px; min-height:15px;}
.event-console .event-section {background:#c0c0c0; color:black; font-weight:bold; padding:2px 4px; min-height:15px;
    border:1px solid; border-color:white black black white; box-shadow:inset -1px -1px #808080;}
.event-console .event-actions {background:white; color:black; padding:0;}
.event-console .event-inset,.event-console entry,.event-console combobox {
    background:white;color:black;border:1px solid;border-color:#808080 white white #808080;
    box-shadow:inset 1px 1px black, inset -1px -1px #c0c0c0; padding:1px;
}
.event-console entry {min-height:17px;padding:1px 4px;caret-color:black;}
.event-console entry selection,.event-console text selection {background:#000080;color:white;}
.event-console button.text-button:not(.flat), .event-console treeview header button:not(.flat) {background:#c0c0c0;color:black;min-height:19px;min-width:0;padding:0 6px;
    border:1px solid;border-color:white black black white;box-shadow:inset -1px -1px #808080;}
.event-console button.text-button:active:not(.flat), .event-console treeview header button:active:not(.flat) {border-color:black white white black;box-shadow:inset 1px 1px #808080;}
.event-console button.text-button:disabled, .event-console button:disabled label {color:#808080;}
.event-console button:focus,.event-console treeview:focus {outline:1px dotted black;outline-offset:-3px;}
.event-console combobox button:not(.flat) {background:white;min-height:17px;padding:0 0 0 2px;border:0;box-shadow:none;}
.event-console combobox box,.event-console combobox cellview {min-height:0;padding:0;margin:0;}
.event-console combobox arrow {color:black;background:#c0c0c0;min-height:15px;min-width:15px;
    border:1px solid;border-color:white black black white;box-shadow:inset -1px -1px #808080;}
.event-console treeview {background:white;color:black;-GtkTreeView-vertical-separator:1;-GtkTreeView-horizontal-separator:3;
    -GtkTreeView-expander-size:12; -GtkTreeView-indent-expanders:true;}
.event-console treeview:selected, .event-console treeview:selected:focus {background:#000080;color:white;}
.event-console treeview:selected:not(:focus) {background:#c0c0c0;color:black;}
.event-console treeview header button:not(.flat) {min-height:18px;padding:0 4px;}
.event-console treeview header button label {font-weight:normal;}
.event-console textview,.event-console textview text {color:black;background:white;}
.event-console notebook, .event-console notebook header, .event-console notebook stack {background:#c0c0c0;border:0;box-shadow:none;padding:0;}
.event-console notebook header {padding:2px 2px 0 2px;}
.event-console notebook tab {background:#c0c0c0;box-shadow:none;min-height:16px;min-width:0;margin:2px 0 0 0;
    border:1px solid;border-color:white black #fff white;padding:0 7px;}
.event-console notebook tab:checked {margin-top:0;border-bottom-color:#c0c0c0;padding-top:1px;}
.event-console notebook tab label {color:black;}
.event-console notebook stack {border:1px solid;border-color:white #808080 #808080 white;padding:3px;}
.event-console paned > separator {background:#c0c0c0;min-width:4px;min-height:4px;box-shadow:none;}
.event-console scrolledwindow undershoot,.event-console scrolledwindow overshoot {background:none;box-shadow:none;}
.event-console .event-actions button.flat {background:white;box-shadow:none;border:0;padding:0 5px; min-width:0;min-height:23px;color:black;}
.event-console .event-actions button.flat:hover,.event-console .event-actions button.flat:active {background:#000080;color:white;}
.event-console .event-actions button.flat:disabled {background:white;color:#808080;}
.event-console .event-actions button.flat:focus {outline-offset:-2px;}
"""
FIELDS = ('All fields', 'Description', 'Source', 'Event ID', 'Log name')
LEVELS = ('All events', 'Warnings and errors', 'Errors only', 'Warnings only', 'Information only')
PERIODS = ('Any time', 'Last hour', 'Last 24 hours', 'Last 7 days', 'Last 30 days', 'Unknown date')
HOURS = (0, 1, 24, 168, 720, None)
SOURCE_NAMES = {
    'journal': 'System Journal', 'syslog': 'Syslog', 'messages': 'Messages',
    'kernel': 'Kernel', 'audit': 'Audit', 'auth': 'Authentication',
    'secure': 'Secure', 'apt': 'APT History', 'dpkg': 'dpkg Activity',
}

def format_time(stamp):
    try:
        if stamp:
            when = datetime.fromtimestamp(stamp / 1000).astimezone()
            return when.strftime('%m/%d/%Y'), when.strftime('%H:%M:%S')
    except (OverflowError, ValueError, OSError):
        pass
    return 'Unknown', ''

def kind(row):
    return 'Error' if row['severity_id'] >= 4 else 'Warning' if row['severity_id'] >= 2 else 'Information'

def matching(index, query, channel, field, level, period, now):
    """Literal field search, local channel and time constraints over the loaded snapshot."""
    needle = query.strip().casefold()
    hours = HOURS[period]
    low, high = ((1, 6), (2, 6), (4, 6), (2, 3), (1, 1))[level]
    for i, row in enumerate(index.events):
        meta = row['metadata']
        if channel and meta['log_name'] != channel:
            continue
        if not low <= row['severity_id'] <= high:
            continue
        stamp = row['time']
        if hours is None:
            if format_time(stamp)[0] != 'Unknown':
                continue
        elif hours and (not stamp or not now - hours * 3600000 <= stamp <= now):
            continue
        if needle:
            if field == 0:
                haystack = index.haystacks[i]
            else:
                haystack = (row['message'], meta['log_provider'], meta['event_code'], meta['log_name'])[field-1].casefold()
            if needle not in haystack:
                continue
        yield i

def export_snapshot(path, rows):
    """Write only the explicitly requested copy, as a private regular file."""
    path = Path(path)
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError('A regular file is required.')
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as out:
            tmp = Path(out.name)
            for row in rows:
                out.write(json.dumps(row, ensure_ascii=True, separators=(',', ':')) + '\n')
            out.flush()
            os.fsync(out.fileno())
        tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)

def styled(widget, name):
    widget.get_style_context().add_class('event-' + name)
    return widget

def label(text, style, expand=True):
    widget = styled(Gtk.Label(label=text, xalign=0), style)
    if expand:
        widget.set_ellipsize(Pango.EllipsizeMode.END)
    return widget

def inset(child):
    box = styled(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), 'inset')
    box.pack_start(child, True, True, 0)
    return box

def scroll(child):
    scroller = Gtk.ScrolledWindow()
    scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
    scroller.set_overlay_scrolling(False)
    scroller.add(child)
    style_scrollbars(scroller)
    return inset(scroller)

def general(row):
    meta = row['metadata']
    date, clock = format_time(row['time'])
    return (row['message'] + '\n\nLog name:\t' + meta['log_name'] + '\nSource:\t' + meta['log_provider']
            + '\nEvent ID:\t' + meta['event_code'] + '\nLevel:\t' + kind(row) + '\nLogged:\t' + (date + ' ' + clock).rstrip())

def details_book():
    book = Gtk.Notebook()
    views = []
    for name in ('General', 'Details'):
        view = Gtk.TextView(editable=False, wrap_mode=Gtk.WrapMode.WORD_CHAR, left_margin=6, right_margin=6,
                            top_margin=5, bottom_margin=5)
        if name == 'General':
            tabs = Pango.TabArray.new(1, True)
            tabs.set_tab(0, Pango.TabAlign.LEFT, 87)
            view.set_tabs(tabs)
        book.append_page(scroll(view), Gtk.Label(label=name))
        views.append(view)
    return book, views

def show_record(views, row):
    values = (general(row), json.dumps(row, ensure_ascii=False, indent=2)) if row else ('', '')
    for view, value in zip(views, values):
        buf = view.get_buffer()
        buf.set_text(value)
        buf.place_cursor(buf.get_start_iter())
        view.scroll_to_mark(buf.get_insert(), 0, True, 0, 0)

class EventViewer(Gtk.Window):
    def __init__(self, shell, path=DEFAULT_PATH):
        super().__init__(title='Event Viewer')
        self.shell = shell
        self.assets = self.dialog_assets = shell.assets
        self.path = Path(path)
        self.alive = True
        self.reading = self.rendering = self.exporting = False
        self.generation = 0
        self.index = EventIndex.build(())
        self.read_result = ReadResult(())
        self.channel, self.source = None, 'own'
        self.timer = None
        self.popup = None
        self.current_name = 'Win95LX Logs'
        self.active_uid = None
        self.icons = {}
        self.set_transient_for(shell)
        self.set_decorated(False)
        self.set_default_size(740, 440)
        self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        styled(self, 'console')
        # The accessory frame already installs palette conversion. Only add scoped CSS here.
        provider = Gtk.CssProvider()
        provider.load_from_data(STYLE)
        screen = self.get_screen()
        Gtk.StyleContext.add_provider_for_screen(screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 2)
        self.connect('destroy', lambda *_: Gtk.StyleContext.remove_provider_for_screen(screen, provider))
        self.shared_style = Gtk.CssProvider()
        self.shared_style.load_from_data(MENU_STYLE)
        self.set_icon(self.icon('cpl-system-32', 32))
        if 'cpl-system' in shell.small_images:
            shell.small_images['eventvwr'] = shell.small_images['cpl-system']
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.add(box)
        self.status = label('Reading events...', 'status')
        self.status.connect('notify::label', lambda widget, _: widget.set_tooltip_text(widget.get_text()))
        self.count = label('', 'status', False)
        self.heading = label(self.current_name, 'head')
        self.detail_title = label('Event', 'section')
        self.detail_book, self.views = details_book()
        self.detail_pane = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.detail_pane.pack_start(self.detail_title, False, False, 0)
        self.detail_pane.pack_start(self.detail_book, True, True, 0)
        self.toolbar = self.build_toolbar()
        self.left = self.build_tree()
        self.actions = self.build_actions()
        self.menubar = self.build_menu()
        box.pack_start(self.menubar, False, False, 0)
        box.pack_start(self.toolbar, False, False, 0)
        self.panes = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        self.panes.pack1(self.left, False, False)
        self.panes.set_position(154)
        middle = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        middle.pack_start(self.heading, False, False, 0)
        self.vertical = Gtk.Paned(orientation=Gtk.Orientation.VERTICAL)
        self.vertical.pack1(self.build_table(), True, False)
        self.vertical.pack2(self.detail_pane, False, False)
        self.vertical.set_position(160)
        middle.pack_start(self.vertical, True, True, 0)
        self.panes.pack2(middle, True, False)
        row = Gtk.Box(spacing=4)
        row.pack_start(self.panes, True, True, 0)
        row.pack_start(self.actions, False, False, 0)
        box.pack_start(row, True, True, 0)
        foot = Gtk.Box(spacing=2)
        foot.pack_start(self.status, True, True, 0)
        foot.pack_start(self.count, False, False, 0)
        box.pack_start(foot, False, False, 0)
        self.install_shared(box)
        for column in self.table.get_columns():
            self.install_shared(column.get_button())
        self.connect('destroy', self.closed)
        self.connect('key-press-event', self.key)
        self.connect('map-event', lambda *_: self.get_window().focus(Gdk.CURRENT_TIME))
        self.table.grab_focus()
        self.refresh()

    def install_shared(self, widget):
        if widget is None:
            return
        widget.get_style_context().add_provider(self.shared_style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
        if isinstance(widget, Gtk.ScrolledWindow):
            self.install_shared(widget.get_hscrollbar())
            self.install_shared(widget.get_vscrollbar())
        if isinstance(widget, Gtk.Container):
            for child in widget.get_children():
                self.install_shared(child)

    def icon(self, name, size=16):
        if name not in self.icons:
            path = self.assets / (name + '.png')
            image = GdkPixbuf.Pixbuf.new_from_file(str(path)) if path.is_file() else None
            if image and image.get_width() != size:
                image = image.scale_simple(size, size, GdkPixbuf.InterpType.NEAREST)
            self.icons[name] = image
        return self.icons[name]

    def popup_style(self, _, menu):
        style_menus(menu)
        self.install_shared(menu)

    def build_toolbar(self):
        toolbar = styled(Gtk.Box(spacing=5), 'bar')
        self.query = Gtk.Entry(max_length=512, width_chars=12)
        self.query.set_tooltip_text('Filter the loaded records. Press Enter for the next match or Escape to clear the text.')
        self.query.connect('changed', self.schedule_filter)
        self.query.connect('activate', lambda *_: self.navigate(1))
        self.query.connect('populate-popup', self.popup_style)
        for view in self.views:
            view.connect('populate-popup', self.popup_style)
        find = Gtk.Label.new_with_mnemonic('_Find:')
        find.set_mnemonic_widget(self.query)
        toolbar.pack_start(find, False, False, 0)
        toolbar.pack_start(self.query, True, True, 0)
        def combo(items, name):
            control = Gtk.ComboBoxText()
            for item in items:
                control.append_text(item)
            control.set_active(0)
            control.get_accessible().set_name(name)
            control.set_tooltip_text(name)
            control.connect('changed', self.schedule_filter)
            # GTK's own popup inherits the host theme and discards an outside press.
            # Keep the accessible closed combo and delegate its list to the shared popup.
            control.choices = items
            target = Gtk.EventBox(above_child=True, visible_window=False)
            target.add(control)
            target.connect('button-press-event', self.open_choice, control)
            toolbar.pack_start(target, False, False, 0)
            return control
        self.field = combo(FIELDS, 'Search in')
        self.severity = combo(LEVELS, 'Event level')
        self.period = combo(PERIODS, 'Time range')
        self.clear = Gtk.Button.new_with_mnemonic('C_lear')
        self.clear.connect('clicked', self.clear_filters)
        toolbar.pack_start(self.clear, False, False, 0)
        return toolbar

    def open_choice(self, target, event, control):
        if event is not None and event.button != 1:
            return False
        if self.popup is not None:
            return True
        control.grab_focus()
        x, y = control.translate_coordinates(self, 0, 0)
        rect = (x, y, control.get_allocated_width(), control.get_allocated_height())
        self.popup = ChoicePopup(self, rect, control.choices, control.get_active(), control.set_active)
        self.popup.connect('destroy', self.choice_closed)
        return True

    def choice_closed(self, *_):
        self.popup = None
        if self.alive and self.get_visible() and self.get_window():
            self.get_window().focus(Gdk.CURRENT_TIME)

    def build_tree(self):
        self.channels = Gtk.TreeStore(str, str, bool, str, GdkPixbuf.Pixbuf)
        self.tree = Gtk.TreeView(model=self.channels, headers_visible=False, enable_search=False)
        self.tree.get_accessible().set_name('Logs')
        self.tree.get_selection().set_select_function(self.can_select, None)
        column = Gtk.TreeViewColumn('Logs')
        image = Gtk.CellRendererPixbuf()
        cell = Gtk.CellRendererText(ypad=1)
        column.pack_start(image, False)
        column.add_attribute(image, 'pixbuf', 4)
        column.pack_start(cell, True)
        column.add_attribute(cell, 'text', 0)
        column.add_attribute(cell, 'sensitive', 2)
        column.set_cell_data_func(cell, lambda col, render, model, it, *_: render.set_property("foreground", "#808080" if not model[it][2] and model[it][1] else None))
        self.tree.append_column(column)
        self.tree.set_tooltip_column(3)
        self.channel_handler = self.tree.get_selection().connect('changed', self.channel_changed)
        self.populate_sources([])
        return scroll(self.tree)

    def build_actions(self):
        panel = styled(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), 'actions')
        panel.pack_start(label('Actions', 'section', False), False, False, 0)
        self.buttons = {}
        for heading, commands in [
                ('Current Log', [('Find...', self.find), ('Clear Filters', self.clear_filters),
                                 ('Save Events As...', self.save), ('Refresh', self.refresh)]),
                ('Selected Event', [('Properties...', self.properties), ('Copy Details', self.copy_event),
                                    ('Next Event', lambda: self.navigate(1)), ('Previous Event', lambda: self.navigate(-1))])]:
            panel.pack_start(label(heading, 'head', False), False, False, 0)
            for name, callback in commands:
                button = Gtk.Button(label=name, relief=Gtk.ReliefStyle.NONE)
                button.get_child().set_xalign(0)
                button.connect('clicked', lambda _, fn=callback: fn())
                panel.pack_start(button, False, False, 0)
                self.buttons[name] = button
        panel.set_size_request(116, -1)
        return inset(panel)

    def build_menu(self):
        bar = Gtk.MenuBar()
        self.menu_items = {}
        for title, entries in [
                ('_File', [('_Save Events As...', self.save), (None, None), ('_Close', self.destroy)]),
                ('_Action', [('_Find...', self.find), ('Find _Next', lambda: self.navigate(1)),
                             ('Find Pre_vious', lambda: self.navigate(-1)), ('C_lear Filters', self.clear_filters),
                             (None, None), ('Event _Properties...', self.properties), ('_Copy Details', self.copy_event)]),
                ('_View', [('_Logs', self.left), ('_Filter Bar', self.toolbar), ('_Details Pane', self.detail_pane),
                           ('_Actions', self.actions), (None, None), ('_Refresh', self.refresh)]),
                ('_Help', [('_Using Event Viewer', self.help), ('_About Event Viewer', self.about)])]:
            heading = Gtk.MenuItem.new_with_mnemonic(title)
            menu = Gtk.Menu()
            for name, command in entries:
                if name is None:
                    menu.append(Gtk.SeparatorMenuItem())
                    continue
                if isinstance(command, Gtk.Widget):
                    item = Gtk.CheckMenuItem.new_with_mnemonic(name)
                    item.set_active(True)
                    item.connect('toggled', self.toggle, command)
                else:
                    item = Gtk.MenuItem.new_with_mnemonic(name)
                    item.connect('activate', lambda _, fn=command: fn())
                menu.append(item)
                self.menu_items[name.replace('_', '')] = item
            heading.set_submenu(menu)
            bar.append(heading)
            self.install_shared(menu)
        style_menus(bar)
        return bar

    def build_table(self):
        self.store = Gtk.ListStore(str, str, str, str, str, str, int, GdkPixbuf.Pixbuf)
        self.table = Gtk.TreeView(model=self.store, enable_search=False)
        self.table.get_accessible().set_name('Events')
        for n, (name, width) in enumerate([('Level', 92), ('Date', 78), ('Time', 64),
                                           ('Source', 112), ('Event ID', 74), ('Description', 320)]):
            column = Gtk.TreeViewColumn(name)
            if n == 0:
                image = Gtk.CellRendererPixbuf()
                column.pack_start(image, False)
                column.add_attribute(image, 'pixbuf', 7)
            cell = Gtk.CellRendererText(ellipsize=Pango.EllipsizeMode.END, ypad=1)
            column.pack_start(cell, True)
            column.add_attribute(cell, 'text', n)
            column.set_resizable(True)
            column.set_min_width(45)
            column.set_fixed_width(width)
            column.set_sizing(Gtk.TreeViewColumnSizing.FIXED)
            column.set_sort_column_id(n)
            self.table.append_column(column)
            self.store.set_sort_func(n, self.sort_rows, n)
        self.table.set_fixed_height_mode(True)
        self.table.get_selection().connect('changed', self.selection_changed)
        self.table.connect('row-activated', lambda *_: self.properties())
        return scroll(self.table)

    def toggle(self, item, widget):
        focus = self.get_focus()
        if focus and focus.is_ancestor(widget) and not item.get_active():
            self.table.grab_focus()
        widget.set_visible(item.get_active())

    def find(self):
        self.menu_items['Filter Bar'].set_active(True)
        self.query.grab_focus()
        self.query.select_region(0, -1)

    def key(self, window, event):
        if self.menubar.get_selected_item() is not None:
            return False
        key = event.keyval
        focus = self.get_focus()
        for control in (self.field, self.severity, self.period):
            if not focus or not (focus is control or focus.is_ancestor(control)):
                continue
            alt = event.state & Gdk.ModifierType.MOD1_MASK
            if (key in (Gdk.KEY_F4, Gdk.KEY_space, Gdk.KEY_Return) and not alt) or (key == Gdk.KEY_Down and alt):
                return self.open_choice(None, None, control)
            if key in (Gdk.KEY_Tab, Gdk.KEY_ISO_Left_Tab):
                order = (self.query, self.field, self.severity, self.period,
                         self.clear if self.clear.get_sensitive() else self.tree if self.left.get_visible() else self.table)
                delta = -1 if event.state & Gdk.ModifierType.SHIFT_MASK else 1
                order[order.index(control) + delta].grab_focus()
                return True
        if key == Gdk.KEY_F5:
            self.refresh()
        elif key == Gdk.KEY_F1:
            self.help()
        elif key == Gdk.KEY_F3:
            self.navigate(-1 if event.state & Gdk.ModifierType.SHIFT_MASK else 1)
        elif key in (Gdk.KEY_Return, Gdk.KEY_KP_Enter) and self.table.has_focus():
            self.properties()
        elif key == Gdk.KEY_Escape and self.query.has_focus():
            self.query.set_text('')
        elif event.state & Gdk.ModifierType.CONTROL_MASK and key in (Gdk.KEY_f, Gdk.KEY_F):
            self.find()
        elif event.state & Gdk.ModifierType.CONTROL_MASK and key in (Gdk.KEY_s, Gdk.KEY_S):
            self.save()
        elif event.state & Gdk.ModifierType.CONTROL_MASK and key in (Gdk.KEY_c, Gdk.KEY_C) and self.table.has_focus():
            self.copy_event()
        elif event.state & Gdk.ModifierType.MOD1_MASK and key == Gdk.KEY_F4:
            self.destroy()
        else:
            return False
        return True

    def closed(self, *_):
        self.alive = False
        self.generation += 1
        self.cancel_timer()

    def sort_rows(self, model, a, b, column):
        def key(it):
            if column in (1, 2):
                return self.index.events[model[it][6]]['time']
            value = (model[it][column] or '').casefold()
            if column == 4:
                return (0, int(value)) if value.isdecimal() else (1, value)
            return value
        left, right = key(a), key(b)
        return (left > right) - (left < right)

    def can_select(self, selection, model, path, selected, data=None):
        if selected:
            return True
        if not model[path][2]:
            self.status.set_text(model[path][3])
            return False
        return True

    def channel_changed(self, selection):
        model, it = selection.get_selected()
        if it is None:
            return
        key = model[it][1]
        source, channel = ('own', key[4:] or None) if key.startswith('own:') else (key, None)
        self.current_name = model[it][0]
        if (source, channel) == (self.source, self.channel):
            return
        self.active_uid = None
        self.channel = channel
        if source == self.source:
            self.apply_filter()
        else:
            self.source = source
            self.generation += 1
            self.cancel_timer()
            self.store.clear()
            self.index = EventIndex.build(())
            self.read_result = ReadResult(())
            self.heading.set_text(self.current_name)
            self.status.set_text('Reading events...')
            self.count.set_text('')
            self.refresh()

    def populate_sources(self, capabilities):
        if getattr(self, 'last_capabilities', None) == capabilities:
            return
        self.last_capabilities = capabilities
        # A focused tree can auto-select another row while being rebuilt. A catalogue
        # update must never silently change the log or override an in-flight request.
        with self.tree.get_selection().handler_block(self.channel_handler):
            self.rebuild_sources(capabilities)

    def rebuild_sources(self, capabilities):
        known = {c['id']: c for c in capabilities}
        selected = 'own:' + (self.channel or '') if self.source == 'own' else self.source
        self.channels.clear()
        own = self.channels.append(None, ['Win95LX Logs', 'own:', True, 'All Win95LX events', self.icon('cpl-system-16')])
        for name in ('Application', 'System', 'Security'):
            self.channels.append(own, [name, 'own:' + name, True, 'Win95LX ' + name, self.icon('shell32-small-1')])
        group = self.channels.append(None, ['Linux Logs', '', False, 'Choose a log below.', self.icon('shell32-small-5')])
        for source in SOURCES:
            cap = known.get(source.id, {})
            available = bool(cap.get('available'))
            reason = cap.get('reason') or 'The system log reader is unavailable. Check diagnostic service setup.'
            tip = source.path or 'System journal'
            self.channels.append(group, [SOURCE_NAMES.get(source.id, source.label), source.id, available,
                                         tip if available else reason, self.icon('shell32-small-1')])
        self.tree.expand_all()
        self.tree.get_selection().unselect_all()
        def select(model, path, it, _):
            if model[it][1] == selected:
                self.tree.get_selection().select_path(path)
                return True
            return False
        self.channels.foreach(select, None)

    def refresh(self):
        if self.reading or not self.alive:
            return
        self.reading = True
        self.cancel_timer()
        self.generation += 1
        self.status.set_text('Reading events...')
        self.update_actions()
        source = self.source
        def worker():
            try:
                client = LogClient()
                try:
                    capabilities = client.catalogue()
                except OSError:
                    capabilities = []
                result = read_events(self.path) if source == 'own' else client.read(source)
                index = EventIndex.build(result.events)
            except Exception:
                capabilities = None
                result = ReadResult((), error='The selected event source could not be read. Refresh to try again.')
                index = EventIndex.build(())
            GLib.idle_add(done, capabilities, result, index)
        def done(capabilities, result, index):
            if not self.alive:
                return False
            self.reading = False
            if capabilities is not None:
                self.populate_sources(capabilities)
            if source != self.source:
                self.refresh()
                return False
            self.store.clear()
            self.index, self.read_result = index, result
            self.apply_filter()
            return False
        Thread(target=worker, daemon=True).start()

    def cancel_timer(self):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = None

    def clear_filters(self, *_):
        self.query.set_text('')
        for combo in (self.field, self.severity, self.period):
            combo.set_active(0)
        self.apply_filter()

    def schedule_filter(self, *_):
        self.active_uid = None
        self.cancel_timer()
        self.generation += 1
        self.timer = GLib.timeout_add(100, self.apply_filter)
        self.update_actions()

    def apply_filter(self):
        self.cancel_timer()
        if not self.alive or self.reading:
            return False
        self.generation += 1
        generation = self.generation
        matches = matching(self.index, self.query.get_text(), self.channel, self.field.get_active(),
                           self.severity.get_active(), self.period.get_active(), time.time_ns() // 1000000)
        self.rendering = True
        target_uid = self.active_uid
        self.store.clear()
        self.detail_title.set_text('Event')
        show_record(self.views, None)
        self.update_actions()
        self.status.set_text('Filtering events...')
        self.count.set_text('')
        self.heading.set_text(self.current_name)
        target = None
        def batch():
            nonlocal target
            if not self.alive or generation != self.generation:
                return False
            for _ in range(80):
                i = next(matches, None)
                if i is None:
                    self.rendering = False
                    if len(self.store):
                        self.select(self.store.get_path(target) if target else Gtk.TreePath.new_first())
                    else:
                        self.selection_changed(self.table.get_selection())
                    self.show_status()
                    return False
                row = self.index.events[i]
                date, clock = format_time(row['time'])
                meta = row['metadata']
                level = kind(row)
                icon = self.icon({'Information':'message-icon-104', 'Warning':'message-icon-101', 'Error':'message-icon-103'}[level])
                item = self.store.append((level, date, clock, meta['log_provider'], meta['event_code'],
                                          ' '.join(row['message'].splitlines()), i, icon))
                if meta['uid'] == target_uid:
                    target = item
            return True
        GLib.idle_add(batch)
        return False

    def show_status(self):
        result = self.read_result
        n = len(self.store)
        self.heading.set_text(self.current_name + '     ' + ('1 event' if n == 1 else f'{n:,} events'))
        self.count.set_text(f'{n:,} of {len(self.index.events):,} loaded')
        if result.error:
            self.status.set_text(result.error)
        else:
            messages = []
            if not n:
                messages.append('No matching events.' if self.index.events else 'This log is empty.')
            if result.malformed:
                messages.append(f'{result.malformed} malformed records skipped.')
            if result.truncated:
                messages.append('Some records or fields were omitted by the reader.')
            self.status.set_text(' '.join(messages) or 'Ready')
        self.update_actions()

    def selected(self):
        model, it = self.table.get_selection().get_selected()
        return self.index.events[model[it][6]] if it is not None else None

    def select(self, path):
        self.table.set_cursor(path)
        self.table.scroll_to_cell(path, None, False, 0, 0)

    def navigate(self, delta):
        if self.timer:
            self.apply_filter()
            return
        if self.reading or self.rendering or not len(self.store):
            return
        model, it = self.table.get_selection().get_selected()
        position = model.get_path(it).get_indices()[0] if it is not None else -1
        self.select(Gtk.TreePath.new_from_indices([(position + delta) % len(model)]))

    def selection_changed(self, selection):
        if self.rendering:
            return
        row = self.selected()
        if row:
            meta = row['metadata']
            self.active_uid = meta['uid']
            self.detail_title.set_text('Event ' + meta['event_code'] + ', ' + meta['log_provider'])
        else:
            self.detail_title.set_text('Event')
        show_record(self.views, row)
        self.update_actions()

    def update_actions(self):
        ready = not (self.reading or self.rendering or self.timer)
        selected = bool(self.selected())
        filtered = bool(self.query.get_text() or self.field.get_active() or self.severity.get_active() or self.period.get_active())
        reasons = {
            'Refresh': 'A read is already in progress.',
            'Clear Filters': 'There are no active filters.',
            'Properties...': 'Select an event first.',
            'Copy Details': 'Select an event first.',
            'Save Events As...': 'Wait for the current operation.' if not ready or self.exporting else 'No events match this view.',
            'Next Event': 'Wait for events to load.' if not ready else 'At least two matching events are required.',
            'Previous Event': 'Wait for events to load.' if not ready else 'At least two matching events are required.',
        }
        self.clear.set_sensitive(filtered)
        self.clear.get_accessible().set_description('Reset all filters.' if filtered else reasons['Clear Filters'])
        for name, menu, enabled in (
                ('Refresh', 'Refresh', not self.reading),
                ('Clear Filters', 'Clear Filters', filtered),
                ('Properties...', 'Event Properties...', selected),
                ('Copy Details', 'Copy Details', selected),
                ('Save Events As...', 'Save Events As...', ready and len(self.store) and not self.exporting),
                ('Next Event', 'Find Next', ready and len(self.store) > 1),
                ('Previous Event', 'Find Previous', ready and len(self.store) > 1)):
            for widget in (self.buttons[name], self.menu_items[menu]):
                widget.set_sensitive(bool(enabled))
                widget.get_accessible().set_description(name if enabled else reasons[name])
                widget.set_tooltip_text(None if enabled else reasons[name])

    def copy_event(self):
        row = self.selected()
        if row:
            Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(json.dumps(row, ensure_ascii=False, indent=2), -1)
            self.status.set_text('Selected event details copied.')

    def save(self):
        if not self.buttons['Save Events As...'].get_sensitive():
            return
        path = choose_file(self, None, (('JSON Lines (*.jsonl)', ('*.jsonl',), '.jsonl'),), True, 'Events.jsonl')
        if not path or not self.alive:
            return
        rows = tuple(self.index.events[item[6]] for item in self.store)
        self.exporting = True
        self.update_actions()
        self.status.set_text('Saving events...')
        def worker():
            try:
                export_snapshot(path, rows)
                error = False
            except (OSError, ValueError):
                error = True
            GLib.idle_add(done, error)
        def done(error):
            if self.alive:
                self.exporting = False
                self.update_actions()
                if error:
                    self.status.set_text('Could not save events.')
                    message_box(self, 'Event Viewer', 'Could not save the file. Check the location and available space.', Gtk.MessageType.ERROR)
                else:
                    self.status.set_text(f'Saved {len(rows):,} events.')
            return False
        Thread(target=worker, daemon=True).start()

    def properties(self):
        row = self.selected()
        if not row:
            return
        dialog = Gtk.Dialog(title='Event Properties', transient_for=self, modal=True, destroy_with_parent=True)
        dialog.set_decorated(False)
        dialog.set_default_size(440, 350)
        dialog.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        styled(dialog, 'console')
        content = dialog.get_content_area()
        content.set_border_width(3)
        caption = Gtk.DrawingArea()
        caption.set_size_request(-1, 20)
        caption.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK | Gdk.EventMask.BUTTON_MOTION_MASK)
        drag = None
        def draw(area, cr):
            width = area.get_allocated_width()
            painter = Painter(cr, self.shell.font)
            painter.fill(0, 0, width, 20, FACE)
            painter.fill(0, 0, width, 18, NAVY)
            painter.text('Event Properties', 4, 2, LIGHT, bold=True)
            painter.caption_button('close', width - 18, 2)
        def press(area, event):
            nonlocal drag
            if event.button == 1:
                x, y = dialog.get_position()
                drag = 'close' if event.x >= area.get_allocated_width()-20 else (event.x_root-x, event.y_root-y)
            return True
        def motion(area, event):
            if isinstance(drag, tuple):
                dialog.move(max(0, int(event.x_root-drag[0])), max(0, int(event.y_root-drag[1])))
            return True
        def release(area, event):
            nonlocal drag
            if drag == 'close' and area.get_allocated_width()-20 <= event.x < area.get_allocated_width() and 0 <= event.y < 20:
                dialog.response(Gtk.ResponseType.CLOSE)
            drag = None
            return True
        caption.connect('draw', draw)
        caption.connect('button-press-event', press)
        caption.connect('motion-notify-event', motion)
        caption.connect('button-release-event', release)
        content.pack_start(caption, False, False, 0)
        book, views = details_book()
        content.pack_start(book, True, True, 2)
        show_record(views, row)
        for view in views:
            view.connect('populate-popup', self.popup_style)
        dialog.add_button('_Close', Gtk.ResponseType.CLOSE).set_size_request(75, 23)
        dialog.set_default_response(Gtk.ResponseType.CLOSE)
        self.install_shared(dialog)
        dialog.show_all()
        try:
            run_dialog(dialog)
        finally:
            dialog.destroy()

    def help(self):
        message_box(self, 'Event Viewer', 'Ctrl+F filters loaded events. F3 and Shift+F3 move between matches. F5 refreshes the log.\n\n'
                    'Gray Linux logs require the log reader and a configured source. Select a gray name for its status. '
                    'Save requires matching events. Select a row to copy or inspect it. Navigation needs two rows. '
                    'Clear is available when a filter is set. Saved files include full details.', Gtk.MessageType.INFO)

    def about(self):
        message_box(self, 'Event Viewer', 'Win95LX Event Viewer\nRead-only diagnostics for Win95LX and Linux.\nOCSF 1.3 event records.', Gtk.MessageType.INFO)
