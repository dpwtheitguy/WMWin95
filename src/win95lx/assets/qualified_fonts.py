"""Measured ASCII font records with the existing live-font fallback.

Whole-label preview masks are deliberately not used. Catalog identities require
independent qualification before they can supply native glyphs.
"""
import hashlib,json
from collections import OrderedDict
from pathlib import Path
from win95lx.assets.gdi_font import GDIAtlasFont


# Exact measured catalogs: legacy46/49/53 and Explorer65 records.
# Explorer66 adds the separately measured italic header request.
# Explorer65 retains four stock entries and61 identified font requests.
# New identities require a regenerated, independently qualified catalog pin.
ADVANCE_CATALOG='50944f12a060d9cc52e736632228020c69589b6caf7b20d8e97ccecb9eee836b'
QUALIFIED_CATALOGS=frozenset((
    'e8c02d47f16d8d3cdab0bfa5bf375f5e16f0128586382309682926a35b5a888b',
    ADVANCE_CATALOG,
    'a183b36b6cb3c92b34178ff172471c4e43c55e948f2866318c6b0144def224ad',
    '92f486d0f8998da20c6670daa3a9aeeaa5e74649dfbd487677be1b79d5fc3d87',
    'bab1c1537f5ec02c03169401081af0f1b8579aecf9a7c6bf8fc04bc75c657b88',
    '241856df0845ab95374b0e08f9c9c155c9b44deae49f41e62cd93fb5db597f1f',
))
CACHE_LIMIT=128
MAX_CATALOG_BYTES=262144
MAX_ATLAS_BYTES=65536

MAX_LABEL_BYTES=2*1024*1024


def read_bounded(path,limit,label):
    with path.open('rb') as stream:
        data=stream.read(limit+1)
    if len(data)>limit:
        raise ValueError('Oversized '+label+'.')
    return data


def read_font_asset(root,name,limit,label,expected):
    """Read a single bounded local asset. Never parse or hash oversized data."""
    if not isinstance(name,str) or not name or Path(name).name!=name:
        raise ValueError('Invalid '+label+' filename.')
    root=Path(root).resolve()
    path=(root/name).resolve()
    if path.parent!=root:
        raise ValueError('Invalid '+label+' path.')
    data=read_bounded(path,limit,label)
    if hashlib.sha256(data).hexdigest()!=expected:
        raise ValueError('Native font hash mismatch for '+name+'.')
    return data


def read_catalog(root):
    """Both live and preview readers accept only qualified byte streams."""
    raw=read_bounded(Path(root)/'catalog.json',MAX_CATALOG_BYTES,'native font catalog')
    if hashlib.sha256(raw).hexdigest() not in QUALIFIED_CATALOGS:
        raise ValueError('Unqualified native font catalog.')
    try:
        value=json.loads(raw)
    except (ValueError,RecursionError) as error:
        raise ValueError('Invalid font catalog.') from error
    if (not isinstance(value,dict) or type(value.get('schema')) is not int or value['schema']!=1
            or not isinstance(value.get('fonts'),list) or not 1<=len(value['fonts'])<=128
            or not all(isinstance(row,dict) for row in value['fonts'])):
        raise ValueError('Invalid font catalog.')
    return value


def read_glyphs(root,row,*,check_extents=True):
    name=row['file']
    if not isinstance(name,str) or not name.endswith('.BIN'):
        raise ValueError('Invalid native font path.')
    raw=read_font_asset(root,name,MAX_ATLAS_BYTES,'native glyph atlas',row['sha256'])
    return GDIAtlasFont(raw,advances=row.get('advances'),check_extents=check_extents)


class NativeASCII:
    def __init__(self,native,fallback):
        self.native=native;self.fallback=fallback
        for key in ('height','ascent','descent','points','face'):setattr(self,key,getattr(native,key))
    def glyph(self,char):
        if len(char)==1 and 32<=ord(char)<=126:return self.native.glyph(char)
        if self.fallback is None:raise ValueError('This glyph requires a live fallback font.')
        return self.fallback.glyph(char)
    def width(self,text,bold=False):
        if all(32<=ord(char)<=126 for char in text):return self.native.width(text,bold)
        return sum(self.glyph(char)[0]+int(bold)for char in text)

class QualifiedFonts:
    def __init__(self,root,fallback):
        from win95lx.control_panel.theme_appearance import validate_fonts,FONT_ROLES
        root=Path(root).resolve()
        value=read_catalog(root)
        self.fallback=fallback;self.fonts={};self.cache=OrderedDict();self.excluded=[]
        for row in value['fonts']:
            if 'font'not in row:continue
            record=validate_fonts({role:row['font']for role in FONT_ROLES})['caption']
            if row.get('generic_positioning_qualified')is not True:self.excluded.append(record);continue
            font=read_glyphs(root,row)
            key=json.dumps(record,sort_keys=True)
            if key in self.fonts:raise ValueError('Duplicate font identity.')
            self.fonts[key]=font
    def __call__(self,record,fallback):
        key=json.dumps(record,sort_keys=True);native=self.fonts.get(key)
        if native is None:return self.fallback(record,fallback)
        cache_key=(key,id(fallback))
        if cache_key not in self.cache:
            self.cache[cache_key]=NativeASCII(native,self.fallback(record,fallback))
            self.cache[cache_key]._fallback_owner=fallback
            if len(self.cache)>CACHE_LIMIT:self.cache.popitem(last=False)
        self.cache.move_to_end(cache_key)
        return self.cache[cache_key]
