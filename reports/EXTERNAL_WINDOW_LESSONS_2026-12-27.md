# External-window handoff integration

Passed:9 new lifecycle receipt regressions,191 combined unit/regression checks,
0 failures/errors/skips. Private receipts: window-lifecycle-20261227/unit-v1/ and
all-v1/. Both modified skills pass skill-creator quick_validate. Snapshot helper
CLI/compile and actual kernel process-identity/missing-process checks pass.

Delivered: tracked apps/focus skill copies plus updated discoverable personal
skills, docs/EXTERNAL_WINDOW_ACCEPTANCE.md, a read-only explicit-display snapshot
helper, transition receipt validator and a lifecycle scoped suite. Independent
read-only agent review identified modal focus ancestry, stale XIDs, teardown and
resource bounds; these are included in the shared acceptance matrix. The source
handoff is InternetExplorerUI/docs/minimize-taskbar-regression.md; that project's
DEB37 evidence was read, not independently rerun here.

The observer uses its own X connection with finally-close, never selects or
drains events, and sends no mapping/activation/restack commands. It saves root
stack/focus and bounded xprop/xwininfo output plus process identity. Snapshot
observations are non-atomic; task membership and actual input require an actor.
Its live X11 capture has not been tested in this increment. Existing QA x11-utils
and libX11 are prerequisites, not new app runtime dependencies.

Failed acceptance conditions are covered by synthetic regressions: a mapped
minimized client, missing task, replaced process/client, wrong restore geometry,
maximize/content/focus loss, handler-only input, mismatched WM environment and a
missing stage. These are validator tests, not proof that generic app management
works. Covered-window activation, modal/multiwindow input, Alt+Tab, context/arrange
behavior and idle performance remain separate live gates. No generic product
window-management policy was added or accepted.

Main VM, browser candidate, installed package and running processes were not
changed. No restarts or live capture took place concurrently with browser work.
No evidence inheritance across browser versions, Windows profiles or managed and
genuine no-WM sessions was recorded. The feature ledger retains no accepted
generic profile. Browser chat continues to own its controlled main deployment.

## Follow-up: keyring / Internet applet coupling

Added the browser-reported GCR grab vs visible/X-focus mismatch and stale
map-presentation timestamp to the shared focus skill and acceptance matrix.
Require coupled prompt-first/applet-first, actual harmless input recipient,
Cancel/repeat/newer-peer and pending-tab tests without credential logging or
weakened grabs. Browser chat reports strict no-WM passes; not rerun here. The
saved runtime191 audit still describes its earlier pending state. Runtime193
xfwm proxy eligibility remains under test; no managed acceptance is claimed.
Documentation-only follow-up; no shell, applet, helper, browser or desktop runtime
changes and no new live/visual/performance test claims.
