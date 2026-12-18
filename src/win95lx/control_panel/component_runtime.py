"""Cached, allowlisted optional Diagnostics capability; never queries dpkg.

Call load once at activation and refresh after an authoritative component update.
Refresh may read/import; factory lookup and creation never re-probe installation.
Before setup confirms migration, consumers retain their existing legacy route;
this module never imports the core viewer as an optional-component fallback.
"""
from dataclasses import dataclass, field
import importlib
import json
from pathlib import Path
from types import MappingProxyType

MANIFEST_PATH = Path('/usr/share/win95lx/components/diagnostics.json')
OPTIONAL_MODULE = 'win95lx_optional.diagnostics'
ENTRY_POINT = 'EventViewer'
CAPABILITY = MappingProxyType({
    'abi': 1,
    'component': 'components.diagnostics',
    'programme': 'diagnostics-event-viewer',
    'package': 'win95lx-event-viewer',
    'module': OPTIONAL_MODULE,
    'entry_point': ENTRY_POINT,
})
MAX_MANIFEST_BYTES = 16384


class ComponentUnavailable(RuntimeError):
    """The cached capability cannot currently supply an active viewer."""


@dataclass(frozen=True)
class DiagnosticsCapability:
    generation: str = ''
    status: str = 'unknown'
    installed: bool | None = None
    payload_complete: bool | None = None
    available: bool | None = None
    migration_complete: bool = False
    reason: str = 'Diagnostics installation has not been refreshed.'
    _factory: type | None = field(default=None, repr=False, compare=False)

    @property
    def legacy_allowed(self):
        """An absent new migration receipt must not disable the existing viewer."""
        return not self.migration_complete


def read_manifest(path):
    """Read bounded bytes at an explicit refresh boundary; never import payload."""
    with Path(path).open('rb') as stream:
        return stream.read(MAX_MANIFEST_BYTES + 1)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate manifest field.')
        result[key] = value
    return result


def validate_manifest(payload, expected=None):
    """Return the reviewed capability; an expected binding cannot widen the allowlist."""
    if not isinstance(payload, bytes) or len(payload) > MAX_MANIFEST_BYTES:
        raise ValueError('Invalid Diagnostics manifest size or encoding.')
    data = json.loads(payload.decode('utf-8'), object_pairs_hook=_unique_object)
    if (not isinstance(data, dict) or set(data) != set(CAPABILITY)
            or type(data.get('abi')) is not int or data['abi'] != 1
            or any(type(data.get(key)) is not str or data[key] != value
                   for key, value in CAPABILITY.items() if key != 'abi')):
        raise ValueError('Diagnostics manifest does not match the reviewed capability.')
    if expected is not None and expected != dict(CAPABILITY):
        raise ValueError('Diagnostics binding is not the reviewed capability.')
    return data


# Backward-compatible internal names; payload probes share the public validator.
_read_manifest = read_manifest
_manifest_valid = validate_manifest


class ComponentRuntime:
    def __init__(self, manifest_path=MANIFEST_PATH, *, reader=None, importer=None):
        self.manifest_path = Path(manifest_path)
        self._reader = reader or _read_manifest
        self._importer = importer or importlib.import_module
        self._snapshot = DiagnosticsCapability()
        self._loaded = False

    @property
    def snapshot(self):
        return self._snapshot

    def load(self, state, *, migration_complete=False):
        """Activate once. Changed input is adopted only by explicit refresh."""
        if not self._loaded:
            return self.refresh(state, migration_complete=migration_complete)
        return self._snapshot

    def refresh(self, state, *, migration_complete=False):
        """Compile one supplied authoritative state; no package subprocesses.

        state exposes status, installed, payload_complete, generation and reason,
        as supplied by the component service. No user checkbox preference is read.
        The caller must close/reopen affected consumers after package updates;
        Python module upgrades are not hot-reloaded into existing GTK instances.
        """
        if type(migration_complete) is not bool:
            raise ValueError('Migration completion must be authoritative boolean state.')
        status = getattr(state, 'status', 'unknown')
        installed = getattr(state, 'installed', None)
        payload_complete = getattr(state, 'payload_complete', None)
        generation = getattr(state, 'generation', '')
        reason = getattr(state, 'reason', '')
        if (status not in ('installed', 'absent', 'partial', 'unknown')
                or type(installed) not in (bool, type(None))
                or type(payload_complete) not in (bool, type(None))
                or not isinstance(generation, str) or not isinstance(reason, str)):
            status, installed, payload_complete = 'unknown', None, None
            generation, reason = '', 'The authoritative Diagnostics state is invalid.'
        available = None
        factory = None
        if status == 'absent' and installed is False and payload_complete is False:
            available = False
            reason = reason or 'Diagnostics tools are not installed. Install them in Windows Setup.'
        elif status == 'installed' and installed is True and payload_complete is True:
            try:
                _manifest_valid(self._reader(self.manifest_path))
                # Never trust an import target supplied by JSON.
                module = self._importer(OPTIONAL_MODULE)
                factory = getattr(module, ENTRY_POINT)
                if not isinstance(factory, type) or factory.__module__ != OPTIONAL_MODULE:
                    raise ValueError('The optional Diagnostics entry point is invalid.')
                available, reason = True, ''
            except Exception as error:
                factory, status = None, 'partial'
                reason = 'Diagnostics tools could not be loaded: ' + str(error)
        else:
            if status in ('installed', 'absent'):
                status = 'unknown' if installed is None or payload_complete is None else 'partial'
            reason = reason or 'Diagnostics installation is unknown or incomplete. Refresh or repair it in setup.'
        # One immutable assignment prevents a new state/old factory split.
        self._snapshot = DiagnosticsCapability(
            generation, status, installed, payload_complete, available,
            migration_complete, reason, factory)
        self._loaded = True
        return self._snapshot

    def factory(self):
        state = self._snapshot
        if state.legacy_allowed:
            raise ComponentUnavailable('Diagnostics migration is incomplete; retain the existing legacy viewer route.')
        if state.available is not True or state._factory is None:
            raise ComponentUnavailable(state.reason)
        return state._factory

    def create(self, *args, **kwargs):
        """Use only the compiled optional class; no inventory/manifest I/O."""
        return self.factory()(*args, **kwargs)
