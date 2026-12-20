"""Candidate native13px checkbox measured in Date/Time,96dpi.

The unfocused states are independently measured;focused PATINVERT is separate
and must not be inferred from a profile name. This helper does
not inherit CommandButton text roles: native enabled checkbox ink is WindowText.
"""
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.command_button import parse_label

CHECK_POINTS=tuple((x+3,y+3)for y,row in enumerate(((6,),(5,6),(0,4,5,6),(0,1,3,4,5),(0,1,2,3,4),(1,2,3),(2,)))for x in row)


def draw_unfocused_check_box(p,label,rect,*,checked=False,enabled=True):
    x,y,w,h=rect
    if (len(rect)!=4 or any(type(v)is not int for v in rect)or h!=16 or w<17
            or any(type(v)is not bool for v in (checked,enabled))):
        raise ValueError('Invalid native checkbox geometry or state.')
    text,mnemonic=parse_label(label);font=appearance.font('message',p.font)
    cr=p.cr;cr.save()
    try:
        cr.rectangle(x,y,w,h);cr.clip();p.fill(x,y,w,h,'ButtonFace')
        by=y+1
        p.fill(x,by,12,1,'ButtonShadow');p.fill(x,by,1,12,'ButtonShadow')
        p.fill(x+12,by,1,13,'ButtonHilight');p.fill(x,by+12,13,1,'ButtonHilight')
        p.fill(x+1,by+1,10,1,'ButtonDkShadow');p.fill(x+1,by+1,1,10,'ButtonDkShadow')
        p.fill(x+11,by+1,1,11,'ButtonLight');p.fill(x+1,by+11,11,1,'ButtonLight')
        p.fill(x+2,by+2,9,9,'Window'if enabled else'ButtonFace')
        if checked:
            p.source('WindowText'if enabled else'ButtonShadow')
            for xx,yy in CHECK_POINTS:cr.rectangle(x+xx,by+yy,1,1)
            cr.fill()
        if not enabled:p.text(text,x+19,y+2,'ButtonHilight',role='message')
        p.text(text,x+18,y+1,'WindowText'if enabled else'ButtonShadow',role='message')
        if mnemonic is not None:
            mx=x+18+font.width(text[:mnemonic]);mw=font.width(text[mnemonic]);my=y+1+font.height-1
            if not enabled:p.fill(mx+1,my+1,mw,1,'ButtonHilight')
            p.fill(mx,my,mw,1,'WindowText'if enabled else'ButtonShadow')
    finally:cr.restore()
