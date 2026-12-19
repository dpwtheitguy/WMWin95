"""A bounded, non-recursive view of local Add Fonts sources."""
from dataclasses import dataclass
from pathlib import Path
from collections import Counter
import os
from win95lx.control_panel.font_catalog import EXTENSIONS,MAX_FONT_BYTES

@dataclass(frozen=True)
class Drive:
    letter:str
    root:Path
    kind:str='fixed'
    label:str=''
    @property
    def title(self):return f'{self.letter}: {self.label}'.rstrip()

@dataclass(frozen=True)
class Folder:
    label:str
    path:Path
    level:int
    kind:str

@dataclass(frozen=True)
class Source:
    label:str
    path:Path
    identity:tuple

@dataclass(frozen=True)
class Listing:
    directory:Path
    path_label:str
    folders:tuple
    current:int
    sources:tuple
    errors:tuple

def identity(path):
    info=path.lstat()
    return info.st_dev,info.st_ino,info.st_mtime_ns,info.st_size

def checked_path(drive,path):
    path=Path(path)
    if path.resolve(strict=True)!=path or not path.is_relative_to(drive.root):
        raise PermissionError('The folder is no longer on this drive.')
    return path

def scan(drive,directory,scanner,cancelled=lambda:False):
    directory=checked_path(drive,directory)
    parts=directory.relative_to(drive.root).parts
    folders=[];path=drive.root;name=drive.letter+':\\'
    for level,label in enumerate((name,*parts)):
        if level:path=path/label
        folders.append(Folder(label,path,level,'current' if path==directory else 'open'))
    current=len(parts)
    subfolders=[];paths=[];errors=[]
    with os.scandir(directory) as entries:
        for index,entry in enumerate(entries):
            if cancelled():return None
            if index>=32768:raise ValueError('This folder is too large. Choose a smaller folder.')
            if entry.name.startswith('.') or entry.is_symlink():continue
            if entry.is_dir(follow_symlinks=False):
                subfolders.append(Folder(entry.name,Path(entry.path),current+1,'closed'))
            elif Path(entry.name).suffix.casefold() in EXTENSIONS and entry.is_file(follow_symlinks=False):
                paths.append(Path(entry.path))
                if len(paths)>4096:raise ValueError('This folder contains too many font files. Choose a smaller folder.')
    folders.extend(sorted(subfolders,key=lambda f:(f.label.casefold(),f.label)))
    sources=[]
    for path in sorted(paths):
        if cancelled():return None
        try:
            checked_path(drive,path)
            stamp=identity(path)
            if stamp[3]>MAX_FONT_BYTES:raise ValueError('This font is too large.')
            faces=scanner.query(path)
            if identity(path)!=stamp:raise ValueError('This file changed during the scan.')
            face=faces[0]
            kind='OpenType' if path.suffix.casefold() in ('.otf','.otc') else face.format
            if len(faces)>1:kind+=f', {len(faces)} faces'
            sources.append(Source(f'{face.label} ({kind})',path,stamp))
        except (ValueError,OSError) as error:
            errors.append((path.name,str(error) if isinstance(error,ValueError) else 'This file could not be read.'))
    counts=Counter(s.label.casefold() for s in sources)
    rows=[Source(s.label+' - '+s.path.name,s.path,s.identity) if counts[s.label.casefold()]>1 else s for s in sources]
    return Listing(directory,name+'\\'.join(parts),tuple(folders),current,
                   tuple(sorted(rows,key=lambda row:row.label.casefold())),tuple(errors))

def install_source(catalog,drive,source,copy):
    path=checked_path(drive,source.path)
    if identity(path)!=source.identity:
        raise ValueError('This file changed after the scan. Refresh the list before trying again.')
    return catalog.install(path,copy=copy)
