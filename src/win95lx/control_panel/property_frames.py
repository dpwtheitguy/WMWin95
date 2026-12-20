"""Prepared, source-bound color-role frames for classic property sheets.

Loading and palette preparation happen outside paint callbacks. Unregistered
consumers retain their original frame and remain unqualified for theme support.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import zlib
from win95lx.apps.theme_frame import RoleFrame
from win95lx.assets.live_regions import LiveContext

@dataclass(frozen=True)
class RenderedSprite:
    surface: object
    coverage: object
    x: int
    y: int

@dataclass(frozen=True)
class RenderedFrame:
    surface: object
    coverage: object
    extras: tuple=()

class PreparedFrames:
    def __init__(self, renderers):
        self.renderers=tuple(renderers)
        self.current=()
        self.closed=False

    def build(self, palette, state=None):
        if self.closed:raise RuntimeError('Property-sheet frames are closed.')
        # Publish a complete set only after all members prepare successfully.
        prepared=[]
        for renderer in self.renderers:
            surface=renderer.surface(palette,True,state=state)
            prepared.append(RenderedFrame(surface,renderer.coverage,tuple(getattr(renderer,'extras',()))))
        return tuple(prepared)

    def prepare(self, palette, state=None):
        prepare_all((self,),palette,state)

    def close(self):
        self.closed=True;self.current=();self.renderers=()

    def draw(self, painter, index, x=0, y=0):
        if self.closed:return
        frame=self.current[index]
        for sprite in (RenderedSprite(frame.surface,frame.coverage,0,0),*frame.extras):
            if sprite.coverage is not None and isinstance(painter.cr,LiveContext):
                painter.cr.register(sprite.surface,sprite.coverage)
            painter.cr.save()
            try:
                painter.cr.rectangle(x+sprite.x,y+sprite.y,sprite.surface.get_width(),sprite.surface.get_height())
                painter.cr.clip()
                painter.image(sprite.surface,x+sprite.x,y+sprite.y)
            finally:painter.cr.restore()


def load(assets, names, originals, *, catalogue='property-sheet-roles.json'):
    """Load only explicitly registered, exact-source frames; never infer roles."""
    assets=Path(assets)
    if not isinstance(catalogue,str)or Path(catalogue).name!=catalogue or catalogue in ('','.','..'):
        raise ValueError('Invalid control role catalogue name.')
    catalogue=assets/catalogue
    if not catalogue.is_file():return None
    document=json.loads(catalogue.read_bytes())
    if document.get('schema')!=1 or not isinstance(document.get('frames'),dict):
        raise ValueError('Invalid property-sheet role catalogue.')
    records=document['frames']
    names=tuple(names);originals=tuple(originals)
    if len(names)!=len(originals):raise ValueError('Property-sheet frame count differs.')
    if not any(name in records for name in names):return None
    if not all(name in records for name in names):
        raise ValueError('Incomplete property-sheet role set.')
    renderers=[]
    for name,original in zip(names,originals):
        entry=records[name]
        source=entry.get('source',name)
        for path in (source,entry['roles']):
            if Path(path).is_absolute()or '..'in Path(path).parts or not (assets/path).resolve().is_relative_to(assets.resolve()):
                raise ValueError('Property-sheet resource escaped its asset bundle.')
        if hashlib.sha256((assets/source).read_bytes()).hexdigest()!=entry['source_sha256']:
            raise ValueError('Property-sheet source identity changed.')
        packed=(assets/entry['roles']).read_bytes()
        if hashlib.sha256(packed).hexdigest()!=entry['roles_sha256']:
            raise ValueError('Property-sheet role identity changed.')
        width,height=entry['size']
        if type(width)is not int or type(height)is not int or not 1<=width<=4096 or not 1<=height<=4096:
            raise ValueError('Invalid property-sheet frame size.')
        if (original.get_width(),original.get_height())!=(width,height):
            raise ValueError('Property-sheet source dimensions changed.')
        decoder=zlib.decompressobj();cells=decoder.decompress(packed,width*height+1)
        if len(cells)!=width*height or not decoder.eof or decoder.unused_data:
            raise ValueError('Invalid property-sheet role data.')
        renderers.append(RoleFrame(original,(width,height),cells,required_roles=entry.get('required_roles',(2,9))))
    return PreparedFrames(renderers)


def prepare_all(models,palette,state=None):
    """Publish body and control images together after every group succeeds."""
    prepared=[(model,model.build(palette,state))for model in models]
    for model,frames in prepared:model.current=frames
