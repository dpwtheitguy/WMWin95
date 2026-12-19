# Caption ownership and task-click delivery

Test VM release509d60525fa74342 contains the frozen R2 source166:
`b9c9c2cd118cab8bad8a6ccc5b94883a94fa091c7ed51d55424501cf827e8db0`.
Only shell/app.py and new shell/canvas_activation.py differ from the prior
accepted Colors source. No new package, service or asset is required.

Canvas titles/borders and task buttons now use actual X11 focus ownership while
preserving the selected internal window. Menus retain the correct owner; GTK
accessories and skip-taskbar Properties sheets deactivate the canvas. Returning
to its task button activates the window rather than minimizing it incorrectly.
Focus is sampled once per paint; only explicit user task activation focuses a
window. No focus polling, forced focus from drawing, WM replacement or surface
migration was introduced.

An extra guest check caught a v1 regression: rapid second clicks produced both a
normal GDK press and an extra double-press notification, toggling the action
again. R2 ignores duplicate double/triple notifications for task actions and
uses actual visibility/focus plus synchronized explicit restore for native GTK
tasks. The failing v1 traces and guest screenshots remain preserved. The v1
checkpoint is limited evidence and is superseded by R2, not a final acceptance.

## Verification

Private `private/canvas-activation-r2-20261219/` preserves the frozen source,
receipts, failures, physical tests, deployment and actual guest readback:

-20 physical task burst cases,24 focus cases,8 Start regressions,18 exact native
 caption regions and12 units pass. Both800x600 and1280x720 use exact2817 delivered
 assets, fresh bytecode prefixes, asserted imported source, fatal GTK callbacks
 and unchanged source/asset inventories.
- Actual non-admin guest QMP input verifies Themes/canvas focus changes,
 skip-taskbar Properties and return without minimization. A rapid internal task
 pair111ms apart now restores correctly. A native Notepad task pair also returns
 the visible native app. `guest-focus-proof.json` and `guest-burst-proof.json`
 retain pixels, hashes and actions. One unobserved immediate context-menu attempt
 was held and repeated after observing its menu; a proposed Notepad sample point
 hit its icon and was corrected to the clear caption background.
- `guest/source-verified.json`: all166 installed source hashes and0644 modes match.
 `guest/state-verified.json`: all2817 asset bytes and original14 preference files
 remain unchanged after the tests. Raw candidate group-write modes were
 normalized by setup; content equality is separate from raw mode equality.
- Working checkpoint `canvas-focus-r2-validated-20261219` verified after cleanup.

The reusable dev/check_canvas_activation.py accepts source/assets and optional
manifests, redirects every child to isolated bytecode lookup and fails on input,
callback, import or inventory discrepancies. Its --task-clicks mode exercises
rapid double/triple notifications and native/internal restore paths.

Broader DPI, foreign-child/grouped modal ownership and all popup families remain
unaccepted. This does not accept Desktop Themes preview/body changes, all applet
behavior or general arbitrary-X11-window management.
