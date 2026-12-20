"""Native heading typography; GTK keeps the label, mnemonic and input owner.

Initial consumer: WordPad. Its USER menu rectangle is the requested menu height;
its band adds two trailing rows, including the shadow before the toolbar.
"""
from win95lx.control_panel.theme_appearance import appearance

ALPHABET='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'

def heading_padding(font):
    """Measured USER character-cell margin, not a fixed six-pixel inset."""
    cell=(font.width(ALPHABET)//26+1)//2
    if not 1<=cell<=128:raise ValueError('Invalid menu character cell.')
    return cell

def heading_geometry(font, label, height, *, padding=None):
    if type(height) is not int or height < 1:
        raise ValueError('A realized native menu height is required.')
    text = label.replace('_', '')
    mnemonic = label.index('_') if '_' in label else None
    padding=heading_padding(font)if padding is None else padding
    return text, mnemonic, font.width(text) + 2*padding, max(0, (height - 1 - font.height) // 2)


def draw_heading(p, label, width, height, *, selected=False, enabled=True,padding=None):
    font = appearance.font('menu', p.font)
    padding=heading_padding(font)if padding is None else padding
    text, mnemonic, _, top = heading_geometry(font, label, height,padding=padding)
    p.fill(0, 0, width, height, 'Hilight' if selected else 'Menu')
    ink = 'HilightText' if selected else 'MenuText' if enabled else 'GrayText'
    underline=getattr(font,'ascent',font.height-2)+1
    if not selected and not enabled:
        p.menu_text(text, padding+1, top + 1, 'ButtonHilight', mnemonic,underline_y=underline)
    p.menu_text(text, padding, top, ink, mnemonic,underline_y=underline)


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
    prepared_padding=[None]
    prepared_right=[0]
    def painter(widget,cr):
        owner=widget.get_toplevel()
        register=getattr(owner,'win95_register_qualified_region',None)
        state=appearance.color_state
        m=cr.get_matrix()
        if (state is not None and state.dynamic and callable(register)
                and(m.xx,m.yx,m.xy,m.yy)==(1,0,0,1)
                and m.x0==int(m.x0)and m.y0==int(m.y0)):
            from win95lx.assets.live_regions import LiveContext
            cr=LiveContext(cr,widget.get_allocated_width(),widget.get_allocated_height(),
                origin=(int(m.x0),int(m.y0)))
            register(cr.region)
        return Painter(cr,fallback)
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
            draw_heading(painter(widget,cr), label, widget.get_allocated_width(), height,
                         selected=selected, enabled=widget.get_sensitive(),padding=prepared_padding[0])
            return False
        item.connect_after('draw', draw)
        headings.append((item, label))
    def update():
        font = appearance.font('menu', fallback)
        height = appearance.metric('menu_height')
        prepared_padding[0]=heading_padding(font)
        prepared_right[0]=0
        for item, label in headings:
            _, _, width, _ = heading_geometry(font, label, height,padding=prepared_padding[0])
            item.set_size_request(width, height)
            prepared_right[0]+=width
        bar.set_size_request(-1, height + 2)
        bar.queue_draw()
    def edge(widget, cr):
        p=painter(widget,cr);width=widget.get_allocated_width();height=widget.get_allocated_height()
        if prepared_right[0]<width:p.fill(prepared_right[0],0,width-prepared_right[0],height-2,'Menu')
        draw_band_edge(p,width,height)
        return False
    def close(*_):
        if update in appearance.listeners:
            appearance.listeners.remove(update)
        headings.clear()
    appearance.listeners.append(update)
    bar.connect_after('draw', edge)
    bar.connect('destroy', close)
    update()
