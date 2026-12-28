"""Shared opt-in GTK control theme binding for Win95LX-owned dialogs.

Colors are semantic system roles. Attach to the root before showing descendants;
remove provider/listener on destroy. Actual pixels/states need consumer tests.
"""
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk
from win95lx.control_panel.theme_appearance import appearance

def bind_system_controls(dialog,*,variant='standard'):
    if variant not in('standard','console'):raise ValueError('Unknown system control variant.')
    if variant=='console':dialog.get_style_context().add_class('win95-console')
    dialog.get_style_context().add_class('win95-controls')
    provider=Gtk.CssProvider()
    def update():
        font=appearance.values['fonts']['message']
        from win95lx.control_panel.gtk_theme_css import system_css
        css=system_css({role:appearance.display_color(role)for role in appearance.values['colors']},font,variant)
        provider.load_from_data(css)
    update();appearance.listeners.append(update)
    Gtk.StyleContext.add_provider_for_screen(dialog.get_screen(),provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION+(3 if variant=='console'else 1))
    def close(*_):
        if update in appearance.listeners:appearance.listeners.remove(update)
        Gtk.StyleContext.remove_provider_for_screen(dialog.get_screen(),provider)
    dialog.connect('destroy',close)


# win95lx-theme-allow[gtk]: because this shared base binds system roles at construction while retaining GTK modal ownership and response handling.
class SystemDialog(Gtk.Dialog):
    """GTK dialogs in the shared toolbox inherit semantic styling on creation."""
    def __init__(self,*args,variant='standard',**kwargs):
        super().__init__(*args,**kwargs)
        bind_system_controls(self,variant=variant)

class TextPromptDialog(SystemDialog):
    """Reusable name-entry prompt; caller owns validation and result handling."""
    def __init__(self,parent,title,original='',*,accept_label='_OK'):
        super().__init__(title=title,transient_for=parent,modal=True)
        self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT);self.set_decorated(False)
        content=self.get_content_area();content.set_border_width(4)
        self.caption=Gtk.Label(label=title,xalign=0);self.caption.get_style_context().add_class('win95-caption')
        content.pack_start(self.caption,False,False,0)
        self.entry=Gtk.Entry(text=original,activates_default=True,margin=10)
        content.pack_start(self.entry,False,False,0)
        self.add_buttons(accept_label,Gtk.ResponseType.OK,'_Cancel',Gtk.ResponseType.CANCEL)
        self.set_default_response(Gtk.ResponseType.OK)
        content.show_all();self.entry.grab_focus();self.entry.select_region(0,-1)


class NoticeDialog(SystemDialog):
    """Reusable fallback notice; original-art message boxes keep their own path."""
    def __init__(self,parent,title,text,icon,buttons,default):
        super().__init__(title=title,transient_for=parent,modal=True)
        self.set_decorated(False);self.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        self.set_default_size(340,116)
        content=self.get_content_area();content.set_border_width(4)
        caption=Gtk.Label(label=title,xalign=0);caption.get_style_context().add_class('win95-caption')
        content.pack_start(caption,False,False,0)
        row=Gtk.Box(spacing=12,margin=10)
        row.pack_start(Gtk.Image.new_from_icon_name(icon,Gtk.IconSize.DIALOG),False,False,0)
        row.pack_start(Gtk.Label(label=text,xalign=0,wrap=True,max_width_chars=44),True,True,0)
        content.pack_start(row,True,True,0)
        for label,response in buttons:self.add_button(label,response).set_size_request(72,-1)
        self.set_default_response(default);content.show_all()


def watch_system_appearance(widget,callback=None):
    """Redraw a role-painted widget on live changes; detach with its lifetime."""
    listener=callback if callback is not None else widget.queue_draw
    if not callable(listener):raise TypeError('An appearance callback must be callable.')
    watchers=getattr(widget,'_win95_appearance_watchers',None)
    if watchers is None:watchers=[];widget._win95_appearance_watchers=watchers
    if listener in watchers:return listener
    watchers.append(listener);appearance.listeners.append(listener)
    def close(*_):
        if listener in appearance.listeners:appearance.listeners.remove(listener)
        if listener in watchers:watchers.remove(listener)
    widget.connect('destroy',close)
    return listener

# win95lx-theme-allow[gtk]: because this shared host binds system control roles before children while retaining GTK window lifecycle and accessory framing.
class SystemWindow(Gtk.Window):
    def __init__(self,*args,variant='standard',**kwargs):
        super().__init__(*args,**kwargs)
        bind_system_controls(self,variant=variant)
