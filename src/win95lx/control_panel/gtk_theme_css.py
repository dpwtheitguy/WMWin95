"""Semantic GTK control CSS. No app-specific RGB replacements or runtime IO."""
import json

def system_css(colors,font,variant='standard'):
    if variant not in('standard','console'):raise ValueError('Unknown system control variant.')
    def color(role):return '#%02x%02x%02x'%tuple(colors[role])
    font_css=''if variant=='console'else f'font-family:{json.dumps(font["family"])}; font-size:{abs(font["height"])}px;'
    css=f'''.win95-controls {{ background:{color('ButtonFace')}; color:{color('ButtonText')}; {font_css} }}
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
    if variant=='console':
        # This color migration preserves the console's measured layout/font CSS.
        css+=console_css(color)
    return css.encode()


def console_css(color):
    return f"""
.win95-console {{ background:{color('ButtonFace')};color:{color('ButtonText')}; }}
.win95-console .system-bar, .win95-console .system-status {{ border-color:{color('ButtonShadow')} {color('ButtonHilight')} {color('ButtonHilight')} {color('ButtonShadow')}; }}
.win95-console .system-head {{ background:{color('ButtonShadow')};color:{color('ButtonHilight')}; }}
.win95-console .system-section {{ background:{color('ButtonFace')};color:{color('ButtonText')};border-color:{color('ButtonHilight')} {color('ButtonDkShadow')} {color('ButtonDkShadow')} {color('ButtonHilight')};box-shadow:inset -1px -1px {color('ButtonShadow')}; }}
.win95-console .system-actions {{ background:{color('Window')};color:{color('WindowText')}; }}
.win95-console .system-inset, .win95-console entry, .win95-console combobox {{ background:{color('Window')};color:{color('WindowText')};border-color:{color('ButtonShadow')} {color('ButtonHilight')} {color('ButtonHilight')} {color('ButtonShadow')};box-shadow:inset 1px 1px {color('ButtonDkShadow')},inset -1px -1px {color('ButtonFace')}; }}
.win95-console entry {{ caret-color:{color('WindowText')}; }}
.win95-console entry selection,.win95-console text selection {{ background:{color('Hilight')};color:{color('HilightText')}; }}
.win95-console button.text-button:not(.flat), .win95-console treeview header button:not(.flat) {{ background:{color('ButtonFace')};color:{color('ButtonText')};border-color:{color('ButtonHilight')} {color('ButtonDkShadow')} {color('ButtonDkShadow')} {color('ButtonHilight')};box-shadow:inset -1px -1px {color('ButtonShadow')}; }}
.win95-console button.text-button:active:not(.flat), .win95-console treeview header button:active:not(.flat) {{ border-color:{color('ButtonDkShadow')} {color('ButtonHilight')} {color('ButtonHilight')} {color('ButtonDkShadow')};box-shadow:inset 1px 1px {color('ButtonShadow')}; }}
.win95-console button.text-button:disabled, .win95-console button:disabled label {{ color:{color('GrayText')}; }}
.win95-console button:focus,.win95-console treeview:focus {{ outline-color:{color('ButtonText')}; }}
.win95-console combobox button:not(.flat) {{ background:{color('Window')};border:0;box-shadow:none; }}
.win95-console combobox arrow {{ color:{color('ButtonText')};background:{color('ButtonFace')};border-color:{color('ButtonHilight')} {color('ButtonDkShadow')} {color('ButtonDkShadow')} {color('ButtonHilight')};box-shadow:inset -1px -1px {color('ButtonShadow')}; }}
.win95-console treeview {{ background:{color('Window')};color:{color('WindowText')}; }}
.win95-console treeview:selected,.win95-console treeview:selected:focus {{ background:{color('Hilight')};color:{color('HilightText')}; }}
.win95-console treeview:selected:not(:focus) {{ background:{color('ButtonFace')};color:{color('ButtonText')}; }}
.win95-console textview,.win95-console textview text {{ background:{color('Window')};color:{color('WindowText')}; }}
.win95-console notebook,.win95-console notebook header,.win95-console notebook stack {{ background:{color('ButtonFace')};background-image:none; }}
.win95-console notebook tab {{ background:{color('ButtonFace')};background-image:none;border-color:{color('ButtonHilight')} {color('ButtonDkShadow')} {color('ButtonHilight')} {color('ButtonHilight')}; }}
.win95-console notebook tab:checked {{ border-bottom-color:{color('ButtonFace')}; }}
.win95-console notebook tab label {{ color:{color('ButtonText')}; }}
.win95-console notebook stack {{ border-color:{color('ButtonHilight')} {color('ButtonShadow')} {color('ButtonShadow')} {color('ButtonHilight')}; }}
.win95-console paned > separator {{ background:{color('ButtonFace')}; }}
.win95-console .system-actions button.flat {{ background:{color('Window')};color:{color('WindowText')};border:0;box-shadow:none; }}
.win95-console .system-actions button.flat:hover,.win95-console .system-actions button.flat:active {{ background:{color('Hilight')};color:{color('HilightText')}; }}
.win95-console .system-actions button.flat:disabled {{ background:{color('Window')};color:{color('GrayText')}; }}
"""
