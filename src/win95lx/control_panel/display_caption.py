"""Restore semantic Display nonclient ink after native fixed body artwork.

This does not theme or palette-swap the client artwork. Caption metrics remain
at the measured fixed Display frame size until its layout migration is gated.
"""
from win95lx.control_panel.theme_appearance import appearance, DEFAULT_COLORS, DEFAULT_FONTS


def draw(p, win, shell):
    # Keep exact stock raster including its native title placement untouched.
    themed=(appearance.values['colors']!=DEFAULT_COLORS or
            appearance.values['fonts']['caption']!=DEFAULT_FONTS['caption'])
    active=win is shell.state.active and shell.canvas_activation.canvas_active()
    if not themed and active:return
    x,y=win.x+3,win.y+3
    # Native fixed Display capture has two command buttons starting at x364.
    # Never paint over their authored glyphs or over the adjacent outer frame.
    width=min(win.width-6,361)
    p.fill(x,y,width,17,'ActiveTitle' if active else 'InactiveTitle')
    font=appearance.font('caption',p.font)
    p.cr.save();p.cr.rectangle(x+2,y,max(0,width-4),17);p.cr.clip()
    p.text(win.title,x+2,y+max(0,(17-font.height)//2),
           'TitleText' if active else 'InactiveTitleText',
           bold=font is p.font,role='caption')
    p.cr.restore()
