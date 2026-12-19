"""Prepare IE4 control fonts outside painting, without changing live settings.

Ownership is checked against original WM_GETFONT records. Caption/client metric
realization, toolbar wrapping and the live owner transaction remain separate.
"""
from dataclasses import dataclass
from types import MappingProxyType
from win95lx.control_panel.theme_appearance import FONT_DEFAULT,validate_fonts
from win95lx.shell.explorer_layout import IE4Metrics

TOOLBAR_LABELS=('Back','Forward','Up','Cut','Copy','Paste','Undo','Delete','Properties','Views')


@dataclass(frozen=True)
class PreparedExplorerFonts:
    header: object
    menu: object
    toolbar: object
    address: object
    status: object
    records: object

    def toolbar_size(self):
        """Measured IE4 English labels with16px command artwork and at most two rows.

        Long labels break at the69px text boundary; the button then shrinks
        to its widest line. A constant76px cap fails the Sports preset.
        This supplies the observed stock/preset plan, not arbitrary translated
        toolbars, custom image sizes or a native button-placement acceptance.
        """
        lines=[]
        for label in TOOLBAR_LABELS:
            remainder=label;wrapped=[]
            while remainder:
                length=max((i for i in range(1,len(remainder)+1)
                            if self.toolbar.width(remainder[:i])<=69),default=0)
                if not length or len(wrapped)==2:
                    raise ValueError('The toolbar label exceeds the qualified wrapping range.')
                wrapped.append(remainder[:length]);remainder=remainder[length:]
            lines.append(wrapped)
        width=max(24,max(self.toolbar.width(line)for group in lines for line in group)+7)
        rows=max(map(len,lines))
        return width,27+rows*self.toolbar.height

    def metrics(self,caption,*,toolbar_button_height):
        """Combine font cells with separately realized chrome/button geometry."""
        return IE4Metrics(caption,self.header.height,self.menu.height,
                          self.status.height,toolbar_button_height)


def prepare(runtime,fallback):
    """Resolve and warm the complete candidate before the caller publishes it.

    The header changes caption weight to normal and preserves its other styles.
    Menu/status retain their own records; toolbar and entry use the icon font.
    No role record, persisted file or existing prepared set is mutated here.
    """
    values=validate_fonts(runtime.values['fonts'])
    records={'header':dict(values['caption'],weight=400),'menu':values['menu'],
             'toolbar':values['icon'],'address':values['icon'],'status':values['status']}
    resolved={};cache={}
    for role,record in records.items():
        identity=tuple(sorted(record.items()))
        if identity not in cache:
            if record==FONT_DEFAULT:font=fallback
            elif runtime.font_resolver is None:raise ValueError('The selected Explorer font is unavailable.')
            else:font=runtime.font_resolver(record,fallback)
            if font is None:raise ValueError('The selected Explorer font is unavailable.')
            if type(font.height)is not int or not 1<=font.height<=128:
                raise ValueError('The selected Explorer font has invalid metrics.')
            for code in range(32,127):font.glyph(chr(code))
            cache[identity]=font
        resolved[role]=cache[identity]
    immutable=MappingProxyType({role:MappingProxyType(dict(record))for role,record in records.items()})
    return PreparedExplorerFonts(**resolved,records=immutable)
