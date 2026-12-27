"""Shared opt-in GTK control theme binding for Win95LX-owned dialogs.

Colors are semantic system roles. Attach to the root before showing descendants;
remove provider/listener on destroy. Actual pixels/states need consumer tests.
"""
import json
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


class SystemDialog(Gtk.Dialog):
    """GTK dialogs in the shared toolbox inherit semantic styling on creation."""
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        bind_system_controls(self)
