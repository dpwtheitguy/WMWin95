"""Cached XDG desktop launchers. Gio owns Exec parsing and process launching."""
from dataclasses import dataclass

# These packages already have native or package-specific menu providers.
SUPPRESSED=frozenset(('win95lx-event-viewer.desktop','win95lx-calculator.desktop'))

@dataclass(frozen=True)
class Application:
    ident:str
    name:str
    folder:object
    icon:object
    launcher:object

class DesktopApplications:
    def __init__(self):self.applications={}
    def refresh(self,infos=None):
        if infos is None:
            from gi.repository import Gio
            infos=Gio.AppInfo.get_all()
        candidate={}
        for app in infos:
            try:
                ident=app.get_id();name=app.get_display_name()
                if not ident or ident in SUPPRESSED or ident.startswith('retro-explorer')or not app.should_show()or not name:continue
                categories=(app.get_categories()or'').split(';')if hasattr(app,'get_categories')else()
                folder='games'if'Game'in categories else'accessories'if'Utility'in categories else 0
                candidate[ident]=Application(ident,name,folder,app.get_icon(),app)
            except (AttributeError,TypeError,ValueError):continue
        self.applications=candidate
        return tuple(candidate.values())
    def entries(self,folder):
        return tuple((app.name,'xdg:'+app.ident,('installed-application',app.ident))
                     for app in sorted(self.applications.values(),key=lambda a:(a.name.casefold(),a.ident))if app.folder==folder)
    def launch(self,ident,context=None):
        app=self.applications.get(ident)
        if app is None:raise FileNotFoundError('This program is no longer installed. Refresh the Start menu.')
        return app.launcher.launch([],context)
