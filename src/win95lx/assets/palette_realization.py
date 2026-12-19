"""Validate a pinned, source-operation realization descriptor during preparation.

The stage must first validate the original probe provenance (including v2's
out-of-band FALSE/TRUE palette-selection recipe). Runtime admits only its exact
approved descriptor hash; a JSON claim alone is not source-capture evidence.
"""
import hashlib,json,re
from win95lx.assets.experimental_palette_model import PaletteRealization,rgb

METHOD='Original palette selected into owned compatible 8bpp DDB; bitmap BitBlt SRCCOPY, overlay SetPixel PALETTEINDEX; select PC_EXPLICIT identity after writes then GetPixel. No screenshot inputs.'
FIELDS=frozenset(('profile','native_context','method','combined_entries','bitmap','overlay','system_palette_unchanged','geometry','evidence_sha256'))
MAX_BYTES=262144

def _sha(value):
    if not isinstance(value,str)or re.fullmatch('[0-9a-f]{64}',value)is None:raise ValueError('Invalid source realization hash.')
    return value

def _pairs(items):
    value={}
    for key,item in items:
        if key in value:raise ValueError('Duplicate realization field.')
        value[key]=item
    return value

def _colors(value,limit):
    if not isinstance(value,list)or len(value)>limit:raise ValueError('Invalid realization colors.')
    try:return tuple(rgb(row)for row in value)
    except (TypeError,ValueError):raise ValueError('Invalid realization RGB.')from None

def validate_realization(data,*,expected_sha256,expected_profile):
    """Return a validated descriptor; no files, executables or screenshots read."""
    if type(data)is not bytes or not 0<len(data)<=MAX_BYTES:raise ValueError('Invalid realization descriptor size.')
    if hashlib.sha256(data).hexdigest()!=_sha(expected_sha256):raise ValueError('The source realization descriptor has changed.')
    try:value=json.loads(data,object_pairs_hook=_pairs)
    except (UnicodeError,ValueError,TypeError):raise ValueError('Invalid source realization descriptor.')from None
    if not isinstance(value,dict)or not FIELDS<=set(value)or set(value)-FIELDS-{'selection_evidence'}:raise ValueError('Invalid realization fields.')
    if not isinstance(expected_profile,str)or not 1<=len(expected_profile)<=100 or any(ord(c)<32 for c in expected_profile)or value['profile']!=expected_profile:raise ValueError('The realization profile does not match.')
    if 'selection_evidence'in value:
        selection=value['selection_evidence']
        if not isinstance(selection,str)or len(selection)>8192 or '\x00'in selection:raise ValueError('Invalid source selector evidence.')
        current=re.search(r'\bcurrent=(\d+)\b',selection)
        if current is None or f"{int(current.group(1))}\t{expected_profile}"not in selection.splitlines():raise ValueError('The source selector evidence does not match.')
    native=value['native_context']
    if (not isinstance(native,dict)or set(native)!={'depth','dpi','resolution'}or type(native['depth'])is not int or native['depth']!=8 or type(native['dpi'])is not int or native['dpi']!=96 or native['resolution']!=[800,600]or any(type(n)is not int for n in native['resolution'])):raise ValueError('Unqualified realization device profile.')
    if value['method']!=METHOD or value['system_palette_unchanged']is not True:raise ValueError('Unqualified source realization operation.')
    geometry=value['geometry'];expected_geometry={'icon_area':[16,29,121,232],'base_window':[163,159,388,331],'sample_origin':[11,46]}
    if geometry!=expected_geometry or any(type(n)is not int for values in geometry.values()for n in values):raise ValueError('Unqualified realization geometry.')
    for kind,limit in(('bitmap',256),('overlay',20)):
        entry=value[kind]
        if not isinstance(entry,dict)or set(entry)!={'logical','realization','origins','phase_invariant','force_background'}:raise ValueError('Invalid realization context fields.')
        logical=_colors(entry['logical'],limit);actual=_colors(entry['realization'],limit)
        if len(actual)!=len(logical)or kind=='overlay'and len(logical)!=20:raise ValueError('Incomplete source realization map.')
        if entry['origins']!=[0,1,7]or any(type(n)is not int for n in entry['origins'])or entry['phase_invariant']is not True or entry['force_background']is not(kind=='overlay'):raise ValueError('Unqualified source realization phases or palette selection.')
    combined=value['combined_entries'];count=len(value['bitmap']['logical'])
    if type(combined)is not int or combined!=20+count:raise ValueError('The combined palette does not match its indexed source.')
    evidence=value['evidence_sha256'];required={'DUAL.BIN','OVER.PAL','COMB.PAL','GEOM.BIN','PEND.JSN','SYSBEF.PAL','SYSAFT.PAL'}
    if count:required|={'BITLOG.PAL','PENDING.BMP'}
    if not isinstance(evidence,dict)or not required<=set(evidence)or len(evidence)>32:raise ValueError('Source realization evidence is incomplete.')
    for name,digest in evidence.items():
        if not isinstance(name,str)or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,63}',name)is None:raise ValueError('Invalid source realization evidence name.')
        _sha(digest)
    if evidence['SYSBEF.PAL']!=evidence['SYSAFT.PAL']:raise ValueError('The source system palette was changed.')
    return value

def load_realization(data,*,expected_sha256,expected_profile,kind,logical):
    """Bind an approved bitmap/overlay map to the caller's original palette.

    Actual capture files and build provenance are verified by asset staging;
    this preparation-time function never opens evidence filenames from JSON.
    """
    if kind not in('bitmap','overlay'):raise ValueError('Unknown source realization kind.')
    value=validate_realization(data,expected_sha256=expected_sha256,expected_profile=expected_profile)
    entry=value[kind];captured=_colors(entry['logical'],256)
    try:original=tuple(rgb(color)for color in logical)
    except (ValueError,TypeError):raise ValueError('Invalid original logical palette.')from None
    if not captured or captured!=original:raise ValueError('Source realization does not match the original logical palette.')
    return PaletteRealization(original,_colors(entry['realization'],256),expected_sha256)
