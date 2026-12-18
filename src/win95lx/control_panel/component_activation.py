"""Shell-owned Diagnostics activation. Only startup and explicit readback may probe files."""
import json
from pathlib import Path
import threading

from win95lx.control_panel.addremove_preferences import SetupError
from win95lx.control_panel.component_runtime import ComponentRuntime, ComponentUnavailable
from win95lx.control_panel.package_service import PackageClient, protected_json
from win95lx.control_panel.setup_components import ComponentState, InventoryReader, PILOT, Record, State

RECEIPT = Path('/etc/win95lx/components-adopted.json')
INVALID_RECEIPT = 'Windows Setup could not verify the Diagnostics registration. Repair Setup and restart the shell.'
UNKNOWN_STATE = 'Event Viewer installation could not be verified. Check Diagnostics tools in Windows Setup.'
RESTART = 'Event Viewer was updated. Restart the shell to load the new version.'
CHECK_SETUP = 'Windows Setup status could not be verified. Open Add/Remove Programs to refresh it.'
ACTIVE_SETUP = 'A software change is in progress. Open Add/Remove Programs to check its status.'


def _unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('Duplicate adoption field.')
    return result


def _adopted(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        # Only an initially absent receipt allows the pre-migration route.
        return False
    if info.st_size > 4096:
        raise ValueError('Invalid adoption receipt size.')
    data = protected_json(path, object_pairs_hook=_unique_fields)
    if isinstance(data, dict) and type(data.get('schema')) is int and data['schema'] == 2:
        from win95lx.control_panel.component_registry import parse_adoption, DIAGNOSTICS
        return DIAGNOSTICS.id in parse_adoption(json.dumps(data).encode())
    if (not isinstance(data, dict) or set(data) != {'schema', 'component', 'adopted'}
            or type(data['schema']) is not int or data['schema'] != 1
            or data['component'] != PILOT.component or data['adopted'] is not True):
        raise ValueError('Invalid adoption receipt.')
    return True


def _unknown(reason):
    return ComponentState('', State.UNKNOWN, (), reason)


def _startup_state(client, inventory):
    # A previous shell may have exited after Start, before its final readback.
    # Add/Remove owns observation and reconciliation; startup never starts a job.
    try:
        status = client.request(op='status')
    except (SetupError, OSError, ValueError, KeyError, TypeError, AttributeError):
        return _unknown(CHECK_SETUP)
    if (not isinstance(status, dict) or type(status.get('recovery_required')) is not bool
            or not isinstance(status.get('active'), list)):
        return _unknown(CHECK_SETUP)
    if status['active']:
        return _unknown(ACTIVE_SETUP)
    try:
        return inventory.read(PILOT)
    except (SetupError, OSError):
        return _unknown(UNKNOWN_STATE)


def _legacy_viewer(shell):
    from win95lx.apps.event_viewer import EventViewer
    return EventViewer(shell)


class ComponentActivation:
    """A single shell session owns the window table, launch gate and cached runtime."""

    def __init__(self, windows, *, receipt=RECEIPT, inventory=None, runtime=None, package_client=None):
        self._thread = threading.current_thread()
        self._windows = windows
        self._runtime = runtime or ComponentRuntime()
        self._loaded_version = None
        self._changing = False
        try:
            self._adopted = _adopted(Path(receipt))
        except (OSError, ValueError, RecursionError):
            self._adopted = None
        state = None
        if self._adopted is True:
            state = _startup_state(package_client or PackageClient(), inventory or InventoryReader())
        self._refresh(state, initial=True)

    def _check_thread(self):
        if threading.current_thread() is not self._thread:
            raise RuntimeError('Component activation belongs to the shell thread.')

    def _refresh(self, state, *, initial=False):
        version = None
        if self._adopted is None:
            state = _unknown(INVALID_RECEIPT)
        elif (self._adopted is False or not isinstance(state, ComponentState)
              or not isinstance(state.state, State) or not isinstance(state.records, tuple)
              or any(not isinstance(row, Record) or not isinstance(row.package, str)
                     or not isinstance(row.version, str) for row in state.records)):
            state = _unknown(UNKNOWN_STATE)
        elif state.state == State.INSTALLED:
            versions = [row.version for row in state.records
                        if row.package.split(':')[0] in PILOT.packages and row.status == 'installed']
            if len(versions) != 1 or not versions[0]:
                state = _unknown(UNKNOWN_STATE)
            else:
                version = versions[0]
                # import_module may still hold the previously loaded Python class.
                if self._loaded_version is not None and version != self._loaded_version:
                    state = _unknown(RESTART)
        publish = self._runtime.load if initial else self._runtime.refresh
        snapshot = publish(state, migration_complete=self._adopted is not False)
        if snapshot.available is True:
            self._loaded_version = version
        return snapshot

    @property
    def reason(self):
        """An empty reason enables a launch. Safe during paint and input."""
        if self._changing:
            return 'Windows Setup is changing Diagnostics tools. Wait until it finishes.'
        state = self._runtime.snapshot
        if self._adopted is False or state.available is True:
            return ''
        return state.reason or UNKNOWN_STATE

    def create_viewer(self, shell):
        self._check_thread()
        if self.reason:
            raise ComponentUnavailable(self.reason)
        if self._adopted is False:
            return _legacy_viewer(shell)
        return self._runtime.create(shell)

    def can_prepare_components(self, install):
        self._check_thread()
        if type(install) is not bool:
            return 'Choose whether to install or remove Diagnostics tools.'
        if self._adopted is None:
            return INVALID_RECEIPT
        if self._adopted is False:
            return 'Complete Windows Setup registration and restart the shell before changing Diagnostics tools.'
        if self._changing:
            return self.reason
        if not install and self._windows.get('eventvwr') is not None:
            return 'Close Event Viewer before removing Diagnostics tools.'
        return ''

    def _redraw_system(self):
        window = self._windows.get('system')
        if window is not None:
            if self.reason and window.focus_action == ('diagnostics',):
                window.focus_action = ('ok',)
            window.area.queue_draw()

    def prepare_component_change(self, install):
        # Recheck after the confirmation dialog's nested GTK loop.
        reason = self.can_prepare_components(install)
        if reason:
            raise ComponentUnavailable(reason)
        self._changing = True
        self._redraw_system()

    def components_changed(self, state):
        self._check_thread()
        snapshot = self._refresh(state)
        self._changing = False
        self._redraw_system()
        return snapshot


def bootstrap(shell, **options):
    """Construct once during Shell initialization, before accepting launch requests."""
    return ComponentActivation(shell.accessory_windows, **options)
