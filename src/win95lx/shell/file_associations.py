"""Shared display associations for desktop, Explorer and common file dialogs."""
from pathlib import Path

def file_icon(name):
    suffix=Path(name).suffix.casefold()
    if suffix=='.deb':return 'setup-package'
    if suffix=='.rtf':return 'wordpad'
    if suffix in ('.txt','.conf','.log','.md'):return 152
    if suffix=='.ini':return 151
    return 1

def path_icon(path):
    path=Path(path)
    if path.is_dir():return 4,False
    if path.suffix.casefold()=='.desktop':
        from win95lx.explorer.namespace import resolve_shortcut
        try:
            link=resolve_shortcut(path)
            if link.kind=='namespace':
                return {'drive':9,'computer':'computer','control':36}.get(link.target,'cpl-'+link.target),True
            target=Path(link.target)
            return (4 if target.is_dir()else file_icon(target.name)),True
        except (OSError,ValueError,RuntimeError):return 1,True
    return file_icon(path.name),False

def icon_paths(assets,ident):
    assets=Path(assets)
    if ident==152:return (assets/'accessory-notepad.png',assets/'shell32-small-152.png',assets/'shell32-group-152.png')
    if ident==4:return (assets/'file-dialog-folder.png',assets/'shell32-small-4.png',assets/'shell32-group-4.png')
    if isinstance(ident,int):return (assets/f'shell32-small-{ident}.png',assets/f'shell32-group-{ident}.png')
    if ident=='computer':return (assets/'my-computer-16.png',assets/'my-computer-32.png')
    if ident=='wordpad':return (assets/'accessory-wordpad.png',assets/'accessory-wordpad-32.png')
    return (assets/f'{ident}-16.png',assets/f'{ident}-32.png')
