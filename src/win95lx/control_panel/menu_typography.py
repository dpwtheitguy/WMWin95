"""Native heading typography; GTK keeps the label, mnemonic and input owner.

Initial consumer: WordPad. Its USER menu rectangle is the requested menu height;
its band adds two trailing rows, including the shadow before the toolbar.
"""
from win95lx.control_panel.theme_appearance import appearance


def heading_geometry(font, label, height):
    if type(height) is not int or height < 1:
        raise ValueError('A realized native menu height is required.')
    text = label.replace('_', '')
    mnemonic = label.index('_') if '_' in label else None
    return text, mnemonic, font.width(text) + 12, max(0, (height - 1 - font.height) // 2)


def draw_heading(p, label, width, height, *, selected=False, enabled=True):
    font = appearance.font('menu', p.font)
    text, mnemonic, _, top = heading_geometry(font, label, height)
    p.fill(0, 0, width, height, 'Hilight' if selected else 'Menu')
    ink = 'HilightText' if selected else 'MenuText' if enabled else 'GrayText'
    if not selected and not enabled:
        p.menu_text(text, 7, top + 1, 'ButtonHilight', mnemonic)
    p.menu_text(text, 6, top, ink, mnemonic)


def draw_band_edge(p,width,height):
    """The two rows below heading HWNDs use Face then Shadow, not Menu."""
    p.fill(0,height-2,width,1,'ButtonFace')
    p.fill(0,height-1,width,1,'ButtonShadow')


def install_wordpad_headings(bar, fallback):
    """Bind qualified text to original GtkMenuItems, without event overlays."""
    from gi.repository import Gtk, Pango
    from win95lx.shell.widgets import Painter
    provider = Gtk.CssProvider()
    provider.load_from_data(b'''
menubar {padding:0;min-height:0;border:0;margin:0;box-shadow:none;}
menubar > menuitem {padding:0;min-height:0;min-width:0;border:0;box-shadow:none;}
''')
    bar.get_style_context().add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 10)
    headings = []
    for item in bar.get_children():
        child = item.get_child()
        label = item.get_label()
        # The original sole GtkAccelLabel remains the mnemonic target.
        child.set_opacity(0)
        child.set_ellipsize(Pango.EllipsizeMode.END)
        child.set_width_chars(0)
        child.set_max_width_chars(0)
        child.set_mnemonic_widget(item)
        item.set_margin_bottom(2)
        item.get_style_context().add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 10)
        item.get_accessible().set_name(label.replace('_', ''))
        def draw(widget, cr, label=label):
            height = appearance.metric('menu_height')
            selected = bool(widget.get_state_flags() & (Gtk.StateFlags.PRELIGHT | Gtk.StateFlags.SELECTED))
            draw_heading(Painter(cr, fallback), label, widget.get_allocated_width(), height,
                         selected=selected, enabled=widget.get_sensitive())
            return False
        item.connect_after('draw', draw)
        headings.append((item, label))
    def update():
        font = appearance.font('menu', fallback)
        height = appearance.metric('menu_height')
        for item, label in headings:
            _, _, width, _ = heading_geometry(font, label, height)
            item.set_size_request(width, height)
        bar.set_size_request(-1, height + 2)
        bar.queue_draw()
    def edge(widget, cr):
        draw_band_edge(Painter(cr,fallback),widget.get_allocated_width(),widget.get_allocated_height())
        return False
    def close(*_):
        if update in appearance.listeners:
            appearance.listeners.remove(update)
        headings.clear()
    appearance.listeners.append(update)
    bar.connect_after('draw', edge)
    bar.connect('destroy', close)
    update()
