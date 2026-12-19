"""Bounded operation-aware palette model for explicitly qualified preview art.

A raster RGB value cannot carry GDI operation provenance. Preserve native
indexed art and solid UI roles on separate tagged layers until final composite.
This is not a replacement for the operating system's global palette converter;
nearest-default and PALETTERGB operations retain their separate probe scopes.
"""
from dataclasses import dataclass
from functools import lru_cache
from win95lx.control_panel.theme_preferences import native_256_component

# Candidate solid-color subset, not the complete20-entry stock palette.
# Original GetNearestColor probes establish
# the sampled mapping; do not substitute the current realized image palette.
DEFAULT_PALETTE=((0,0,0),(128,0,0),(0,128,0),(128,128,0),(0,0,128),(128,0,128),(0,128,128),(192,192,192),(128,128,128),(255,0,0),(0,255,0),(255,255,0),(0,0,255),(255,0,255),(0,255,255),(255,255,255))

def rgb(value):
    if len(value)!=3 or any(type(c)is not int or not 0<=c<=255 for c in value):raise ValueError('Invalid palette RGB.')
    return tuple(value)

@dataclass(frozen=True)
class PaletteRealization:
    """Source-operation-captured logical-index realization, before VGA DAC.

    Evidence is the SHA256 of a validated capture/operation descriptor. This
    typed boundary binds every result to its original logical palette; file and
    recipe validation remain the source catalog loader's responsibility.
    """
    logical:tuple
    realized:tuple
    evidence_sha256:str
    def __post_init__(self):
        logical=tuple(rgb(c)for c in self.logical);realized=tuple(rgb(c)for c in self.realized)
        if not 1<=len(logical)<=65535 or len(realized)!=len(logical):raise ValueError('Invalid palette realization length.')
        if not isinstance(self.evidence_sha256,str)or len(self.evidence_sha256)!=64 or any(c not in '0123456789abcdef'for c in self.evidence_sha256):raise ValueError('Source realization evidence is required.')
        object.__setattr__(self,'logical',logical);object.__setattr__(self,'realized',realized)


@dataclass(frozen=True)
class PaletteContext:
    logical:tuple
    realization:PaletteRealization|None=None
    def __post_init__(self):
        # Win32 logical palettes can exceed the256 realized hardware entries.
        # Original Themes prepends20 theme-system entries to a256-entry bitmap table.
        if not 1<=len(self.logical)<=65535:raise ValueError('Invalid logical palette size.')
        object.__setattr__(self,'logical',tuple(rgb(c)for c in self.logical))
        if self.realization is not None and(type(self.realization)is not PaletteRealization or self.realization.logical!=self.logical):raise ValueError('Realization does not match the logical palette.')
    @lru_cache(maxsize=4096)
    def solid(self,color,operation):
        color=rgb(color)
        if operation=='nearest-default':palette=DEFAULT_PALETTE
        elif operation=='palette-rgb':palette=self.logical
        else:raise ValueError('Unknown solid-color operation; dithered RGB brushes require a separate model.')
        return min(palette,key=lambda c:sum((a-b)**2 for a,b in zip(c,color)))
    def index(self,index):
        if type(index)is not int or not 0<=index<len(self.logical):raise ValueError('Invalid palette index.')
        color=self.realization.realized[index]if self.realization is not None else self.logical[index]
        return tuple(native_256_component(c)for c in color)
    def physical_solid(self,color,operation):
        # Nearest decisions always use logical RGB. Realization can collapse an
        # index to a static/system entry and must happen only AFTER selection.
        logical=self.solid(color,operation)
        if operation=='palette-rgb':return self.index(self.logical.index(logical))
        return tuple(native_256_component(c)for c in logical)

@dataclass(frozen=True)
class IndexedLayer:
    width:int
    height:int
    indices:bytes
    palette:PaletteContext
    def __post_init__(self):
        if self.width<1 or self.height<1 or len(self.indices)!=self.width*self.height:raise ValueError('Invalid indexed layer geometry.')
        if any(i>=len(self.palette.logical)for i in self.indices):raise ValueError('Invalid indexed layer index.')
    def physical_pixels(self):
        # Already-indexed native art is resolved directly, never sent through
        # the RGB solid/default quantizer or a second web216 conversion.
        table=tuple(self.palette.index(i)for i in range(len(self.palette.logical)))
        return tuple(table[i]for i in self.indices)
