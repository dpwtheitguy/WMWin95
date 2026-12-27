"""Icon-cell word wrapping that preserves native glyph sizes."""
# Native 75px desktop cells retain a 4px label margin: 71px text advance.
# This is desktop-only; folder view widths retain their separate measured API.
DESKTOP_LABEL_TEXT_WIDTH = 71

def wrap_label(text,font,width=70,max_lines=2):
    lines=[];remaining=text.strip()
    while remaining and len(lines)<max_lines:
        if font.width(remaining)<=width:lines.append(remaining);break
        end=0
        while end<len(remaining) and font.width(remaining[:end+1])<=width:end+=1
        if len(lines)==max_lines-1:
            while end and font.width(remaining[:end]+'...')>width:end-=1
            lines.append(remaining[:end].rstrip()+'...');break
        space=remaining.rfind(' ',0,end+1)
        if space>0:end=space
        if end<=0:end=1
        lines.append(remaining[:end].rstrip());remaining=remaining[end:].lstrip()
    return tuple(lines or ('',))


def icon_label_metrics(text,font,center_x,top,*,width=70,max_lines=2):
    """Native icon-label geometry: realized font cells and shared multiline highlight.

    `top` is the text-cell origin, not the first ink row (glyph ink is lower).
    Original desktop32px icons use top=icon_y+36 and center=icon_x+16.
    Pass max_lines=None for the measured Classic unlimited desktop profile.
    """
    full=wrap_label(text,font,width,max(1,len(text)))
    longest=max(font.width(line)for line in full)
    lines=full if max_lines is None else full[:max_lines]
    if max_lines is not None and len(full)>max_lines:
        remainder=text.strip()
        for line in full[:max_lines-1]:remainder=remainder[len(line):].lstrip()
        tail=wrap_label(remainder,font,longest,1)[0]
        lines=(*lines[:-1],tail)
    line_height=getattr(font,'height',13)
    rectangle=(center_x-longest//2-2,top,longest+4,line_height*len(lines)+2)
    left,_,extent,_=rectangle
    origins=tuple((left+(extent-font.width(line))//2,top+line_height*i)for i,line in enumerate(lines))
    return {'lines':lines,'origins':origins,'rect':rectangle}


# Measured profiles, not a user-facing preset switch. Classic4.00 shows every
# wrapped line; IE4 truncates unselected labels and expands selected labels.
DESKTOP_LABEL_PROFILES={'classic':{'normal_lines':None,'selected_lines':None},'ie4':{'normal_lines':2,'selected_lines':None}}


def focus_color_for(background):
    """Win95 standard VGA palette-index inversion, proven on five colors.

    This is not RGB inversion. Unknown/non-VGA palette entries require a
    separately measured override; never pretend this models True Color.
    """
    from win95lx.control_panel.display_preferences import VGA
    try:return VGA[VGA.index(tuple(background))^15]
    except (ValueError,TypeError)as error:raise ValueError('Focus inversion requires a standard VGA color or an explicit override.')from error


def draw_icon_label(p,text,center_x,top,*,width=70,max_lines='profile',selected=False,focused=False,active=True,desktop=False,focus_color=None,desktop_color=None,text_color=None,profile='ie4',show_selection_when_inactive=False):
    """Paint measured classic icon text without altering icon compositing.

    Desktop profile: system-color opaque label union; inactive
    desktop selection is hidden. Standard256-color VGA focus uses palette-index XOR15 (not RGB XOR).
    desktop_color describes the system desktop color, not a sampled wallpaper
    pixel. Silver desktop text is black; teal/red/black text is white, as
    independently measured. Other text/palette profiles need explicit overrides.
    An owner with LVS_SHOWSELALWAYS must explicitly request inactive selection.
    Default hiding matches the measured IE4 folder and desktop controls.
    """
    from win95lx.control_panel.theme_appearance import appearance
    selected=bool(selected and (active or show_selection_when_inactive))
    if max_lines=='profile':
        settings=DESKTOP_LABEL_PROFILES[profile];max_lines=settings['selected_lines'if selected else'normal_lines']if desktop else 2
    font=appearance.font('icon',p.font)
    result=icon_label_metrics(text,font,center_x,top,width=width,max_lines=max_lines)

    if not desktop and text.startswith(' ') and font.width(text)<=width:
        # LVITEM includes a blank volume-name prefix on unlabelled drives.
        advance=font.width(text)
        result={'lines':(text,),'origins':((center_x-advance//2,top),),
                'rect':(center_x-advance//2-2,top,advance+4,font.height+2)}
    return _paint_label(p,result,selected,focused,active,desktop,focus_color,desktop_color,text_color,show_selection_when_inactive)


def draw_list_label(p,text,x,y,mode,maximum,row_height,*,selected=False,focused=False,active=True):
    "Single-line LVIR_LABEL ink, focus and name target for folder rows."
    from win95lx.control_panel.theme_appearance import appearance
    font=appearance.font('icon',p.font)
    maximum=max(0,maximum)
    if font.width(text)>max(0,maximum-4):
        while text and font.width(text+'...')>max(0,maximum-4):text=text[:-1]
        text=text+'...' if font.width('...')<=maximum else ''
    width=min(maximum,font.width(text)+(8 if mode=='details' else 4))
    dy=0 if mode=='small' else (row_height-font.height)//2
    result={'lines':(text,),'origins':((x+2,y+dy),),'rect':(x,y,width,row_height)}
    p.cr.save()
    try:
        p.cr.rectangle(x,y,width,row_height);p.cr.clip()
        return _paint_label(p,result,selected,focused,active,False,None,None,None,False)
    finally:
        p.cr.restore()


def _paint_label(p,result,selected,focused,active,desktop,focus_color,desktop_color,text_color,show_selection_when_inactive):
    from win95lx.shell.widgets import LIGHT,BLACK
    from win95lx.control_panel.theme_appearance import appearance
    if desktop_color is None:desktop_color=appearance.color('Background')
    selection=appearance.color('Hilight')
    selected=bool(selected and(active or show_selection_when_inactive));focused=bool(focused and active)
    x,y,w,h=result['rect']
    if selected:p.fill(x,y,w,h,selection)
    elif desktop:p.fill(x,y,w,h,desktop_color)
    if focused:
        background=selection if selected else desktop_color if desktop else appearance.color('Window')
        if focus_color is not None:color=focus_color
        else:
            try:color=focus_color_for(background)
            except ValueError:color=tuple(255-c for c in background)
        p.fill(x,y,w,1,color);p.fill(x,y+h-1,w,1,color);p.fill(x,y,1,h,color);p.fill(x+w-1,y,1,h,color)
    if selected:color=appearance.color('HilightText')
    elif text_color is not None:color=text_color
    elif not desktop:color=appearance.color('WindowText')
    else:
        red,green,blue=desktop_color
        color=BLACK if 299*red+587*green+114*blue>=128000 else LIGHT
    for line,(left,top)in zip(result['lines'],result['origins']):p.text(line,left,top,color,role='icon')
    return result
