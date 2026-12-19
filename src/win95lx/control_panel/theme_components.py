"""Typed appearance component ownership shared by pending and applied themes.

Measured on the prepared Plus95 OSR2.5+IE4 reference. Font names/styles own the
entire ICON LOGFONT and NCM fields other than height/width. Font/window sizes
own five NCM sizes and window metrics. Positive LOGFONT width remains an
unmeasured native profile: all exported reference widths are zero.
"""
from copy import deepcopy
from win95lx.control_panel.theme_appearance import validate_fonts,validate_metrics


def compose_fonts(preset,current,*,styles,sizes):
    """Return a detached validated font record; never write a provider."""
    old=validate_fonts(current);new=validate_fonts(preset)
    result=deepcopy(new if styles else old)
    for role,record in result.items():
        if role=='icon':continue
        source=new if sizes else old
        for field in ('height','width'):record[field]=source[role][field]
    return result


def compose_metrics(preset,current):
    """Merge measured window metrics, retaining unqualified ICON spacing.

    Metrics-only and Icons-only NativeApply preserve these three fields.
    A stored THM value alone is not proof that the Themes engine applies it.
    Direct Display/Appearance icon-spacing controls remain independent.
    """
    result=validate_metrics(preset);old=validate_metrics(current)
    for field in ('icon_spacing_x','icon_spacing_y','icon_wrap'):result[field]=old[field]
    return result


def appearance_effects(theme,components,providers):
    """Plan selected effects, including font sizes implied by Metrics.

    This is an explicit ThemeController adapter, not a change to generic
    provider semantics. Read current fonts before any transaction writes.
    Three-component historical definitions require no appearance providers.
    Missing font data in a partial definition cannot invent a font-size target.
    """
    selected=tuple(components)
    values={name:deepcopy(theme[name])for name in selected}
    if 'metrics'in selected:
        capture=getattr(providers.get('metrics'),'export_current',None)
        if capture is None:raise ValueError('The current icon spacing cannot be read before applying these window sizes.')
        values['metrics']=compose_metrics(values['metrics'],capture())
    affect_fonts=('fonts'in selected or 'metrics'in selected)and 'fonts'in theme
    implied=None
    if affect_fonts:
        provider=providers.get('fonts')
        capture=getattr(provider,'export_current',None)
        if capture is None:raise ValueError('The current fonts cannot be read before applying these theme components.')
        current=validate_fonts(capture())
        fonts=compose_fonts(theme['fonts'],current,styles='fonts'in selected,sizes='metrics'in selected)
        if 'fonts'in selected:values['fonts']=fonts
        elif fonts!=current:implied=fonts
    effects=[]
    for name in selected:
        if name=='metrics'and implied is not None:effects.append(('fonts',implied))
        effects.append((name,values[name]))
    return tuple(effects)

def appearance_matches(theme,components,providers):
    """Compare only fields actually owned by the selected appearance parts.

    This validates saved effect history, not a native initial chooser selection
    or proof that an entire theme is active. Native reopen UI is a separate
    caller policy; the original measured partial workflows reopen at Current.
    """
    selected=tuple(components);result={};actual_fonts=None
    if ('fonts'in selected or 'metrics'in selected)and 'fonts'in theme:
        capture=getattr(providers.get('fonts'),'export_current',None)
        if capture is None:return {name:False for name in selected if name in ('fonts','metrics')}
        actual_fonts=validate_fonts(capture());preset=validate_fonts(theme['fonts'])
        if 'fonts'in selected:
            matches=True
            for role,record in preset.items():
                fields=record if role=='icon'else (name for name in record if name not in ('height','width'))
                if any(actual_fonts[role][name]!=record[name]for name in fields):matches=False
            result['fonts']=matches
    if 'metrics'in selected:
        capture=getattr(providers.get('metrics'),'export_current',None)
        if capture is None:result['metrics']=False;return result
        actual=validate_metrics(capture());preset_metrics=validate_metrics(theme['metrics'])
        matches=all(actual[name]==value for name,value in preset_metrics.items()if name not in ('icon_spacing_x','icon_spacing_y','icon_wrap'))
        if actual_fonts is not None:
            preset_fonts=validate_fonts(theme['fonts'])
            matches=matches and all(actual_fonts[role][field]==record[field]for role,record in preset_fonts.items()if role!='icon'for field in ('height','width'))
        result['metrics']=matches
    return result
