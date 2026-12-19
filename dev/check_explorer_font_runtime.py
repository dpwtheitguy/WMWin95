#!/usr/bin/env python3
"""Replay native screen font specimens through actual FontLibrary/Painter.

Named glyph regions only, not Explorer control ownership, layout or Themes Apply.
"""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('source','assets','reference-root','output'):parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--references',type=Path,default=ROOT/'config/explorer-control-fonts-reference.json')
    a=parser.parse_args();a.source=a.source.resolve();a.assets=a.assets.resolve();a.reference_root=a.reference_root.resolve();a.output=a.output.resolve()
    if a.output.exists()or not a.output.is_relative_to(a.reference_root/'private'):parser.error('Use a new private output directory.')
    sys.dont_write_bytecode=True;sys.path[:0]=[str(a.source),str(ROOT/'tools')]
    import cairo
    from copy import deepcopy
    from unittest.mock import patch
    from candidate_scope import inventory
    from pixels import read
    from win95lx.control_panel.theme_appearance import appearance,DEFAULTS,FontLibrary
    from win95lx.shell.widgets import Painter
    from win95lx.assets.bitmap import BitmapFont
    for obj in (FontLibrary,Painter):assert Path(sys.modules[obj.__module__].__file__).resolve().is_relative_to(a.source)
    source_before=inventory(a.source);assets_before=inventory(a.assets)
    config=json.loads(a.references.read_text());font=BitmapFont((a.assets/'ms-sans-serif-8.fnt').read_bytes());library=FontLibrary(a.assets/'font-library');records=[r['font']for r in config['fonts']]
    # Prepare cache/fallback objects and glyph point sets before paint.
    prepared=[library(record,font)for record in records]
    for selected in prepared:
        for code in range(32,127):selected.glyph(chr(code))
    before=(appearance.values,appearance.font_resolver,appearance.color_state)
    a.output.mkdir();results=[]
    try:
        appearance.values=deepcopy(DEFAULTS);appearance.font_resolver=library;appearance.color_state=None
        for profile in config['profiles']:
            folder=a.reference_root/profile['folder'];scene=json.loads((folder/'screen.json').read_text())
            for name in ('screen.json','state-screen.png'):
                if hashlib.sha256((folder/name).read_bytes()).hexdigest()!=profile['files'][name]:raise ValueError('Changed native runtime oracle.')
            rw,rh,rp=read(folder/'state-screen.png');surface=cairo.ImageSurface(cairo.FORMAT_RGB24,rw,rh);cr=cairo.Context(surface);cr.set_source_rgb(1,1,1);cr.paint();p=Painter(cr,font)
            for region in scene['regions']:
                if region['font']not in profile['accepted']:continue
                index=region['font'];appearance.values['fonts']['caption']=records[index]
                x,y,w,h=region['rect']
                with patch.object(Path,'open',side_effect=AssertionError('Font paint performed file I/O')):
                    p.text(config['labels'][region['label']],x+4,y+4,(0,0,0),role='caption')
            output=a.output/(profile['name']+'.png');surface.write_to_png(str(output));aw,ah,ap=read(output)
            for region in scene['regions']:
                if region['font']not in profile['accepted']:continue
                x,y,w,h=region['rect'];difference=sum(rp[(y+j)*rw+x+k]!=ap[(y+j)*aw+x+k]for j in range(h)for k in range(w))
                index=region['font'];results.append({'profile':profile['name'],'font':index,'label':config['labels'][region['label']],'rect':region['rect'],'different_pixels':difference,'cell_height':prepared[index].height,'address_width':prepared[index].width('Address')})
        if len(results)!=3*sum(len(p['accepted'])for p in config['profiles']):raise ValueError('Incomplete runtime font matrix.')
        assert inventory(a.source)==source_before and inventory(a.assets)==assets_before
        report={'passed':not any(r['different_pixels']for r in results),'regions':results,'source_inventory_sha256':hashlib.sha256(json.dumps(source_before,sort_keys=True).encode()).hexdigest(),'asset_inventory_sha256':hashlib.sha256(json.dumps(assets_before,sort_keys=True).encode()).hexdigest(),'scope':__doc__}
        (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'regions':len(results),'exact':sum(r['different_pixels']==0 for r in results),'passed':report['passed']}));return int(not report['passed'])
    finally:appearance.values,appearance.font_resolver,appearance.color_state=before


if __name__=='__main__':raise SystemExit(main())
