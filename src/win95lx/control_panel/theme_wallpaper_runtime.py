"""Apply-only bridge from immutable theme sources to committed wallpaper art."""
from copy import deepcopy
import hashlib
from pathlib import Path
from win95lx.control_panel.theme_wallpaper_bake import prepare

CAPABILITIES = {
    'apply_time_size_conversion': True,
    'resize_without_apply_rebakes': False,
    'native_generic_jpeg_quantization': False,
    'theme_image_bpp_and_dither': None,
    'reason': ('ThemeImageBPP and Dither are retained. Newly generated sizes use '
               'functional GdkPixbuf scaling; original color-depth/dither realization '
               'is not qualified. Exact staged native images are used only for their '
               'named matching profile.'),
}


def for_shell(shell, config, catalogue):
    """Construct once; inspect screen dimensions only when Theme Apply calls it."""
    assets=Path(shell.assets)
    trusted={}
    for row in catalogue.values():
        wall=row.get('wallpaper',{})
        conversion=wall.get('conversion')
        native=wall.get('native_256')
        if conversion and native:
            source=(assets/wall['file']).resolve()
            trusted[(str(source),conversion['source_sha256'])]=(deepcopy(conversion),deepcopy(native))
    def apply(definition):
        conversion=definition.get('conversion')
        if not conversion or not conversion['master_stretch']:
            return Path(definition['file'])
        source=Path(definition['file']).resolve()
        if not source.is_file()or source.stat().st_size>64*1024*1024:
            raise ValueError('Unsupported wallpaper source size.')
        with source.open('rb')as stream:raw=stream.read(64*1024*1024+1)
        if len(raw)>64*1024*1024:raise ValueError('Unsupported wallpaper source size.')
        digest=hashlib.sha256(raw).hexdigest()
        if digest!=conversion['source_sha256']:
            raise ValueError('The original theme wallpaper has changed.')
        screen=shell.get_screen()
        size=(screen.get_width(),screen.get_height())
        palette=shell.display_preferences.palette
        record=trusted.get((str(source),digest))
        if record and record[0]==conversion:
            native=record[1]
            if (size==(800,600) and palette==1 and shell.display_preferences.dpi==96
                    and native.get('profile')=='plus-ie4-800x600-8bpp-qemu-vga6'
                    and (native.get('width'),native.get('height'))==size):
                path=(assets/native['file']).resolve()
                if not path.is_relative_to(assets.resolve())or not path.is_file():
                    raise ValueError('The native theme wallpaper is unavailable.')
                return path
        return prepare(source,size,Path(config)/'theme-wallpaper-cache',
                       recipe=conversion,palette_identity={'logical_palette':palette,
                       'profile':'functional-gdkpixbuf-not-native-qualified'})
    return apply
