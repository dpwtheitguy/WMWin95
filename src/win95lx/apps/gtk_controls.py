"""Shared opt-in GTK control theme binding for Win95LX-owned dialogs.

Colors are semantic system roles. Attach to the root before showing descendants;
remove provider/listener on destroy. Actual pixels/states need consumer tests.
"""
import json
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk
from win95lx.control_panel.theme_appearance import appearance

def bind_system_controls(dialog):
    dialog.get_style_context().add_class('win95-controls')
    provider=Gtk.CssProvider()
    def update():
        def color(role):return '#%02x%02x%02x'%tuple(appearance.display_color(role))
        font=appearance.values['fonts']['message']
        css=f'''.win95-controls {{ background:{color('ButtonFace')}; color:{color('ButtonText')}; font-family:{json.dumps(font['family'])}; font-size:{abs(font['height'])}px; }}
.win95-controls * {{ transition:none;animation:none;opacity:1; }}
.win95-controls entry, .win95-controls treeview {{ background:{color('Window')}; color:{color('WindowText')}; border-radius:0; }}
.win95-controls entry selection, .win95-controls treeview:selected {{ background:{color('Hilight')};color:{color('HilightText')}; }}
.win95-controls button {{ background-image:none;background:{color('ButtonFace')};color:{color('ButtonText')};border-radius:0; }}
.win95-controls .win95-caption {{ background:{color('ActiveTitle')};color:{color('TitleText')};padding:3px;font-weight:bold; }}
.win95-controls button, .win95-controls button:hover, .win95-controls button:focus, .win95-controls combobox button {{ background-image:none;box-shadow:none;border:1px solid;border-color:{color('ButtonHilight')} {color('ButtonDkShadow')} {color('ButtonDkShadow')} {color('ButtonHilight')}; }}
.win95-controls button:active {{ background:{color('ButtonFace')};border-color:{color('ButtonShadow')} {color('ButtonHilight')} {color('ButtonHilight')} {color('ButtonShadow')}; }}
.win95-controls checkbutton check {{ background-image:none;background:{color('Window')};color:{color('WindowText')};border:1px solid {color('ButtonShadow')};border-radius:0;box-shadow:none; }}
.win95-controls checkbutton check:checked {{ background-image:none;background:{color('Window')};color:{color('WindowText')}; }}
.win95-controls checkbutton:disabled check {{ background:{color('ButtonFace')};color:{color('GrayText')}; }}
.win95-controls entry {{ background-image:none;box-shadow:none;border:1px solid {color('ButtonShadow')}; }}
.win95-controls *:disabled {{ color:{color('GrayText')}; }}'''
        provider.load_from_data(css.encode())
    update();appearance.listeners.append(update)
    Gtk.StyleContext.add_provider_for_screen(dialog.get_screen(),provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION+1)
    def close(*_):
        if update in appearance.listeners:appearance.listeners.remove(update)
        Gtk.StyleContext.remove_provider_for_screen(dialog.get_screen(),provider)
    dialog.connect('destroy',close)


# win95lx-theme-allow[gtk]: because this shared base binds system roles at construction while retaining GTK modal ownership and response handling.
class SystemDialog(Gtk.Dialog):
    """GTK dialogs in the shared toolbox inherit semantic styling on creation."""
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        bind_system_controls(self)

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
