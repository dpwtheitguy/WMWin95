"""Measured caption geometry shared by painting and input.

Metrics here are realized native sizes, including the small-icon size. They are
not inferred from a theme name or an unqualified font-size scaling rule. Client
layout remains a separate consumer; do not replace a whole window with this band.
"""
from dataclasses import dataclass
from win95lx.control_panel.theme_appearance import appearance
from win95lx.assets.icon_stretch import ResolvedIcon


@dataclass(frozen=True)
class CaptionMetrics:
    frame_x:int=4
    frame_y:int=4
    width:int=18
    height:int=18
    icon_width:int=16
    icon_height:int=16

    def __post_init__(self):
        for name in self.__dataclass_fields__:
            value=getattr(self,name)
            if type(value)is not int or not 1<=value<=128:
                raise ValueError('Invalid realized caption metric.')
        if self.width<8 or self.height<10:
            raise ValueError('Caption command size is too small.')

    def layout(self,x,y,width,*,restored=False):
        if any(type(n)is not int for n in(x,y,width))or width<2*self.frame_x+1:
            raise ValueError('Invalid caption bounds.')
        fx,fy=self.frame_x,self.frame_y
        bw,bh=self.width-2,self.height-4
        close=x+width-fx-2-bw
        maximize=close-bw-2
        minimize=maximize-bw
        buttons=tuple((symbol,(left,y+fy+2,bw,bh),action)for left,symbol,action in(
            (close,'close','close'),
            (minimize,'minimize','minimize'),
            (maximize,'restore'if restored else'maximize','maximize')))
        label=x+fx+self.width+2
        return CaptionLayout(
            (x+fx,y+fy,width-2*fx,self.height),
            (x+fx+1+(self.width-self.icon_width)//2,y+fy+(self.height-self.icon_height)//2,self.icon_width,self.icon_height),
            (label,y+fy,max(0,minimize-6-label),self.height),buttons,
            (x,y,width,fy+self.height),
            (x+fx+1,y+fy,self.width,self.height))


@dataclass(frozen=True)
class CaptionLayout:
    band:tuple
    icon:tuple
    text:tuple
    buttons:tuple
    drag:tuple
    system_menu:tuple


def draw(p,title,layout,*,active=True,icon=None,glyphs=None,hit=None,owner=None):
    """Paint a normal-state caption and publish exactly its command rectangles.

    The caller prepares icon/glyph assets outside painting. A supplied icon must
    already have the realized size: no unmeasured resampling is hidden here.
    Returns False if any variable-size command needed the legacy glyph fallback.
    Pressed commands and full nonclient/client integration need separate gates.
    """
    if type(layout)is not CaptionLayout:raise TypeError('A realized caption layout is required.')
    if icon is not None and(icon.get_width(),icon.get_height())!=layout.icon[2:]:
        raise ValueError('The caption icon has not been prepared at its realized size.')
    x,y,w,h=layout.band
    p.cr.save();p.cr.rectangle(x,y,w,h);p.cr.clip()
    try:
        p.fill(x,y,w,h,'ActiveTitle'if active else'InactiveTitle')
        font=appearance.font('caption',p.font)
        tx,ty,tw,th=layout.text
        p.cr.save();p.cr.rectangle(tx,ty,tw,th);p.cr.clip()
        p.text(title,tx,ty+max(0,(th-font.height)//2),
               'TitleText'if active else'InactiveTitleText',bold=font is p.font,role='caption')
        p.cr.restore()
        if type(icon)is ResolvedIcon:icon.paint(p,*layout.icon[:2])
        elif icon is not None:p.image(icon,*layout.icon[:2])
        qualified=True
        for symbol,(bx,by,bw,bh),action in layout.buttons:
            glyph=(glyphs or {}).get((symbol,bw,bh))
            qualified=p.caption_button(symbol,bx,by,width=bw,height=bh,glyph=glyph)and qualified
    finally:p.cr.restore()
    if hit is not None:
        hit(*layout.drag,('drag',owner))
        hit(*layout.system_menu,('system-menu',owner))
        for _,rect,action in layout.buttons:hit(*rect,(action,owner))
    return qualified
