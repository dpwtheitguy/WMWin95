"""Measured English Windows95 Explorer Edit popup geometry and hit targets."""
from win95lx.shell.widgets import menu_frame
from win95lx.control_panel.theme_appearance import appearance

WIDTH=156
ROW_HEIGHT=17
SEPARATOR_HEIGHT=9
MNEMONICS={'undo':'u','cut':'t','copy':'c','paste':'p','paste-shortcut':6,'select-all':'a','invert':'i'}

def key_for(command):
    return 's' if command=='paste-shortcut' else MNEMONICS.get(command)

def height(rows):
    return 6+sum(SEPARATOR_HEIGHT if row is None else ROW_HEIGHT for row in rows)

def draw(p,x,y,rows,highlight,hit,win):
    """Disabled initial keyboard selection is painted, never activated."""
    h=height(rows)
    menu_frame(p,x,y,WIDTH,h)
    p.fill(x+WIDTH-1,y,1,1,'ButtonDkShadow');p.fill(x,y+h-1,1,1,'ButtonDkShadow')
    hit(x,y,WIDTH,h,('dismiss',))
    targets=[];top=y+3
    for row in rows:
        if row is None:
            p.fill(x+3,top+3,WIDTH-6,1,'ButtonShadow')
            p.fill(x+3,top+4,WIDTH-6,1,'ButtonHilight')
            top+=SEPARATOR_HEIGHT;continue
        label,shortcut,command,enabled=row
        selected=highlight==command
        if selected:p.fill(x+3,top,WIDTH-6,ROW_HEIGHT,'Hilight')
        color='HilightText' if selected and enabled else 'GrayText' if not enabled else 'MenuText'
        mnemonic=MNEMONICS.get(command)
        if not enabled and not selected and appearance.color('Menu')==appearance.color('ButtonFace'):
            p.menu_text(label,x+25,top+2,'ButtonHilight',mnemonic);p.text(shortcut,x+107,top+2,'ButtonHilight')
        p.menu_text(label,x+24,top+1,color,mnemonic);p.text(shortcut,x+106,top+1,color)
        action=('drive-edit',win,command) if enabled else None
        if enabled:hit(x+3,top,WIDTH-6,ROW_HEIGHT,action)
        targets.append((x+3,top,command,action))
        top+=ROW_HEIGHT
    return targets
