#!/usr/bin/env python3
"""Render current band code against sealed original-VM control regions.

Offline color/raster gate only. Does not accept real input, whole applets or the
recorded Plus stock-icon exception. Actual guest input has a separate fixture.
"""
import argparse,hashlib,json,sys,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=ROOT/'src');p.add_argument('--assets',type=Path,required=True)
    p.add_argument('--reference-root',type=Path,default=ROOT);p.add_argument('--references',type=Path,default=ROOT/'config/explorer-band-reference.json');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.source=a.source.resolve();a.assets=a.assets.resolve();a.output=a.output.resolve();a.reference_root=a.reference_root.resolve()
    if a.output.exists()or not any(a.output.is_relative_to(root/'private')for root in (ROOT,a.reference_root)):p.error('Use a fresh private output directory.')
    a.output.mkdir(parents=True);prefix=a.output.with_name('absent-'+uuid.uuid4().hex)
    sys.pycache_prefix=str(prefix);sys.dont_write_bytecode=True;sys.path[:0]=[str(a.source),str(ROOT/'tools')]
    from candidate_scope import inventory
    before=inventory(a.source)
    import cairo
    from copy import deepcopy
    from types import SimpleNamespace as NS
    from unittest.mock import patch
    from pixels import read
    from win95lx.shell import computer_view
    explorer_colors=None
    if(a.source/'win95lx/shell/explorer_colors.py').is_file():from win95lx.shell import explorer_colors
    from win95lx.shell.model import Window
    from win95lx.shell.widgets import Painter
    from win95lx.assets.bitmap import BitmapFont
    from win95lx.assets.live_regions import tagged_context,present
    from win95lx.control_panel.display_preferences import color_surface
    from win95lx.control_panel.theme_appearance import appearance,DEFAULTS,DEFAULT_COLORS
    from win95lx.control_panel.system_colors import load_tiles
    from win95lx.apps.theme_frame import SYSTEM_COLORS
    for module in tuple(m for m in (computer_view,explorer_colors)if m is not None):assert Path(module.__file__).resolve().is_relative_to(a.source)
    config=json.loads(a.references.read_text());inputs={}
    def verified(record,base):
        path=base/record['path']
        if path.is_symlink()or sha(path)!=record['sha256']:raise ValueError('Changed gate input: '+str(path))
        inputs[str(path)]=record['sha256'];return path
    for row in config['assets']:verified(row,a.assets)
    font=BitmapFont((a.assets/'ms-sans-serif-8.fnt').read_bytes());themes=json.loads((a.assets/'themes-library.json').read_text())['themes'];rows=[];start=time.monotonic()
    for case in config['cases']:
        reference=verified(case['reference'],a.reference_root);meta=json.loads(verified(case['metadata'],a.reference_root).read_text())
        if meta['window']!=case['window']:raise ValueError('Reference window geometry changed.')
        if 'dpi'in meta and(meta['dpi'],meta['bpp'],meta['lcid'])!=(96,8,1033):raise ValueError('Reference display conditions changed.')
        colors=themes[case['theme']]['colors']if 'theme'in case else {name:[(value>>shift)&255 for shift in(0,8,16)]for name,value in zip(SYSTEM_COLORS,meta['colors'])}
        appearance.values=deepcopy(DEFAULTS);appearance.color_state=None;appearance.color_intent=deepcopy(DEFAULT_COLORS);appearance.tiles=load_tiles(a.assets/'stock-brush-tiles.json');appearance.set_stock_display(True,notify=False);appearance.update('colors',colors)
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,800,600);ctx=tagged_context(cairo.Context(image),800,600,appearance.color_state)
        shell=NS(assets=a.assets,images={'mouse':None},small_images={},popup=None,address_window=None,item_selection=None,hit=lambda *args:None)
        x,y,w,h=meta['window'];win=Window(case.get('kind','computer'),'My Computer',x,y,w,h,web_view=False)
        if case.get('history'):win.back_history=[('computer','My Computer',None,None)]
        with patch('win95lx.shell.namespace_view.draw'),patch.object(computer_view,'control_entries',return_value=()):computer_view.draw(shell,Painter(ctx,font),win)
        final=present(image,color_surface(image,1),1,ctx);path=a.output/(case['name']+'.png');final.write_to_png(str(path));rw,rh,rp=read(reference);aw,ah,ap=read(path)
        for region in case['regions']:
            rx,ry,rw0,rh0=region['rect'];count=sum(rp[(ry+dy)*rw+rx+dx]!=ap[(ry+dy)*aw+rx+dx]for dy in range(rh0)for dx in range(rw0))
            rows.append({'case':case['name'],'region':region['name'],'rect':region['rect'],'different_pixels':count,'passed':count==0})
    assert before==inventory(a.source)and not prefix.exists()
    assert all(sha(Path(path))==value for path,value in inputs.items())
    report={'cases':rows,'passed':all(r['passed']for r in rows),'seconds':time.monotonic()-start,'source_inventory_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),'inputs':inputs,'scope':config['scope'],'remaining':config['remaining']}
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'regions':len(rows),'passing':sum(r['passed']for r in rows),'failed':sum(not r['passed']for r in rows),'scope':config['scope']}))
    return 0 if report['passed']else 1

if __name__=='__main__':raise SystemExit(main())
