"""Source-bound16px WordPad icon DDB conversion, prepared outside painting.

The measured source is stock VGA plus blue191. Native nearest-palette API and
existing/fresh icon captures qualify its8-bit default20-entry palette path.
Other icon sources, sizes and cross-depth lifetimes require independent gates.
"""
import hashlib
import json
from pathlib import Path
import struct
import cairo
from win95lx.control_panel.property_frames import RenderedSprite
from win95lx.control_panel.display_preferences import VGA
from win95lx.control_panel.theme_preferences import native_256_component


def nearest_index(color,palette):
    """Native API uses the first equally near entry in the measured palettes."""
    return min(range(len(palette)),key=lambda i:sum((a-b)**2 for a,b in zip(color,palette[i])))


class PaletteIcon:
    def __init__(self,source):
        if(source.get_width(),source.get_height())!=(16,16):
            raise ValueError('Unqualified caption icon size.')
        if source.get_format()not in(cairo.FORMAT_ARGB32,cairo.FORMAT_RGB24):
            raise ValueError('Unqualified caption icon format.')
        source.flush();data=source.get_data();colors=[]
        for y in range(16):
            for x in range(16):
                value=struct.unpack_from('=I',data,y*source.get_stride()+x*4)[0]
                alpha=value>>24 if source.get_format()==cairo.FORMAT_ARGB32 else 255
                color=(value>>16&255,value>>8&255,value&255)
                if alpha not in(0,255)or(alpha and color not in(*VGA,(0,0,191))):
                    raise ValueError('Unqualified caption icon source color.')
                colors.append(color if alpha else None)
        self.source=source;self.colors=tuple(colors);self.birth=None
        self._key=object();self.current=None;self.qualified=False

    def prepare(self,state):
        key=tuple(state.palette)if state is not None else None
        if key==self._key:return self.current
        if self.birth is None:
            if state is None:self.birth=False
            else:
                unique={color for color in self.colors if color is not None}
                indices={color:nearest_index(color,state.palette)for color in unique}
                self.birth=tuple(None if color is None else(indices[color]if indices[color]<10 else indices[color]+236)for color in self.colors)
        if state is None or self.birth is False:
            self.qualified=False;self._key=key;self.current=RenderedSprite(self.source,None,0,0)
            return self.current
        data=bytearray(16*16*4);stride=cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8,16)
        mask=bytearray(stride*16)
        for i,index in enumerate(self.birth):
            if index is None:continue
            r,g,b=(native_256_component(v)for v in state.palette[index if index<10 else index-236])
            struct.pack_into('=I',data,i*4,0xff000000|(r<<16)|(g<<8)|b)
            mask[(i//16)*stride+i%16]=255
        surface=cairo.ImageSurface.create_for_data(data,cairo.FORMAT_ARGB32,16,16)
        coverage=cairo.ImageSurface.create_for_data(mask,cairo.FORMAT_A8,16,16,stride)
        self.current=RenderedSprite(surface,coverage,0,0);self._key=key;self.qualified=True
        return self.current


def load_caption_icon(assets):
    if assets is None:return None
    root=Path(assets);path=root/'wordpad-color-roles.json'
    if not path.is_file():return None
    entry=json.loads(path.read_bytes()).get('caption_icon')
    if entry is None:return None
    if entry.get('operation')!='birth-nearest-stock-device-palette':
        raise ValueError('Unknown caption icon palette operation.')
    name=entry['source']
    if not isinstance(name,str)or Path(name).name!=name:
        raise ValueError('Invalid caption icon source path.')
    if hashlib.sha256((root/name).read_bytes()).hexdigest()!=entry['source_sha256']:
        raise ValueError('Caption icon source identity changed.')
    return PaletteIcon(cairo.ImageSurface.create_from_png(str(root/name)))
