"""Measured ASCII font records with the existing live-font fallback.

Whole-label preview masks are deliberately not used. Catalog identities require
independent qualification before they can supply native glyphs.
"""
import hashlib,json
from collections import OrderedDict
from pathlib import Path
from win95lx.assets.gdi_font import GDIAtlasFont


# Exact measured catalogs: original46, expanded49 and proven53 records.
# New identities require a regenerated, independently qualified catalog pin.
QUALIFIED_CATALOGS=frozenset((
    '92f486d0f8998da20c6670daa3a9aeeaa5e74649dfbd487677be1b79d5fc3d87',
    'bab1c1537f5ec02c03169401081af0f1b8579aecf9a7c6bf8fc04bc75c657b88',
    '241856df0845ab95374b0e08f9c9c155c9b44deae49f41e62cd93fb5db597f1f',
))
CACHE_LIMIT=128
MAX_CATALOG_BYTES=262144
MAX_ATLAS_BYTES=65536

def _read_bounded(path,limit,label):
    with path.open('rb')as stream:raw=stream.read(limit+1)
    if len(raw)>limit:raise ValueError('Oversized '+label+'.')
    return raw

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
        root=Path(root).resolve();raw_catalog=_read_bounded(root/'catalog.json',MAX_CATALOG_BYTES,'native font catalog')
        # Reject unknown bytes before parsing, including deeply nested JSON.
        if hashlib.sha256(raw_catalog).hexdigest()not in QUALIFIED_CATALOGS:raise ValueError('Unqualified native font catalog.')
        try:value=json.loads(raw_catalog)
        except (ValueError,RecursionError)as error:raise ValueError('Invalid font catalog.')from error
        if not isinstance(value,dict)or type(value.get('schema'))is not int or value['schema']!=1 or not isinstance(value.get('fonts'),list)or not 1<=len(value['fonts'])<=128:raise ValueError('Invalid font catalog.')
        self.fallback=fallback;self.fonts={};self.cache=OrderedDict();self.excluded=[]
        for row in value['fonts']:
            if 'font'not in row:continue
            record=validate_fonts({role:row['font']for role in FONT_ROLES})['caption']
            if row.get('generic_positioning_qualified')is not True:self.excluded.append(record);continue
            path=(root/row['file']).resolve()
            if not path.is_relative_to(root)or path.suffix!='.BIN':raise ValueError('Invalid native font path.')
            raw=_read_bounded(path,MAX_ATLAS_BYTES,'native glyph atlas')
            if hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('Native font hash mismatch.')
            font=GDIAtlasFont(raw,check_extents=True)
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
