"""Preparation-only operation producer; never infer operation identity from RGB.

This canvas has no GTK dependency. Callers retain normal painter ordering: an
unknown/antialiased overlay must occlude earlier qualification, even when its
RGB happens to equal a qualified brush. Freeze before publishing to draw paths.
"""
from dataclasses import dataclass
from types import MappingProxyType
from win95lx.assets.experimental_palette_model import PaletteContext,rgb
from win95lx.assets.qualified_surface import (PreparedQualifiedSurface,INDEXED_ART,NEAREST_DEFAULT,PALETTE_RGB,MEASURED_RGB_BRUSH)

# Native Plus preview uses this order, then its three pending button colors
# and the remaining fixed system gray. This is a THEME system-color prefix,
# deliberately separate from default-DC GetNearestColor's measured16 colors.
THEME_SYSTEM_BASE=((255,255,255),(0,0,0),(192,192,192),(128,128,128),
    (255,0,0),(128,0,0),(255,255,0),(128,128,0),(0,255,0),(0,128,0),
    (0,255,255),(0,128,128),(0,0,255),(0,0,128),(255,0,255),(128,0,128))


# COLOR_* order and the original Plus role-normalization flags at410200.
# A flagged role is nearest-mapped to the twenty-entry preview system palette
# before SetSysColorsTemp; unflagged roles can remain ordinary dithered brushes.
SYSTEM_ROLE_FLAGS=MappingProxyType(dict(zip((
    'Scrollbar','Background','ActiveTitle','InactiveTitle','Menu','Window',
    'WindowFrame','MenuText','WindowText','TitleText','ActiveBorder',
    'InactiveBorder','AppWorkspace','Hilight','HilightText','ButtonFace',
    'ButtonShadow','GrayText','ButtonText','InactiveTitleText','ButtonHilight',
    'ButtonDkShadow','ButtonLight','InfoText','InfoWindow'),
    (0,0,1,1,1,1,1,1,1,1,0,0,0,1,1,1,1,1,1,1,1,1,1,1,0))))


def role_operation(role,color,context):
    """Return the proved solid operation, or None for unresolved RGB dithering.

    This models the original4074f0 normalization gate, not a color-role guess.
    Its DC context is the twenty-entry system palette, never combined picture
    palette entries. Unknown/dithered roles must clear prior qualification.
    """
    if type(context)is not PaletteContext or len(context.logical)!=20:raise ValueError('A twenty-entry preview system palette is required.')
    if role not in SYSTEM_ROLE_FLAGS:raise ValueError('Unknown system color role.')
    color=rgb(color)
    return 'palette-rgb'if SYSTEM_ROLE_FLAGS[role]or color in context.logical else None


def normalize_role(palette20,role,color):
    """Return (physical RGB, operation), or (None,None) for unproved brushes.

    RGB is DAC-resolved exactly once. Pass the ORIGINAL logical input color to
    QualifiedCanvas.solid together with the returned operation/palette; do not
    treat the returned physical result as a new logical brush request.
    """
    operation=role_operation(role,color,palette20)
    return (palette20.physical_solid(tuple(color),operation),operation)if operation else(None,None)


def icon_label_contrast(nearest_background):
    """Original40a6a1..40a6b9 threshold, AFTER icon-DC GetNearestColor.

    The source explicitly selects DEFAULT_PALETTE before this operation; do not
    feed it a picture-palette nearest or an unqualified raw custom color.
    """
    return (255,255,255)if all(channel<=128 for channel in rgb(nearest_background))else(0,0,0)


def stock_system_palette():
    """The independently exported factory Windows Default20-entry palette.

    Stock20 nearest is NOT default-DC GetNearestColor's measured16-color path.
    Select this explicit configuration only where its native gate is recorded.
    """
    return PaletteContext(THEME_SYSTEM_BASE+((192,220,192),(166,202,240),(255,251,240),(160,160,164)))


def theme_system_palette(colors):
    """Construct the native20-entry pending system-color prefix from roles."""
    try:button_colors=tuple(rgb(colors[role])for role in('ButtonFace','ButtonShadow','ButtonHilight'))
    except (KeyError,TypeError):raise ValueError('The theme button colors are required.')from None
    return PaletteContext(THEME_SYSTEM_BASE+button_colors+((160,160,164),))


def theme_preview_palette(colors,source_palette):
    """Reconstruct the measured preview LOGPALETTE from typed source inputs.

    Original Nature proves this exact20+256 composition. Other configurations
    require their own export gate before callers mark their output qualified.
    This does not sample a screenshot or consult a realized system palette.
    """
    if type(source_palette)is not PaletteContext or len(source_palette.logical)>256:raise ValueError('An original indexed bitmap palette is required.')
    return PaletteContext(theme_system_palette(colors).logical+source_palette.logical)


