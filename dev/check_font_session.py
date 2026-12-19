"""Check process-local application fonts alongside a real isolated personal install."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import argparse,hashlib,json,os,shutil,subprocess,sys,time

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--assets',type=Path,default=root/'private/shell-assets')
parser.add_argument('--src',type=Path,default=root/'src')
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
assets=args.assets.resolve()
if not args.output.resolve().is_relative_to((root/'private').resolve()) or args.output.exists() or args.output.resolve().is_relative_to(args.src.resolve()) or args.output.resolve().is_relative_to(assets):
    parser.error('Use a fresh private receipt outside the source and asset trees.')
if not __debug__:
    parser.error('The regression assertions require an unoptimized interpreter.')
sys.dont_write_bytecode=True
library=(assets/'font-library').resolve()
sys.path.insert(0,str(args.src.resolve()))
with TemporaryDirectory(prefix='win95lx-font-session-') as temp:
    home=Path(temp)
    personal=home/'.local/share/fonts/Win95LX'
    conf=home/'fonts.conf'
    conf.write_text(f'<fontconfig><dir>{personal}</dir><cachedir>{home}/cache</cachedir></fontconfig>')
    os.environ.update(HOME=temp,XDG_CONFIG_HOME=str(home/'.config'),XDG_DATA_HOME=str(home/'.local/share'),XDG_CACHE_HOME=str(home/'.cache'),FONTCONFIG_FILE=str(conf))
    from win95lx.control_panel import font_catalog,theme_appearance
    sys.path.insert(0,str(root/'tools'))
    from candidate_scope import inventory
    before=inventory(args.src)
    modules={}
    for module in (font_catalog,theme_appearance):
        path=Path(module.__file__).resolve()
        modules[str(path.relative_to(args.src.resolve()))]=hashlib.sha256(path.read_bytes()).hexdigest()
    assert not theme_appearance.load_session(home/'.config/win95lx',library)
    catalog=font_catalog.FontCatalog()
    scanner=catalog.scanner
    source=home/'test-copy.ttf'
    shutil.copyfile(assets/'fonts-source-arial.ttf',source)
    original=source.read_bytes()
    def dump():args.output.write_text(json.dumps(report,indent=2)+'\n')
    def key(face):return (str(face.path.relative_to(library)),face.index,face.family,face.style,face.format,face.version)
    def library_faces(rows):return sorted(key(face) for face in rows if face.path.is_relative_to(library))
    initial=library_faces(scanner.inventory())
    by_folder=Counter(row[0].split('/')[0] for row in initial)
    index=(library/'inventory.json').read_bytes()
    metadata=json.loads(index)['fonts']
    expected=set()
    for entry in metadata:
        path=library/entry['file']
        if entry.get('readable') and path.suffix.lower() in ('.ttf','.otf'):
            assert path.resolve().is_relative_to(library)
            assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256']
            expected.update((entry['file'],face['index']) for face in entry['faces'])
    assert len(by_folder)>1 and {(row[0],row[1]) for row in initial}==expected
    report=dict(src=str(args.src.resolve()),modules=modules,source_files=len(before),
              source_hash=hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),
              library_manifest=hashlib.sha256(index).hexdigest(),before=initial,
              folders=by_folder,events=[])
    def verify(tag,names=()):
        visible=library_faces(scanner.inventory())
        listed=library_faces(catalog.inventory())
        published=set(subprocess.check_output(['fc-list','--format','%{file}\n'],text=True).splitlines())
        mapped=set(str(personal/name) for name in names)
        rows=[str(face.path) for face in scanner.inventory() if face.path.parent==personal]
        record=dict(stage=tag,application_faces=len(visible),listed=len(listed),
               external=[Path(p).name for p in sorted(published)],ledger=sorted(catalog.ledger()),
               matches=visible==listed==initial,duration=round(time.monotonic()-start,3))
        report['events'].append(record);dump();print(record,flush=True)
        assert published==mapped==set(rows) and sorted(catalog.ledger())==sorted(names)
        assert source.read_bytes()==original
        assert visible==listed==initial,tag
    start=time.monotonic();verify('startup')
    for copy,kind in [(True,'copy'),(False,'link')]:
        start=time.monotonic();installed=catalog.install(source,copy=copy)[0].path
        assert installed.is_symlink()!=copy
        verify(kind,[installed.name])
        start=time.monotonic();catalog.remove(installed)
        verify('remove-'+kind)
    # A ledger write occurs after publishing. Both install and removal must
    # reverse their own cache changes without touching session registrations.
    def fail(operation,exc):
        try:operation()
        except exc:return
        raise AssertionError(f'Expected {exc.__name__}')
    start=time.monotonic()
    with patch.object(catalog,'save_ledger',side_effect=OSError('full medium')):
        fail(lambda:catalog.install(source),OSError)
    verify('failed-copy-ledger')
    installed=catalog.install(source)[0].path
    start=time.monotonic()
    with patch.object(catalog,'save_ledger',side_effect=OSError('full medium')):
        fail(lambda:catalog.remove(installed),OSError)
    verify('failed-remove-ledger',[installed.name])
    catalog.remove(installed)
    # A failure during staging must leave the old config current, even when
    # a second refresh fails in the caller's rollback path.
    for fn in ['FcConfigSetCurrent','FcConfigBuildFonts','FcConfigAppFontAddFile','FcDirCacheRead','FcInitLoadConfig']:
        start=time.monotonic()
        current=scanner.lib.FcConfigGetCurrent()
        with patch.object(scanner.lib,fn,return_value=0) as failure:
            fail(lambda:catalog.install(source),RuntimeError)
            assert failure.call_count==2
        assert scanner.lib.FcConfigGetCurrent()==current and not (personal/source.name).exists()
        verify('failed-'+fn)
    # Register a process-private face outside the theme library. A disappearing
    # or invalid file cannot silently publish a stripped application font set.
    extra=home/'session-only.ttf'
    extra.write_bytes(original)
    assert scanner.lib.FcConfigAppFontAddFile(scanner.lib.FcConfigGetCurrent(),os.fsencode(extra))
    assert scanner.visible(extra)
    for problem in ('missing','corrupt'):
        start=time.monotonic();current=scanner.lib.FcConfigGetCurrent()
        if problem=='missing':extra.unlink()
        else:extra.write_bytes(b'invalid font')
        fail(scanner.refresh,RuntimeError)
        assert scanner.lib.FcConfigGetCurrent()==current and scanner.visible(extra)
        extra.write_bytes(original)
        verify(problem+'-app-file')
    start=time.monotonic();scanner.refresh()
    assert scanner.visible(extra)
    verify('restored-app-file')
    # Freeze a reader precisely after it acquired its config. Publish another
    # one, then let that reader finish using the old, still referenced object.
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event,Barrier
    reader=font_catalog.Fontconfig()
    def check_reader():
        faces=reader.inventory()
        assert library_faces(faces)==initial
        assert {face.path for face in faces if not face.path.is_relative_to(library)}=={extra}
    acquired,release=Event(),Event()
    old=scanner.lib.FcConfigGetCurrent()
    read=reader.lib.FcFontList
    def paused(config,pattern,objects):
        assert config==old
        acquired.set()
        assert release.wait(5)
        return read(config,pattern,objects)
    start=time.monotonic()
    with ThreadPoolExecutor(max_workers=1) as pool,patch.object(reader.lib,'FcFontList',side_effect=paused):
        task=pool.submit(check_reader)
        try:
            assert acquired.wait(5)
            scanner.refresh()
            assert old!=scanner.lib.FcConfigGetCurrent()
        finally:release.set()
        task.result(timeout=5)
    verify('old-reader-across-publication')
    # Private preview configs are never published. Repeated readers must see
    # every library identity and no temporary preview path.
    ready=Barrier(4,timeout=5)
    def reads():
        ready.wait()
        for _ in range(20):check_reader()
    def previews():
        private=font_catalog.Fontconfig();ready.wait()
        for _ in range(40):
            config=private.preview_config([source])
            try:assert config!=private.lib.FcConfigGetCurrent()
            finally:private.destroy_config(config)
    def refreshes():
        ready.wait()
        for _ in range(10):
            scanner.refresh_directory(personal)
            scanner.refresh()
    start=time.monotonic()
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(task) for task in (reads,reads,previews,refreshes)]
        for task in futures:task.result(timeout=30)
    verify('concurrent-40-reads-40-previews-20-publications')
    from contextlib import ExitStack
    # Every owned ctypes reference must be released once, including all
    # borrowed-set readers and failed publish/restore paths.
    owned=Counter();released=Counter()
    def count(fn,kind):
        def tracked(*args):
            value=fn(*args)
            if kind=='release':released[args[0]]+=1
            elif value:owned[value]+=1
            return value
        return tracked
    start=time.monotonic()
    with ExitStack() as stack:
        for name in ('FcConfigReference','FcInitLoadConfig','FcConfigCreate','FcConfigDestroy'):
            stack.enter_context(patch.object(scanner.lib,name,count(getattr(scanner.lib,name),'release' if name=='FcConfigDestroy' else 'acquire')))
        for _ in range(4):
            scanner.refresh_directory(personal)
            assert library_faces(scanner.inventory())==initial
            preview=scanner.preview_config([source])
            scanner.destroy_config(preview)
            for name in ('FcConfigSetCurrent','FcConfigBuildFonts','FcConfigAppFontAddFile','FcDirCacheRead'):
                current=scanner.lib.FcConfigGetCurrent()
                with patch.object(scanner.lib,name,return_value=0):
                    fail(lambda:scanner.refresh_directory(personal),RuntimeError)
                assert scanner.lib.FcConfigGetCurrent()==current
                assert library_faces(scanner.inventory())==initial
        assert owned==released and sum(owned.values())==64,(owned,released)
    report['owned_config_references']=sum(owned.values())
    report['released_config_references']=sum(released.values())
    verify('balanced-ctypes-config-lifetimes')
    assert before==inventory(args.src)
    report['source_unchanged']=True
    dump()
