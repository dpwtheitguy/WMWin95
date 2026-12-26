#!/usr/bin/env python3
"""Prepare original local classic/IE4/Plus startup images; keep outputs private."""
from pathlib import Path
import argparse,hashlib,json,shutil,struct,tempfile
from stage_boot_theme import stage_theme


def bitmap_ppm(source,output):
    data=Path(source).read_bytes()
    if (data[:2]!=b'BM'or len(data)<1078 or struct.unpack_from('<I',data,14)[0]!=40
            or struct.unpack_from('<iiHHI',data,18)!=(320,400,1,8,0)):
        raise ValueError('Expected an original320×400 uncompressed8-bit startup bitmap.')
    offset=struct.unpack_from('<I',data,10)[0]
    if offset<1078 or offset+128000>len(data):raise ValueError('Truncated startup bitmap.')
    # Realize the original VGA6 DAC, matching the prepared QEMU references.
    def dac(v):n=v>>2;return(n<<2)|(3 if n&1 else 0)
    palette=[bytes(dac(data[54+i*4+j])for j in(2,1,0))for i in range(256)]
    pixels=b''.join(palette[data[offset+(399-y)*320+x]]*2 for y in range(400)for x in range(320))
    Path(output).write_bytes(b'P6\n640 400\n255\n'+pixels)


def stage(classic,ie4,plus,output):
    output=Path(output)
    if output.exists():raise FileExistsError(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.boot-profiles-',dir=output.parent)as tmp:
        temp=Path(tmp);root=temp/'result';root.mkdir();sources={};counts={}
        for name,captures in (('classic',classic),('ie4',ie4),('plus',plus)):
            staged=temp/'win95lx';counts[name]=stage_theme([Path(p)for p in captures],staged)
            script=(staged/'win95lx.script').read_text().replace('Image("background.png")','Image("'+name+'/background.png")').replace('Image("ribbon-"','Image("'+name+'/ribbon-"')
            (root/(name+'.script')).write_text(script)
            if name=='ie4':shutil.copyfile(staged/'win95lx.plymouth',root/'win95lx.plymouth');(root/'win95lx.script').write_text(script)
            (staged/'win95lx.script').unlink();(staged/'win95lx.plymouth').unlink();staged.rename(root/name)
            sources[name]=[{'path':str(Path(p).resolve()),'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest()}for p in captures]
        files={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()for p in root.rglob('*')if p.is_file()}
        (root/'profiles.json').write_text(json.dumps(dict(schema=1,profiles=['classic','ie4','plus'],frame_counts=counts,sources=sources,files=files),indent=2)+'\n')
        root.rename(output)
    return counts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in('classic','ie4','plus'):p.add_argument('--'+name,nargs='+',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path);a=p.parse_args();print(stage(a.classic,a.ie4,a.plus,a.output))


if __name__=='__main__':main()
