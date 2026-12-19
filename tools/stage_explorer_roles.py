"""Setup-only staging of source-bound Explorer band coordinate planes."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
import json,zlib
ROOT=Path(__file__).resolve().parents[1]
PACKET=Path('private/theme-mycomputer-colors-20261219/planes-ie4-v1')
PLUS_PACKET=Path('private/theme-mycomputer-colors-20261219/planes-plus-v1')
INDEX='explorer-color-roles.json'
INDEX_SHA='c6b02d82e5a235eb060f697bbd332a514b42397270692fa91c1e92b1b4a06604'
PLUS_INDEX_SHA='774dbdd8fa8493d1bbee0446e7f83546bdd90a57af572b8e227d300690c666be'


def _read(path,digest):
    if path.is_symlink()or not path.is_file():raise ValueError('Missing or redirected Explorer setup input.')
    with path.open('rb')as f:data=f.read(1048577)
    if len(data)>1048576 or sha256(data).hexdigest()!=digest:raise ValueError('Explorer setup input changed: '+path.name)
    return data


def stage(output,*,root=ROOT,reference_profile='ie4'):
    if reference_profile not in ('ie4','plus'):raise ValueError('Unqualified Explorer artwork reference profile.')
    root=Path(root).resolve();relative=PLUS_PACKET if reference_profile=='plus'else PACKET
    digest=PLUS_INDEX_SHA if reference_profile=='plus'else INDEX_SHA
    packet=root/relative;output=Path(output).resolve()
    if(not output.is_relative_to(root/'private')or packet.resolve()!=packet or output.is_relative_to(packet)or packet.is_relative_to(output)):raise ValueError('Keep Explorer setup output separate from its private source packet.')
    raw=_read(packet/INDEX,digest);index=json.loads(raw);payload={INDEX:raw};records=[]
    if type(index.get('schema'))is not int or index['schema']!=1 or not isinstance(index.get('parts'),dict)or not 1<=len(index['parts'])<=64:raise ValueError('Invalid Explorer setup inventory.')
    for name,item in index['parts'].items():
        png=item['source_png'];plane=item['cells'];w,h=item['dimensions']
        if(png!='explorer-'+name+'.png'or Path(png).name!=png or Path(plane).name!=plane or not plane.endswith('.zlib')or plane in payload
                or type(w)is not int or type(h)is not int or not 1<=w<=1024 or not 1<=h<=1024):raise ValueError('Invalid Explorer setup binding.')
        _read(output/png,item['source_png_sha256']);data=_read(packet/plane,item['cells_sha256'])
        d=zlib.decompressobj();cells=d.decompress(data,w*h+1)
        if len(cells)!=w*h or not d.eof or d.unused_data or not set(cells)<=set(range(25))|{254}:raise ValueError('Invalid Explorer setup coordinates.')
        payload[plane]=data;records.append(dict(type='EXPLORER_ROLE_PLANE',output=plane,sha256=item['cells_sha256'],source=str(relative/plane),source_sha256=item['cells_sha256'],source_png=png,source_png_sha256=item['source_png_sha256']))
    records.append(dict(type='EXPLORER_ROLE_INDEX',output=INDEX,sha256=digest,source=str(relative/INDEX),source_sha256=digest))
    # Validate every source and destination before replacing any generated file.
    for name in payload:
        p=output/name
        if p.is_symlink()or(p.exists()and not p.is_file()):raise ValueError('Unsafe Explorer setup destination.')
    with TemporaryDirectory(dir=output)as folder:
        for name,data in payload.items():p=Path(folder)/name;p.write_bytes(data);p.chmod(0o644)
        for row in records:(Path(folder)/row['output']).replace(output/row['output'])
    return records
