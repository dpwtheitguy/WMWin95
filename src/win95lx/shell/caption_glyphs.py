"""Preload source-derived normal caption glyphs; painting never opens files."""
import json
from pathlib import Path
from types import MappingProxyType
from win95lx.shell.widgets import CaptionGlyph


def load_caption_glyphs(assets):
    if assets is None:return MappingProxyType({})
    path=Path(assets)/'caption-glyphs.json'
    try:
        with path.open('rb')as stream:
            raw=stream.read(512*1024+1)
    except FileNotFoundError:return MappingProxyType({})
    if len(raw)>512*1024:raise ValueError('Caption glyph catalog exceeds its preparation limit.')
    value=json.loads(raw)
    if (not isinstance(value,dict)or value.get('schema')!=1 or value.get('state')!='normal'
            or not isinstance(value.get('glyphs'),list)or len(value['glyphs'])>256):
        raise ValueError('Invalid normal caption glyph catalog.')
    glyphs={}
    for row in value['glyphs']:
        if not isinstance(row,dict)or not isinstance(row.get('points'),list):
            raise ValueError('Invalid caption glyph record.')
        try:
            if len(row['points'])>row['width']*row['height']:raise ValueError('Oversized caption glyph.')
            glyph=CaptionGlyph(row['symbol'],row['width'],row['height'],
                tuple(tuple(point)for point in row['points']))
        except(KeyError,TypeError):raise ValueError('Invalid caption glyph record.')from None
        key=(glyph.symbol,glyph.width,glyph.height)
        if key in glyphs:raise ValueError('Duplicate caption glyph identity.')
        glyphs[key]=glyph
    return MappingProxyType(glyphs)
