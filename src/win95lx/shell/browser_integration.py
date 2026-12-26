"""Optional, package-owned Retro Explorer registration for the Win95LX shell.

The browser owns its adapter and desktop file. Updating/removing that package
changes the advertised entries without touching user shortcut documents.
"""
import importlib.util
import sys
from pathlib import Path

FOLDER_ID = 'installed-browser:retro-explorer'
_ADAPTER = Path('/opt/retro-explorer/integration/win95lx_browser_integration.py')
_cached = None
_stamp = None


def _adapter():
    global _cached, _stamp
    try:
        stat = _ADAPTER.stat()
    except OSError:
        _cached = _stamp = None
        return None
    stamp = (stat.st_dev, stat.st_ino, stat.st_mtime_ns, stat.st_size)
    if stamp != _stamp:
        name = '_win95lx_packaged_retro_explorer'
        spec = importlib.util.spec_from_file_location(name, _ADAPTER)
        if spec is None or spec.loader is None:
            return None
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        try:
            spec.loader.exec_module(module)
        except (OSError, ValueError, ImportError, SyntaxError):
            sys.modules.pop(name, None)
            _cached = _stamp = None
            return None
        _cached, _stamp = module, stamp
    return _cached


def browser_registration():
    module = _adapter()
    return module.browser_registration() if module else None


def resolve_browser_command(value):
    module = _adapter()
    return module.resolve_browser_command(value) if module else None


def menu_entries(folder, document=None):
    module = _adapter()
    return module.menu_entries(folder, document=document) if module else ()
