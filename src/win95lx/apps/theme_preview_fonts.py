"""Original GDI glyph atlas reader for the bounded English Themes sample.

Atlas production runs only in the checkpointed original reference. Loading and
validation happen once at applet construction; drawing performs no file I/O.
"""
import json,struct
from pathlib import Path

from win95lx.assets.gdi_font import GDIAtlasFont
from win95lx.assets.qualified_fonts import (MAX_ATLAS_BYTES,MAX_CATALOG_BYTES,MAX_LABEL_BYTES,
                                           read_bounded,read_catalog,read_font_asset,read_glyphs)


class WholeLabelFont:
    """Exact recorded sample labels; generic glyph spacing remains separate."""
    def __init__(self,base,metadata,masks,offset,origin):
        self.base=base;self.height=metadata['height'];self.ascent=metadata['ascent'];self.descent=metadata['descent'];self.face=metadata['face'];self.points=base.points
        if self.height!=base.height or self.face!=base.face:raise ValueError('Original label and glyph font metrics differ.')
        self.labels={row['label']:(index,tuple(row['extent']))for index,row in enumerate(metadata['strings'])}
        if len(self.labels)!=len(metadata['strings'])or any(len(extent)!=2 or not 0<=extent[0]<=400 or extent[1]!=self.height for _,extent in self.labels.values()):raise ValueError('Invalid original whole-label extents.')
        self._masks=masks;self.offset=offset;self.origin=origin;self.cache={};self.generic_positioning_qualified=not base.extent_mismatches
    def text_points(self,label):
        if label not in self.labels:raise ValueError('This text is outside the captured original sample label set.')
        if label not in self.cache:
            index,_=self.labels[label];mask=self._masks[self.offset+index*2400:self.offset+(index+1)*2400];ox,oy=self.origin
            self.cache[label]=tuple((x-ox,y-oy)for y in range(48)for x in range(400)if mask[y*50+x//8]&(128>>(x%8)))
        return self.cache[label]
    def glyph(self,char):return self.base.glyph(char)
    def width(self,text,bold=False):
        if not bold and text in self.labels:return self.labels[text][1][0]
        return self.base.width(text,bold)

class PreviewFonts:
    def __init__(self,assets):
        self.fonts={};self.system=None;self.issues=[]
        if assets is None:return
        try:
            assets=Path(assets)
            system_path=assets/'network-ip-system.fnt'
            if system_path.is_file():
                from win95lx.assets.bitmap import BitmapFont
                self.system=BitmapFont(read_bounded(system_path,MAX_ATLAS_BYTES,'system font'))
            base=assets/'theme-font-atlas'
            if not (base/'catalog.json').is_file():return
            value=read_catalog(base)
            labels=None;masks=None
            if 'labels'in value:
                source=value['labels']
                raw=read_font_asset(base,source['metadata'],MAX_CATALOG_BYTES,
                                    'original label metadata',source['metadata_sha256'])
                labels=json.loads(raw)
                masks=read_font_asset(base,source['masks'],MAX_LABEL_BYTES,
                                      'original label masks',source['masks_sha256'])
                if (not isinstance(labels,dict) or labels.get('dpi')!=96
                        or labels.get('width')!=400 or labels.get('height')!=48
                        or len(labels['fonts'])!=len(value['fonts'])
                        or len(masks)!=len(labels['fonts'])*12*2400):
                    raise ValueError('Unqualified original label atlas geometry.')
            for index,row in enumerate(value['fonts']):
                font=read_glyphs(base,row,check_extents=labels is None or 'advances' in row)
                if labels is not None:
                    meta=labels['fonts'][index]
                    if str(font.identity)!=meta['tag']or len(meta['strings'])!=12:raise ValueError('Original label font identity differs.')
                    font=WholeLabelFont(font,meta,memoryview(masks),index*12*2400,tuple(labels['origin']))
                if 'stock'in row:
                    if row['stock']==13:self.system=font
                else:self.fonts[json.dumps(row['font'],sort_keys=True)]=font
        except (OSError,ValueError,KeyError,IndexError,TypeError,RecursionError,struct.error) as error:
            self.fonts={};self.system=None;self.issues=[str(error)]
    def get(self,record):return self.fonts.get(json.dumps(record,sort_keys=True))
