#!/usr/bin/env python3
"""Verify complete native WordPad menu bands with source/art/provenance guards."""
from pathlib import Path
import sys,json,cairo,hashlib
import argparse
parser=argparse.ArgumentParser(description=__doc__)
for name in('source','assets','asset-manifest','native','native-pins','output'):parser.add_argument('--'+name,type=Path,required=True)
a=parser.parse_args();sys.dont_write_bytecode=True;W=Path(__file__).resolve().parents[1];source=a.source.resolve();out=a.output.resolve();sys.path[:0]=[str(source),str(W/'tools')]
from pixels import read,write
from compare import crop,compare_images
from win95lx.assets.bitmap import BitmapFont
from win95lx.control_panel.theme_appearance import appearance,FontLibrary,parse_metrics
from win95lx.control_panel.menu_typography import heading_geometry,draw_heading,draw_band_edge
from win95lx.apps.theme_frame import SYSTEM_COLORS
from win95lx.shell.widgets import Painter
assets=a.assets.resolve();assert any(parent.name=='private'for parent in out.parents)
assert not any(out.is_relative_to(path)for path in(source,assets,a.native.resolve()))
from candidate_scope import inventory
from check_asset_bundle import validate_bundle
before=inventory(source);asset_before=inventory(assets);validate_bundle(assets,json.loads(a.asset_manifest.read_text()))
seal=json.loads(a.native_pins.read_text());assert seal['profile']=='osr2_5-ie4-plus95'
for name,digest in seal['pins'].items():
 assert Path(name).name==name and hashlib.sha256((a.native/name).read_bytes()).hexdigest()==digest
folder=a.native.resolve();receipt=json.loads((folder/'receipt.json').read_text());restore=json.loads((folder/'restore-diff.json').read_text());assert receipt['done']['complete']and restore['different_pixels']==0 and restore['media_equal']and len(receipt['states'])==26 and json.loads((folder/'final-status.json').read_text())['running']
assert receipt['socket']=='windows95-plus-reference.qmp'
assert Path(sys.modules[draw_heading.__module__].__file__).resolve().is_relative_to(source)
font=BitmapFont((assets/'ms-sans-serif-8.fnt').read_bytes());appearance.font_resolver=FontLibrary(assets/'font-library')
out.mkdir(parents=True,exist_ok=False);rows=[]
for i in range(13):
 meta_path=folder/('p%02df.json'%i);image=folder/('state-p%02df.png'%i);pins=receipt['states']['P%02dF'%i];assert hashlib.sha256(image.read_bytes()).hexdigest()==pins['png_sha256']and hashlib.sha256(meta_path.read_bytes()).hexdigest()==pins['meta_sha256'];meta=json.loads(meta_path.read_text());assert meta['screen']==[800,600]and meta['dpi']==96 and meta['bpp']==8 and meta['lcid']==1033;appearance.values['fonts'],appearance.values['metrics']=parse_metrics(bytes.fromhex(meta['ncm_hex']),bytes.fromhex(meta['icon_metrics_hex']));appearance.color_state=None;appearance.update('colors',{r:tuple((v>>s)&255 for s in(0,8,16))for r,v in zip(SYSTEM_COLORS,meta['colors'])});appearance.set_stock_display(True)
 x,y,_,height=meta['menu_rectangles'][0];surface=cairo.ImageSurface(cairo.FORMAT_RGB24,592,height+2);cr=cairo.Context(surface);Painter(cr,font).fill(0,0,592,height+2,'Menu');left=0;geometry=[]
 for label,rect in zip(('_File','_Edit','_View','_Insert','F_ormat','_Help'),meta['menu_rectangles']):
  width=heading_geometry(appearance.font('menu',font),label,height)[2];geometry.append([x+left,y,width,height]==rect);cr.save();cr.translate(left,0);draw_heading(Painter(cr,font),label,width,height);cr.restore();left+=width
 draw_band_edge(Painter(cr,font),592,height+2);actual=out/('%02d.png'%i);surface.write_to_png(str(actual));result,diff=compare_images(crop(read(image),(x,y,592,height+2)),read(actual),[]);rows.append(dict(theme=meta['requested'],geometry=geometry,**result));write(out/('%02d-diff.png'%i),592,height+2,diff)
assert before==inventory(source)and asset_before==inventory(assets)
(out/'result.json').write_text(json.dumps(dict(scope='13PlusOSR2.5 fresh complete menu bands and78item rectangles;not open-popup/input/full app acceptance',source=str(source),source_inventory_sha256=hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),rows=rows,passed=all(r['passed']and all(r['geometry'])for r in rows)),indent=2)+'\n');print([(r['theme'],r['differing_pixels'],all(r['geometry']))for r in rows]);raise SystemExit(not all(r['passed']and all(r['geometry'])for r in rows))
