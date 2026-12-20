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

    def action_at(self,x,y):
        """Resolve a point against the same rectangles supplied to painting."""
        def inside(rect):
            rx,ry,rw,rh=rect
            return rx<=x<rx+rw and ry<=y<ry+rh
        for _,rect,action in self.buttons:
            if inside(rect):return action
        if inside(self.system_menu):return 'system-menu'
        if inside(self.drag):return 'drag'
        return None


def frame_damage_visible(cr,width,height):
    """Whether GTK's damage clip can touch the measured four-pixel frame.

    A device-pixel guard keeps fractional/antialiased boundary samples on the
    ordinary drawing path. Interior child redraws need no frame coverage plane.
    """
    if any(type(v)is not int or v<9 for v in(width,height)):
        raise ValueError('Invalid restored frame bounds.')
    x1,y1,x2,y2=cr.clip_extents()
    if x1>=x2 or y1>=y2:return False
    ax,ay=cr.device_to_user_distance(1,0);bx,by=cr.device_to_user_distance(0,1)
    gx=abs(ax)+abs(bx);gy=abs(ay)+abs(by)
    return not(x1>=4+gx and y1>=4+gy and x2<=width-4-gx and y2<=height-4-gy)


def draw_frame_edges(p,width,height,*,active=True):
    """Measured four-pixel restored resizable frame, without covering children.

    The third ring is ActiveBorder/InactiveBorder, not ButtonFace. Native
    stock colors hide that distinction; independent vectors establish it.
    """
    if any(type(v)is not int or v<9 for v in(width,height)):
        raise ValueError('Invalid restored frame bounds.')
    p.cr.save()
    try:
        import cairo
        p.cr.rectangle(0,0,width,height)
        p.cr.rectangle(4,4,width-8,height-8)
        p.cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);p.cr.clip()
        p.window_frame(0,0,width,height)
        p.fill(2,2,width-4,height-4,'ActiveBorder'if active else'InactiveBorder')
        p.fill(3,3,width-6,height-6,'ButtonFace')
        p.fill(width-1,0,1,1,'ButtonDkShadow')
        p.fill(0,height-1,1,1,'ButtonDkShadow')
    finally:p.cr.restore()


def draw_text(p,title,rect,*,active=True):
    """Use the system caption face once; never synthesize bold over bold GDI.

    Geometry remains supplied by the caller's separately qualified layout.
    """
    font=appearance.font('caption',p.font)
    tx,ty,tw,th=rect
    p.cr.save();p.cr.rectangle(tx,ty,tw,th);p.cr.clip()
    try:
        p.text(title,tx,ty+max(0,(th-font.height)//2),
               'TitleText'if active else'InactiveTitleText',bold=font is p.font,role='caption')
    finally:p.cr.restore()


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
        draw_text(p,title,layout.text,active=active)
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
