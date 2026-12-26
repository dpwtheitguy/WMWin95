"""Measured chrome for the Explorer window with its optional toolbars hidden."""

import cairo

from win95lx.shell.menu_layout import explorer_menubar
from win95lx.shell.widgets import uses_standard_colors

STRIP_TOP = 22
MENU_TOP = 25
MENU_HEIGHT = 22
POPUP_TOP = 45
PANE_X = 6
PANE_Y = 54
PANE_BOTTOM = 24


def draw(p, win, artwork, hit):
    x, y, w, h = win.x, win.y, win.width, win.height
    p.bevel(x+4, y+52, w-8, h-74, True)
    p.fill(x+5, y+53, w-10, 1, 'ButtonDkShadow')
    p.fill(x+5, y+53, 1, h-76, 'ButtonDkShadow')
    p.fill(x+PANE_X, y+PANE_Y, w-2*PANE_X, h-PANE_Y-PANE_BOTTOM, 'Window')
    if not getattr(win,'ie4',True):
        p.fill(x+4,y+STRIP_TOP,w-8,30,'ButtonFace')
        left=12
        for label in ('File','Edit','View','Help'):
            width=p.font.width(label)+12
            p.menu_text(label,x+left,y+29,'MenuText',label[0])
            hit(x+left-6,y+MENU_TOP,width,MENU_HEIGHT,('window-menu',win,label,left))
            left+=width
        return
    if (len(artwork) == 3 and w >= 292 and
            uses_standard_colors('ButtonFace','ButtonHilight','ButtonShadow','MenuText')):
        left, middle, right = (artwork[part] for part in ('left', 'middle', 'right'))
        p.image(left, x+4, y+STRIP_TOP)
        p.cr.save()
        p.cr.rectangle(x+246, y+STRIP_TOP, w-292, left.get_height())
        p.cr.clip()
        p.cr.set_source_surface(middle, x+246, y+STRIP_TOP)
        p.cr.get_source().set_extend(cairo.EXTEND_REPEAT)
        p.cr.paint()
        p.cr.restore()
        p.image(right, x+w-46, y+STRIP_TOP)
    else:
        # Keep only the fixed logo from the original strip. The gripper,
        # menu ink, surface and borders follow their own system roles.
        sx,sy=x+4,y+STRIP_TOP
        size=w-8
        p.fill(sx,sy,size,30,'ButtonFace')
        for yy,ink in ((1,'ButtonShadow'),(2,'ButtonHilight'),
                       (25,'ButtonShadow'),(26,'ButtonHilight')):
            p.fill(sx,sy+yy,size,1,ink)
        for dx in (0,size-42):
            p.fill(sx+dx,sy+3,1,22,'ButtonShadow')
            p.fill(sx+dx+1,sy+3,1,22,'ButtonHilight')
        p.fill(sx,sy+2,1,1,'ButtonShadow')
        p.fill(sx+size-2,sy+2,1,23,'ButtonShadow')
        p.fill(sx+size-1,sy+1,1,25,'ButtonHilight')
        p.fill(sx+4,sy+5,2,1,'ButtonHilight')
        p.fill(sx+4,sy+5,1,17,'ButtonHilight')
        p.fill(sx+6,sy+5,1,18,'ButtonShadow')
        p.fill(sx+4,sy+22,3,1,'ButtonShadow')
        p.cr.save()
        p.cr.rectangle(sx+8,sy+3,max(0,size-50),22)
        p.cr.clip()
        for label,offset,_,_ in explorer_menubar(p.font):
            origin=x+offset-int(label=='File')+int(label=='Favorites')
            p.text(label,origin,y+29,'MenuText')
            index=int(label=='Favorites')
            p.fill(origin+p.font.width(label[:index]),y+41,p.font.width(label[index]),1,'MenuText')
        p.cr.restore()
        if 'right' in artwork and size>=52:
            p.cr.save()
            p.cr.rectangle(sx+size-40,sy+3,38,22)
            p.cr.clip()
            p.image(artwork['right'],sx+size-42,sy)
            p.cr.restore()
    for label, offset, left, width in explorer_menubar(p.font):
        hit(x+left, y+MENU_TOP, width, MENU_HEIGHT, ('window-menu',win,label,offset))
