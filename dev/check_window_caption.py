#!/usr/bin/env python3
"""Exact sealed native caption regions, independent from whole-window acceptance."""
import argparse,hashlib,json,sys,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','assets','reference-root','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--references',type=Path,default=ROOT/'config/window-caption-reference.json');a=parser.parse_args()
    a.source=a.source.resolve();a.assets=a.assets.resolve();a.reference_root=a.reference_root.resolve();a.output=a.output.resolve()
    if a.output.exists()or not any(a.output.is_relative_to(r/'private')for r in(ROOT,a.reference_root)):parser.error('Use a new private output directory.')
    a.output.mkdir(parents=True);sys.dont_write_bytecode=True;sys.pycache_prefix=str(a.output.with_name('absent-'+uuid.uuid4().hex));sys.path[:0]=[str(a.source),str(ROOT/'tools')]
    from candidate_scope import inventory
    before=inventory(a.source)
    import cairo
    from copy import deepcopy
    from pixels import read
    from win95lx.shell.window_caption import CaptionMetrics,draw
    from win95lx.shell.widgets import Painter
    from win95lx.assets.bitmap import BitmapFont
    from win95lx.shell.caption_glyphs import load_caption_glyphs
    from win95lx.control_panel.theme_appearance import appearance,DEFAULTS,FontLibrary,_logfont
    from win95lx.apps.theme_frame import SYSTEM_COLORS
    assert Path(sys.modules[draw.__module__].__file__).resolve().is_relative_to(a.source)
    inputs={}
    def verify(base,row):
        path=base/row['path'];assert not path.is_symlink()
        raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest();assert digest in [row['sha256'],*row.get('accepted_sha256',[])],str(path)
        inputs[str(path)]=digest;return path
    config=json.loads(a.references.read_text())
    if config.get('schema')!=1 or not isinstance(config.get('cases'),list)or not 1<=len(config['cases'])<=64:
        raise ValueError('A nonempty native caption case manifest is required.')
    if len({c['name']for c in config['cases']})!=len(config['cases'])or any(not c.get('regions')for c in config['cases']):
        raise ValueError('Native caption cases need unique names and named regions.')
    for row in config['assets']:verify(a.assets,row)
    for row in config['profile_evidence']:verify(a.reference_root,row)
    font=BitmapFont((a.assets/'ms-sans-serif-8.fnt').read_bytes());appearance.font_resolver=FontLibrary(a.assets/'font-library');glyphs=load_caption_glyphs(a.assets);rows=[]
    for case in config['cases']:
        reference=verify(a.reference_root,case['reference']);data=json.loads(verify(a.reference_root,case['metadata']).read_text())
        appearance.values=deepcopy(DEFAULTS);appearance.color_state=None
        if case['format']=='folder':
            win=data['folder']['window'];bounds=win['rect'];active=bool(win['active']);restored=bool(win['style']&0x1000000);title=win['title'];sm=data['system_metrics']
            metrics=CaptionMetrics(sm[4],sm[5],sm[6],sm[7]);record=_logfont(bytes.fromhex(data['caption_font']['logfont']),0)
        else:
            bounds=data['window'];active=True;restored=False;title='My Computer';sm=data['system_metrics']
            assert(data['dpi'],data['bpp'],data['lcid'])==(96,8,1033)
            metrics=CaptionMetrics(sm[0],sm[1],sm[4],sm[5],sm[11],sm[12]);record=_logfont(bytes.fromhex(data['ncm_hex']),24)
        assert bounds==case['window']
        appearance.values['fonts']['caption']=record
        appearance.values['colors']={name:[(value>>b)&255 for b in(0,8,16)]for name,value in zip(SYSTEM_COLORS,data['colors'])}
        image=cairo.ImageSurface(cairo.FORMAT_RGB24,800,600);layout=metrics.layout(*bounds[:3],restored=restored)
        assert draw(Painter(cairo.Context(image),font),title,layout,active=active,glyphs=glyphs)
        actual=a.output/(case['name']+'.png');image.write_to_png(str(actual));rw,rh,rp=read(reference);aw,ah,ap=read(actual)
        # Regions are pinned native evidence, never derived from the renderer
        # under test: a moved or omitted control cannot move its own oracle.
        for region in case['regions']:
            x,y,w,h=region['rect'];assert x>=0 and y>=0 and x+w<=rw and y+h<=rh
            count=sum(rp[(y+j)*rw+x+i]!=ap[(y+j)*aw+x+i]for j in range(h)for i in range(w))
            rows.append({'case':case['name'],'region':region['name'],'rect':region['rect'],'different_pixels':count})
    assert before==inventory(a.source)and not Path(sys.pycache_prefix).exists()
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in inputs.items())
    report={'passed':not any(r['different_pixels']for r in rows),'regions':rows,'inputs':inputs,'source_inventory_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),'scope':config['scope']}
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'regions':len(rows),'passing':sum(r['different_pixels']==0 for r in rows),'scope':config['scope']}));return 0 if report['passed']else 1

if __name__=='__main__':raise SystemExit(main())