def selected_palette(raw):
    """Read source-exported RGB PALETTEENTRYs, distinct from bitmap RGBQUADs.

    Explicit-index/reserved palette modes are not part of the measured profile;
    reject rather than treating flag-bearing entries as ordinary RGB colors.
    """
    if type(raw)is not bytes or not raw or len(raw)%4 or len(raw)>65535*4:raise ValueError('Invalid selected logical palette.')
    if any(raw[index]for index in range(3,len(raw),4)):raise ValueError('Unqualified logical palette entry flags.')
    return PaletteContext(tuple(tuple(raw[index:index+3])for index in range(0,len(raw),4)))


@dataclass(frozen=True)
class MeasuredBrushTile:
    source:tuple
    logical_palette:tuple
    physical_rgb:bytes
    evidence:str
    def __post_init__(self):
        object.__setattr__(self,'source',rgb(self.source))
        object.__setattr__(self,'logical_palette',PaletteContext(self.logical_palette).logical)
        if type(self.physical_rgb)is not bytes or len(self.physical_rgb)!=8*8*3:raise ValueError('A complete measured8x8 brush tile is required.')
        if not isinstance(self.evidence,str)or not self.evidence.strip():raise ValueError('Brush operation evidence is required.')

class QualifiedCanvas:
    def __init__(self,width,height,base_rgb):
        # Validation shares the final immutable boundary's geometry contract.
        PreparedQualifiedSurface(width,height,base_rgb,bytes(width*height))
        self.width,self.height=width,height;self.rgb=bytearray(base_rgb);self.operations=bytearray(width*height)
    def _pixels(self,rect):
        if len(rect)!=4 or any(type(v)is not int for v in rect):raise ValueError('Integer operation bounds are required.')
        x,y,w,h=rect
        if w<0 or h<0:raise ValueError('Negative operation bounds are not supported.')
        for py in range(max(0,y),min(self.height,y+h)):
            for px in range(max(0,x),min(self.width,x+w)):yield px,py,py*self.width+px
    def solid(self,rect,color,operation,palette):
        if type(palette)is not PaletteContext:raise TypeError('An immutable palette context is required.')
        tag={'nearest-default':NEAREST_DEFAULT,'palette-rgb':PALETTE_RGB}.get(operation)
        if tag is None:raise ValueError('Unknown/unqualified solid operation.')
        resolved=bytes(palette.physical_solid(tuple(color),operation))
        for x,y,index in self._pixels(rect):self.rgb[index*3:index*3+3]=resolved;self.operations[index]=tag
    def indexed(self,layer,x,y):
        from win95lx.assets.experimental_palette_model import IndexedLayer
        if type(layer)is not IndexedLayer or type(x)is not int or type(y)is not int:raise TypeError('An original indexed layer and integer origin are required.')
        table=tuple(bytes(layer.palette.index(i))for i in range(len(layer.palette.logical)))
        for px,py,index in self._pixels((x,y,layer.width,layer.height)):
            source=(py-y)*layer.width+px-x;self.rgb[index*3:index*3+3]=table[layer.indices[source]];self.operations[index]=INDEXED_ART
    def brush(self,rect,color,palette,tile,origin=(0,0)):
        if type(tile)is not MeasuredBrushTile or type(palette)is not PaletteContext:raise TypeError('A qualified brush tile and palette are required.')
        if tuple(color)!=tile.source or palette.logical!=tile.logical_palette:raise ValueError('Brush evidence does not match source color and logical palette.')
        if len(origin)!=2 or any(type(v)is not int for v in origin):raise ValueError('Invalid brush origin.')
        ox,oy=origin
        for x,y,index in self._pixels(rect):
            source=(((y-oy)%8)*8+(x-ox)%8)*3;self.rgb[index*3:index*3+3]=tile.physical_rgb[source:source+3];self.operations[index]=MEASURED_RGB_BRUSH
    def occlude(self,width,height,alpha,x=0,y=0,rendered_rgb=None):
        """Unknown paint clears prior tags wherever ANY coverage exists.

        rendered_rgb, when supplied, is the already-composited result for this
        rectangle (not an unpremultiplied foreground or a second blend).
        """
        if type(alpha)is not bytes or len(alpha)!=width*height:raise ValueError('Invalid occlusion coverage.')
        if rendered_rgb is not None and(type(rendered_rgb)is not bytes or len(rendered_rgb)!=width*height*3):raise ValueError('Invalid rendered overlay result.')
        for px,py,index in self._pixels((x,y,width,height)):
            source=(py-y)*width+px-x
            if alpha[source]:
                self.operations[index]=0
                if rendered_rgb is not None:self.rgb[index*3:index*3+3]=rendered_rgb[source*3:source*3+3]
    def freeze(self):return PreparedQualifiedSurface(self.width,self.height,bytes(self.rgb),bytes(self.operations))
