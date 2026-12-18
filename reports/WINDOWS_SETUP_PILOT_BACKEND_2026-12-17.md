# Windows Setup Diagnostics pilot backend — 17 December 2026

Status: source backend and isolated contract tests implemented; NOT guest-delivered or applet/native-visual accepted. No APT transactions, VM writes, service installations, or host networking changes were performed by this work.

## Package ownership and binding

The single writable component is `components.diagnostics`, displayed as **Event Viewer** in the new **Diagnostics tools** group (`diagnostics`). It maps to programme `diagnostics-event-viewer` and package `win95lx-event-viewer`. The package owns the optional Python UI `win95lx_optional.diagnostics:EventViewer` and protected ABI1 manifest `/usr/share/win95lx/components/diagnostics.json`. Core logging, log reader service, rotated logs and event data remain outside that package. Root's separately built package is the installation artifact; this backend does not manufacture installed state or save a preference as a substitute for installation.

`src/win95lx/control_panel/setup_components.py` adds the typed binding, payload probe, authoritative inventory snapshot, transaction controller and `DiagnosticsBackend` adapter. Existing other components remain explicitly read-only/unknown. Install/Uninstall retains its own PackageClient capability; diagnostics writability does not authorize arbitrary programme removal.

## State and UI contract

One validated full dpkg-query snapshot supplies the component, all registered programme versions, and inventory generation. `ComponentState` exposes `status`, `installed`, `payload_complete`, `generation`, `reason`, and all validated records. Absent means package and payload are absent; installed requires package/payload agreement. Transitional package states, orphan payloads and mismatches are partial/unknown, never unchecked success. Protected manifest validation verifies the exact binding and file structure; it does not claim executable/runtime acceptance.

Details editing stages immutable SetupSnapshot values locally. Cancel issues no plan or Start. Parent Apply first calls `prepare()` to obtain the actual package plan for native confirmation. Only confirmed `apply()` starts it. Stale inventory or changed payload rejects confirmation. Returned success is actual post-operation inventory. Failures and cancellation carry `error.observed`; unreadable readback clears cached component state rather than retaining previous success. UI integration and runtime capability publication are owned separately.

APT operations are explicitly non-atomic. No reverse transaction or old preference restoration is promised after partial failure. Cancellation is requested once; installation is allowed to finish if dpkg is already committing. Immediate terminal cancellation responses are consumed directly, avoiding a second poll of a cleared job. Lost Start replies become indeterminate; Start is never retried automatically. Read-only status and token lookup rejoin known work. Reload cannot reenable an unresolved choice merely because no active job is currently listed. Recovery-required state remains read-only. Another active operation is observed without claiming ownership or cancellation rights.

## Verification

Final source SHA256: `736f3d0010a4b728646ca253de352113c937440b8a347cca1c13ff59d9feec2d`.

`tests/test_setup_components.py` and `tests/test_setup_components_engine.py`: **49 passed**; combined backend/runtime/local regression **88 passed**, receipt `private/windows-setup-pilot-20261217/review-after.log`. Tests cover inventory/payload combinations, authoritative generations, staged parent/Details Cancel, review and stale confirmation, service absence, lost replies/lookup, readonly reopening, recovery, immediate terminal cancellation, install/remove readback, failed/partial states, unreadable observation and no automatic rollback. Engine tests use the actual PackageEngine dispatch with mocked subprocess results and temporary journals; they execute no apt commands. The terminal-cancel defect's before-failure receipt is `private/windows-setup-pilot-20261217/terminal-cancel-before.log`.

## Required acceptance work

- Integrate and validate native Windows Setup main/Details/confirmation/progress/error controls, keyboard/pointer focus and owner destruction at matched resolutions and reference profiles.
- Exercise real guest install, reopen, remove, reinstall, cancellation and controlled failure through the protected desktop service; verify normal user authentication and source/cache setup.
- Verify optional runtime factory/cache migration and Run/System routes, including missing/invalid payload and destroyed applet completion.
- Prove core log files, service and retained event data survive actual removal; the package's ownership boundary alone is not that behavioral proof.
- Record real package versions/resolver output and setup dependency manifest through the parent-owned installer work. Package source preparation belongs to setup, not a click handler.

This is one optional feature pilot, not completion of Windows Setup or Add/Remove Programs. No RTM/OSR1/classic/IE4/Plus visual acceptance is inherited from backend tests.

## Independent review corrections

Preparation inventory failure now raises an observed-state transaction error with `observed=None` and clears stale state. Empty resolver changes cannot confirm a changed installed-state checkbox. Inventory is reobserved after service status; if a completing job changed the snapshot, a bounded further observation is required, and continuing changes disable editing. The three targeted cases failed against the sealed earlier candidate (two failures, one error), receipt `boundary-before-targeted.log` under the private pilot directory.

PayloadProbe and runtime now share bounded `read_manifest` / strict `validate_manifest`: boolean/float ABI values, duplicate keys and oversized input are rejected equally. Before receipt `manifest-before.log` records all four malformed inputs accepted by the old probe; the new regression passes. These are source corrections, not new guest acceptance.

Local Setup now reserves the optional package (including architecture-qualified names) before resolving direct install/reinstall, registering a removal, or accepting dependency changes. Native error directs the user to Windows Setup. Four new boundary tests failed against the sealed old source; 24 boundary/migration plus existing local installer tests now pass with mocked package operations. The package-service reservation constant is shared with root's independent registered-programme checks. Local plan/remove/start admission and execution-finalization locking use the shared engine guards; ordinary and boundary source tests pass.

Lost-response publication correction: active/indeterminate/observing phases publish `component_state=None`, and transaction errors carry `observed=None` until ownership/status is reconciled. `resume_pending(cancel=None)` performs lookup and polling without another Start; it observes foreign jobs without cancellation and outlives applet widget teardown in the separately integrated UI worker. Tests cover delayed removal after a lost Start reply, reopening during another job, persistent lookup failure, and immediate terminal cancellation winning over an expired observation deadline. A file disappearing during payload inspection is unknown rather than falsely absent. Backend source is frozen above. Local installer source SHA256 is `2e3cbe0430e75ed94c8b0fdd67e5557e98acdf94ec5afa7560b2d7804de77bb7`; its full execution, including terminal journal record and staged-file cleanup, remains within the shared execution guard. Root owns the independent threaded finalization masking gate.
