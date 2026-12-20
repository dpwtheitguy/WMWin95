#!/usr/bin/env python3
"""Native numeric ComboLBox renderer gate; no GTK/input acceptance implied."""
from pathlib import Path
import argparse,hashlib,json,sys,struct
from copy import deepcopy
import cairo
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from pixels import read,write
from compare import compare_images
from win95lx.assets.bitmap import BitmapFont
from win95lx.control_panel.combo_list import ComboList
from win95lx.shell.combo_box import ComboBox
from win95lx.shell.widgets import Painter
from win95lx.control_panel.theme_appearance import appearance
from win95lx.control_panel.system_colors import SystemColors
from win95lx.apps.theme_frame import SYSTEM_COLORS


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def checked(root,name,digest):
    path=(root/name).resolve()
    if not path.is_relative_to(root.resolve())or sha(path)!=digest:raise ValueError('Native list input changed: '+name)
    return path


def run(root,assets,reference,output):
    root,assets,reference,output=map(lambda p:Path(p).resolve(),(root,assets,reference,output))
    if not output.is_relative_to(root/'private'):raise ValueError('Keep original-derived captures private.')
    spec=json.loads(reference.read_bytes())
    if spec['schema']!=1 or set(spec['profiles'])!={'classic','ie4','plus'}:raise ValueError('Incomplete native profiles.')
    font=BitmapFont(checked(assets,spec['font']['file'],spec['font']['sha256']).read_bytes())
    for name,digest in spec['pins'].items():checked(root,name,digest)
    output.mkdir(exist_ok=False,parents=True);rows=[];old=deepcopy(appearance.values);old_state=appearance.color_state
    try:
        for profile,entries in spec['profiles'].items():
            if len(entries)!=spec.get('states_per_profile',8)or len({entry['state']for entry in entries})!=len(entries):raise ValueError('Incomplete native list profile.')
            for entry in entries:
                image=checked(root,entry['image'],entry['image_sha256']);meta_path=checked(root,entry['metadata'],entry['metadata_sha256']);m=json.loads(meta_path.read_bytes())
                if m['window']!=[80,65,600,411]or m['screen']!=[800,600]or m['bpp']!=8 or m['dpi']!=96 or m['lcid']!=1033 or m['os']!=[4,0,1111]:raise ValueError('Native list conditions differ.')
                if struct.unpack_from('<2i',bytes.fromhex(m['ncm_hex']),8)!=(entry['scrollbar_width'],entry['scrollbar_width']):raise ValueError('Native popup scrollbar metrics differ.')
                control=next(c for c in m['controls']if c['class']=='ComboBox'and c['id']==166)
                logfont=bytes.fromhex(control['font_hex'])
                if logfont[28:].split(b'\0',1)[0]!=b'MS Sans Serif'or control['font_metrics'][0]!=13:raise ValueError('Unqualified list font.')
                if 'size_combo'in m and (m['size_combo']['choices']!=spec['choices']or m['size_combo']['selected']!=spec['selected']or m['size_combo']['open']!=1):raise ValueError('Native list contents differ.')
                selected=entry.get('selected',spec['selected'])
                if 'list_state'in m:
                    state=m['list_state']
                    if (state['rect']!=spec['rect']or state['selected']!=selected
                            or state['top']!=entry['scroll']or state['count']!=len(spec['choices'])
                            or m['combo_state']['selected']!=selected or m['combo_state']['open']!=1):raise ValueError('Native list selection/viewport differs.')
                colors={role:tuple((value>>shift)&255 for shift in(0,8,16))for role,value in zip(SYSTEM_COLORS,m['colors'])}
                appearance.values['colors']=colors;appearance.color_state=SystemColors.prepare(colors,{})
                x,y,width,height=spec['rect'];model=ComboList(ComboBox(tuple(spec['choices']),selected),width,entry['scrollbar_width'],spec['visible_rows']);model.open()
                if 'scroll'in entry:
                    if type(entry['scroll'])is not int or not 0<=entry['scroll']<=model.maximum:raise ValueError('Invalid native viewport.')
                    model.scroll=entry['scroll']
                if model.height!=height:raise ValueError('Native list geometry differs.')
                surface=cairo.ImageSurface(cairo.FORMAT_RGB24,width,height);model.draw(Painter(cairo.Context(surface),font))
                dest=output/profile/entry['state'];dest.mkdir(parents=True);surface.write_to_png(str(dest/'actual.png'))
                sw,sh,pixels=read(image)
                if(sw,sh)!=(800,600):raise ValueError('Native framebuffer geometry differs.')
                expected=(width,height,[pixel for yy in range(y,y+height)for pixel in pixels[yy*sw+x:yy*sw+x+width]])
                result,diff=compare_images(expected,read(dest/'actual.png'),[]);write(dest/'reference.png',*expected);write(dest/'diff.png',width,height,diff)
                rows.append(dict(profile=profile,state=entry['state'],**result))
    finally:appearance.values=old;appearance.color_state=old_state
    result=dict(passed=all(row['passed']for row in rows),comparisons=len(rows),pixels=sum(row['compared_pixels']for row in rows),different_pixels=sum(row['differing_pixels']for row in rows),rows=rows,reference_sha256=sha(reference),validator_sha256=sha(Path(__file__)),source_sha256={name:sha(ROOT/name)for name in('src/win95lx/control_panel/combo_list.py','src/win95lx/shell/combo_box.py','src/win95lx/shell/scrollbar.py','src/win95lx/shell/widgets.py')},scope=__doc__)
    (output/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project-root',type=Path,default=ROOT);p.add_argument('--assets',type=Path,required=True);p.add_argument('--reference',type=Path,default=ROOT/'config/combo-list-reference.json');p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run(a.project_root,a.assets,a.reference,a.output);print(json.dumps({key:r[key]for key in('passed','comparisons','pixels','different_pixels')}));raise SystemExit(not r['passed'])
