# Desktop background context menu — 17 December 2026

**Release held.** A private three-file candidate reproduces the complete idle parent popup exactly, but GTK replay still fails for a visible foreign X11 window. No shared shell files were changed by this task, no development VM was deployed or controlled, and no claim of complete context-menu functionality is made.

## Baseline and original evidence

Baseline: `private/small-wins-2-20261217/guest-final-src` (installed a842 source supplied by root). Candidate: `private/desktop-context-parity-20261217/src`. Full-tree audit `scope-final.json` permits exactly `win95lx/shell/app.py`, `desktop_context.py`, and `desktop_commands.py`; all other files, assets and native modules match the baseline.

Original prepared references are three configurations of Windows 95 OSR2.5, not RTM/OSR1 acceptance. Each captured menu reports 800×600, 8-bit/256 colors and 96dpi. Classic and IE4 use logical-primary-left; Plus has swapped buttons, which the native probe honors. Default menu colors/fonts are the same in these captures; no Plus theme-specific profile is inferred.

Valid inventories, screenshots and capture receipts are under `classic-new-pointer`, `ie4-new-pointer`, and `plus-new-pointer` in the private task directory. All three pre-capture snapshots were restored; each framebuffer comparison is zero pixels and original floppy absence is restored. The first `plus` capture is withdrawn: a pre-existing modal prevented the desktop menu. Its empty inventory and contaminated image remain preserved. Subsequent valid captures temporarily hid ordinary native windows inside the snapshot and restored them afterward; no settings or files were changed permanently.

Native menu inventory:

- Classic: Arrange Icons submenu, Line up Icons, separator, Paste, Paste Shortcut, separator, New submenu, separator, Properties. Parent 118×135.
- IE4 and default Plus: Active Desktop submenu, separator, Arrange Icons submenu, Line Up Icons, separator, Refresh, separator, Paste, Paste Shortcut, separator, New submenu, separator, Properties. Parent 121×187.
- Arrange Icons: by Name, by Type, by Size, by Date, separator, Auto Arrange.
- Active Desktop: View As Web Page, Customize my Desktop, Update Now.
- Installed native New entries: Folder, Shortcut, separator, Wave Sound, Text Document, WordPad Document, Bitmap Image. Their availability depends on native associations; these are not a universal registry-independent list.

Native timing/edge probes are under `classic-timing-edge` and `ie4-timing-edge`. Held secondary-down does **not** open a menu; release opens it. At pointer (795,565), classic popup is (677,465,118,135), IE4 is (674,413,121,187). These native popups clamp to the full 600px display and overlap the taskbar; introducing a workarea exclusion here would be inaccurate. Both timing probes were restored with zero framebuffer differences.

GetMenuItemRect returned unreliable data in the Win95 probe environment; those row rectangles are not acceptance evidence. Row geometry was measured from the actual bitmap: 17px commands, 9px separators, 3px frame inset and 24px text origin. Later inventories zero the unsupported rectangle fields explicitly.

## Private implementation and checks

The new row model draws live glyphs and state from the existing shared Painter/font, not screenshot artwork. GTK retains sole native label children for navigation and input ownership. Measured row height overrides and parent-owned 3px padding keep actual hitboxes aligned with the frame. This fixed a discovered prototype defect where a frame pixel was part of the first item hitbox and selected Active Desktop on opening. Frame corner ownership and disabled text emboss match the original.

`tools/compare.py` configurations/results are under `comparisons/`. With no masks:

- Classic complete idle parent: zero differing pixels, 118×135.
- IE4 complete idle parent: zero differing pixels, 121×187.
- Plus complete idle parent: zero differing pixels, 121×187.
- Actual private Shell parent at 800×600 and 1280×720: zero differing pixels against the same original IE4 96dpi parent region. This is a pixel-size check at a larger host viewport, not an original 1280-mode reference capture.

Before capture: `shell-before-800-2/open.png`. After captures: `shell-final-800/open.png` and `shell-final-1280/open.png`. Physical XTest fixtures run only on an owned Xvfb and assert no popup on held-secondary-down, popup on release, Escape dismissal, native edge coordinates and owner-destruction dismissal. Receipts: the two `shell-final-*/input.json` files.

Eight isolated command tests pass (`commands-tests.log`): batch sort persistence including disappearing metadata, line-up collision avoidance, Auto Arrange persistence/reload, real text/RTF creation without overwriting, shared Properties/Refresh/Folder routes, clipboard enablement, actual copy/cut/shortcut filesystem effects and failed-copy cut-buffer preservation. These are functional source tests, not native sort-order or physical command acceptance.

## Blocking input result

`host-outside-before`: raw GtkMenu dismisses on the first outside click, but the target GTK button receives zero clicks. Connecting the existing `apps.popup_events.dismiss_and_replay` fixes the same-process GTK target: `host-outside-after` reports exactly one click and a closed menu.

However, `external-boundary-3` proves the remaining failure. XQueryPointer confirms the pointer is over the separately created, raised foreign X11 window (actual child window ID equals the target). One physical press/release dismisses the menu, but the target receives zero ButtonPress and zero ButtonRelease events. Direct GTK replay is not a server-wide replay guarantee. This is a release blocker, preserved rather than hidden by the passing same-process case. No synthetic XTest events are used by the implementation; XTest is the test driver only. Root requested freezing this useful candidate instead of an architectural replay redesign tonight.

## Explicit remaining gaps

- Foreign X11 outside-click delivery; held outside drags, new-popup reentrancy and all-client owner teardown need a server-supported replay host and new physical gates before release.
- Full submenu pixel comparisons, native selected/checked states, keyboard traversal and every pointer tolerance are not accepted. Parent-popup equality does not accept their submenus.
- Active Desktop HTML rendering, subscribed refresh and Web customization are disabled with specific accessible reasons; F1 opens a native-styled capability explanation.
- Desktop New Shortcut remains disabled: baseline wizard/model only support Programs destinations. Reusing it would misplace shortcuts. Later unreleased destination work must be integrated separately.
- Wave Sound and Bitmap creation remain disabled, with concrete software reasons. Valid templates can be added without writing their editor apps, but opening associations still need a plan.
- Native WordPad Document is a `.doc` ShellNew template (`private/cabsets/windows95/shell.inf`, line595, `winword.doc`). The implemented valid RTF is honestly labeled **Rich Text Document**; the submenu therefore has a documented variant difference.
- New Folder uses the existing name dialog; native inline rename and template icon fidelity remain unfinished.
- Auto Arrange/sort/grid algorithms have functional tests, but native sort priorities and drag interaction still need independent comparison. No performance improvement is claimed without a controlled baseline measurement.

Candidate sources are frozen for review only. Root owns integration, feature-ledger/acceptance updates and any later guest delivery.
