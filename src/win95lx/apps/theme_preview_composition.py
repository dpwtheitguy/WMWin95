"""Pure pending-selection composition. No provider writes or GUI side effects."""
from copy import deepcopy
import hashlib,json,re
from win95lx.control_panel.theme_preferences import COMPONENTS
from win95lx.control_panel.theme_appearance import validate_colors

VISUAL=('wallpaper','icons','colors','fonts','metrics')

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest()

def compose_pending(theme, selected, current, *, split_font_sizes=True):
    if not isinstance(theme,dict) or not isinstance(current,dict):raise ValueError('A current and pending theme definition are required.')
    selected=tuple(selected)
    if len(set(selected))!=len(selected)or any(name not in COMPONENTS for name in selected):raise ValueError('Invalid selected theme components.')
    if any(name not in theme for name in selected):raise ValueError('Selected theme component is absent.')
    value=deepcopy(current)
    for name in selected:value[name]=deepcopy(theme[name])
    # Missing fields in a legacy three-component file retain actual current
    # settings; semantic defaults are not substituted for available providers.
    for name in ('colors','fonts','metrics'):
        if name not in value:raise ValueError('The current '+name+' settings are unavailable.')
    if split_font_sizes:
        from win95lx.control_panel.theme_components import compose_fonts,compose_metrics
        value['fonts']=compose_fonts(theme.get('fonts',current['fonts']),current['fonts'],styles='fonts'in selected,sizes='metrics'in selected)
        if 'metrics'in selected:value['metrics']=compose_metrics(theme['metrics'],current['metrics'])
    return value

class ComponentPalettes:
    """Identity-bound native operation variants; no screenshot-derived colors."""
    def __init__(self,assets):
        from pathlib import Path
        self.assets=Path(assets).resolve();self.entries=[];self.cache={}
        path=self.assets/'theme-component-preview-profiles.json'
        try:raw=path.read_bytes()
        except FileNotFoundError:return
        if len(raw)>128*1024:raise ValueError('Component palette catalog is too large.')
        def unique(pairs):
            result={}
            for key,value in pairs:
                if key in result:raise ValueError('Duplicate component palette field.')
                result[key]=value
            return result
        value=json.loads(raw,object_pairs_hook=unique)
        if not isinstance(value,dict)or set(value)!={'schema','variants'}or type(value['schema'])is not int or value['schema']!=1 or not isinstance(value['variants'],list)or len(value['variants'])>64:raise ValueError('Invalid component palette catalog.')
        identities=set()
        fields={'theme','effective_colors','wallpaper_source_sha256','realization_file','realization_sha256','realization_profile','evidence'}
        for row in value['variants']:
            if not isinstance(row,dict)or set(row)!=fields:raise ValueError('Invalid component palette variant.')
            for key,limit in (('theme',100),('realization_profile',256),('evidence',512)):
                if not isinstance(row[key],str)or not row[key]or len(row[key])>limit or any(ord(c)<32 for c in row[key]):raise ValueError('Invalid component palette '+key+'.')
            if validate_colors(row['effective_colors'])!=row['effective_colors']:raise ValueError('Invalid component palette colors.')
            for key in ('realization_sha256','wallpaper_source_sha256'):
                digest=row[key]
                if key=='wallpaper_source_sha256'and digest is None:continue
                if not isinstance(digest,str)or re.fullmatch('[0-9a-f]{64}',digest)is None:raise ValueError('Invalid component palette hash.')
            filename=row['realization_file']
            if not isinstance(filename,str)or not filename or len(filename)>128 or Path(filename).name!=filename or '/'in filename or '\\'in filename or filename in ('.','..'):raise ValueError('Invalid component palette source path.')
            identity=(row['theme'],fingerprint(row['effective_colors']),row['wallpaper_source_sha256'])
            if identity in identities:raise ValueError('Ambiguous component palette variant.')
            identities.add(identity)
            self.entries.append(deepcopy(row))
    def resolve(self,name,colors,wallpaper_sha):
        from win95lx.assets.palette_realization import load_realization,MAX_BYTES
        from win95lx.assets.experimental_palette_model import PaletteContext
        from pathlib import Path
        for row in self.entries:
            if (row['theme'],row['effective_colors'],row['wallpaper_source_sha256'])!=(name,colors,wallpaper_sha):continue
            file=row['realization_file'];path=self.assets/file
            if Path(file).name!=file or path.resolve().parent!=self.assets:raise ValueError('Invalid component palette source path.')
            if file not in self.cache:
                with path.open('rb')as stream:raw=stream.read(MAX_BYTES+1)
                if len(raw)>MAX_BYTES or hashlib.sha256(raw).hexdigest()!=row['realization_sha256']:raise ValueError('Component palette source changed.')
                self.cache[file]=raw
            raw=self.cache[file];parsed=json.loads(raw)
            overlay_logical=tuple(tuple(c)for c in parsed['overlay']['logical'])
            overlay=load_realization(raw,expected_sha256=row['realization_sha256'],expected_profile=row['realization_profile'],kind='overlay',logical=overlay_logical)
            return raw,row,PaletteContext(overlay_logical,overlay)
        return None

class ComponentBrushes:
    """Immutable GDI operation tiles, bound to exact logical palette and RGB."""
    def __init__(self,assets):
        from pathlib import Path
        from win95lx.assets.qualified_palette import MeasuredBrushTile
        path=Path(assets)/'theme-component-brushes.json';self.tiles={}
        try:
            with path.open('rb')as stream:raw=stream.read(32769)
        except FileNotFoundError:return
        if len(raw)>32768:raise ValueError('Component brush catalog is too large.')
        value=json.loads(raw)
        if not isinstance(value,dict)or set(value)!={'schema','variants'}or type(value['schema'])is not int or value['schema']!=1 or not isinstance(value['variants'],list)or len(value['variants'])>16:raise ValueError('Invalid component brush catalog.')
        for row in value['variants']:
            fields={'source','logical_palette','physical_rgb','evidence','evidence_sha256','native_brush_sha256','native_palette_sha256','scope'}
            if not isinstance(row,dict)or set(row)!=fields:raise ValueError('Invalid component brush record.')
            for field in ('evidence_sha256','native_brush_sha256','native_palette_sha256'):
                if not isinstance(row[field],str)or re.fullmatch('[0-9a-f]{64}',row[field])is None:raise ValueError('Invalid component brush provenance hash.')
            rgb=row['physical_rgb']
            if not isinstance(rgb,list)or len(rgb)!=192 or any(type(c)is not int or not 0<=c<=255 for c in rgb):raise ValueError('Invalid component brush pixels.')
            tile=MeasuredBrushTile(tuple(row['source']),tuple(tuple(c)for c in row['logical_palette']),bytes(rgb),row['evidence'])
            identity=(tile.source,tile.logical_palette)
            if identity in self.tiles:raise ValueError('Ambiguous component brush operation.')
            self.tiles[identity]=tile
    def get(self,color,context):return self.tiles.get((tuple(color),context.logical))
