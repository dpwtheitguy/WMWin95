# Explorer development and reuse plan — 26 November 2026

This is an implementation audit and development plan, not acceptance of a complete Explorer. Control Panel work remains the primary task. We retained the current shell/window manager and did not fork Thunar, install another desktop, or change shared shell code. The machine-readable companion is `config/explorer-feature-matrix.json`: 52 feature observations and 25 reuse candidates, with status meanings and source paths.

## Decision after searching existing projects

Existing work is substantial. It would be wrong to say nobody has built this. Some projects provide native file-manager semantics, some provide classic appearance, and others implement Windows-compatible shell APIs. None was built or runtime-tested in this research pass; none is accepted here as a complete, pixel-identical Windows 95 Explorer replacement.

Recommended next investigation: use **GIO asynchronous filesystem/volume/monitor operations behind our existing controls**, and separately build a disposable evaluation of **Linux-explorer** before deciding whether to adapt backend code. Keep our historical UI contract independent of backend choice. Compare XFE and libfm for hard filesystem cases. Reusing their complete windows would require appearance and interaction work; replacing the desktop would be a separate architectural decision.

| Candidate | Verified scope and fit | Decision |
|---|---|---|
| [Linux-explorer](https://github.com/JackTulli/Linux-explorer) | Native C/Xlib Windows 2000 desktop, Explorer and applets; MIT code. Inspected actual Explorer/file-operation source. Tree expansion scans synchronously and caps a directory at 512 names. Own toolkit/WM differs from ours. | Isolated build evaluation; selective adaptation after tests. Microsoft artwork licensing remains separate. |
| [xclass applications](https://xclass.sourceforge.net/applications.html) | Historical native Win95/98-style C++ Xlib widgets plus Explorer application. Upstream warns applications can be unfinished. Toolkit LGPL stated; Explorer archive/license not inspected. | Valuable historical comparison; verify app license and behavior first. |
| [XFE](https://sourceforge.net/projects/xfe/) | Native Explorer/Commander file manager: tree, file panes, search, remote access. Project lists GPL2. | Evaluate operation behavior and responsiveness; not established pixel-identical. |
| [libfm](https://github.com/lxde/libfm), [libfm-qt](https://github.com/lxqt/libfm-qt), [PCManFM-Qt](https://github.com/lxqt/pcmanfm-qt) | Actual file-manager/library infrastructure. libfm COPYING is GPL2; libfm-qt LGPL2.1+ with component exceptions. Qt changes toolkit dependencies. | Backend feasibility spike with license/interface review. |
| [GIO](https://gnome.pages.gitlab.gnome.org/gtk/gio/overview.html) | GObject filesystem, mounts, monitors, asynchronous I/O and cancellation infrastructure. Fits existing GTK ecosystem. | First backend spike; native dialogs and operation semantics remain ours. |
| [QFileSystemModel](https://doc.qt.io/qt-6/qfilesystemmodel.html), [QtFM](https://github.com/rodlie/qtfm) | Qt model/file-manager alternatives; Qt model populates in a worker. QtFM repository verified but source/license not audited. | Alternative model reference, not immediate GTK integration. |
| [ReactOS Explorer](https://github.com/reactos/reactos/tree/master/base/shell/explorer), [Wine Explorer](https://github.com/wine-mirror/wine/tree/master/programs/explorer) | Free reimplementations using Win32 shell services. ReactOS Explorer also depends on browseui/shell32 components; Wine has /e,/root,/select parsing. | Behavior/architecture reference; not native Linux drop-ins. GPL/LGPL obligations apply to copied code. |
| [Chicago95](https://github.com/grassmunk/Chicago95), [SE98 theme](https://github.com/nestoris/se98-wm-theme), [Win98SE icons](https://github.com/nestoris/Win98SE) | GTK/window themes, icons and theme importing. Component licenses and artwork provenance differ. | Reuse fallback styling where appropriate; no Explorer semantic implementation supplied. |
| [IceWM](https://github.com/ice-wm/icewm), [FVWM95](https://fvwm95.sourceforge.net/) | Window managers/taskbars; FVWM95 companion Explorer is separate. | Reference only; current scope excludes replacing WM. |
| [Bevel95](https://github.com/madkmedia/Bevel95) | Rust classic shell targeting Windows 11/MSVC, GPL3-or-later own code. | Relevant visual methods; no verified Linux port here. |
| [Microsoft WinFile](https://github.com/microsoft/winfile) | Legitimate MIT historical File Manager source, Win32 target, archived March 2025. It is not Explorer source. | Historical algorithms/reference; porting requires work. |
| [98.css](https://github.com/jdan/98.css), [React95](https://github.com/React95/React95), [daedalOS](https://github.com/DustinBrett/daedalOS) | MIT web controls or browser desktop/VFS. | Design/reference only; browser architecture does not provide our native Linux integration. |
| [wieslawsoltes/Win95](https://github.com/wieslawsoltes/Win95) | Browser desktop/VFS; explicit code license not found in inspected root files. Font license is separate. | Reference only until grant verified. |
| [felixrieseberg/windows95](https://github.com/felixrieseberg/windows95) | Electron/v86 actual guest appliance. | Reference appliance, not a Linux Explorer implementation; guest licensing remains separate. |

Research date: 2026-11-26. Eighteen Git repository HEADs are recorded in `private/research/explorer-plan/repo-pins.json`; raw README/license/source downloads have hashes in `upstream-fetch.json` and `source-fetch.json`. Activity metadata is in `repos-initial.json` and `repos-second.json`. Activity is not proof of correctness. Text fetched from moving default branches is hashed separately; it must not be assumed to match a later HEAD without verifying. No leaked Microsoft source is needed or used.

## Audit: substantial implementation to retain

`src/win95lx/explorer/` already has namespaces, capability-driven File/Edit commands, clipboard, copy/move, same-folder copy names, trash, safe shortcuts, descriptions and browsing preferences. `shell/app.py`, `computer_view.py` and `model.py` supply folder windows and navigation. Preserve these instead of starting over.

There are real gaps: Run Explorer opens My Computer and cannot parse shell arguments; Programs lacks the distinct Windows Explorer entry; Explore currently opens an ordinary folder. There is no rendered folder tree, Small Icons/List/Details layout, operation Undo journal, complete Folder Options/File Types, complete drive/network inventory, full property sheets, or accepted asynchronous operation/progress/cancellation pipeline. Several toolbar operation buttons have drawing/hit regions without complete command dispatch. Existing per-window state/history is newer than some older reports; audit current code rather than treating old report blockers as current facts.

File shortcuts are safe `.desktop` Type=Link records with namespace/path metadata and target icons plus overlay. They are not symlinks and are not binary `.lnk` compatibility. Existing copy/move primitives protect against replacement races, but cross-filesystem moves, metadata, collisions and native naming rules still need a broader contract. Existing tests prove selected behaviors, not full Explorer fidelity.

## Historical baseline and native evidence

Original private media `private/cabsets/windows95/setupc.inf` creates **Windows Explorer at Programs root**, using `Explorer.exe /n,/e,%30%`. `shell.inf` defines separate Folder Open and Explore verbs. Original `tips.txt` documents Explorer switches, multiple selection and keyboard/drag modifiers. The [archived Microsoft command-line article](https://jeffpar.github.io/kbarchive/kb/130/Q130510/) corroborates `/e`, `/root`, `/select` behavior. These do not justify executing arbitrary shell text.

Captured the visible OSR2.5+IE4 reference at **800×600**, launched `explorer /n,/e,c:\windows`, probed File/Edit/View/Tools and restored our own checkpoint `before-explorer-plan-20261126`. Hashes, launch recipe and checkpoint are in `private/screenshots/explorer-plan-20261126/capture.json`.

![Original IE4 Explorer](/home/dwilson/Documents/Windows95/private/screenshots/explorer-plan-20261126/ie4-explorer-windows.png)

Observed: caption “Exploring - Windows”; All Folders tree with close button/splitter, connectors, small icons and scrollbars; right pane initially List with column flow; address C:\WINDOWS; menus File/Edit/View/Go/Favorites/Tools/Help. View includes Explorer Bar, as Web Page, four view modes, Customize this Folder, Arrange/Line Up, Refresh and Folder Options. Tools has Find in this captured configuration. The tree was scrolled: do not mistake the top visible folder for a `/root` boundary. No pixel-difference acceptance is claimed against our unimplemented tree.

Classic reference was owned by the Fonts worker. Classic/Plus native Explorer captures remain required; do not project IE4 menus onto classic. Windows 98 may fill later research gaps but must not silently become our Windows 95 baseline. Plus theme components do not imply IE4 Desktop Update, Folder Web View or Active Desktop.

## Modular profile contract (proposed, not runtime-integrated)

Store independently: `os_release`, `shell_generation`, `folder_web_view`, `active_desktop`, enabled `plus_components`, browsing preference and font/DPI metrics. OS edition alone must not pick shell menus. Web View and Active Desktop require Desktop Update capability but can be independently disabled. Plus themes, pointers and large-icon preference remain independent components.

Provide explicit presets Classic 95, Classic+Plus, IE4 with classic desktop, IE4 Active Desktop, and IE4+Plus. Each preset references a captured, named baseline; do not claim RTM accepted without an operating reference. Preserve existing browsing preferences when introducing a versioned settings schema; validate values, apply defaults only to missing fields, atomically persist and retain unknown keys for forward compatibility. Migration needs idempotence and restart tests. This is a proposed contract, not a user-visible toggle added in this pass.

Explorer launch is a typed request: new-window, explore/tree mode, root namespace and selected item. Parse quoted paths and recognized switches without shell evaluation. Distinguish My Computer Open, folder Open, Explore, Win+E and Programs Explorer. `/root` confines navigation; `/select` reveals and selects the target; malformed, inaccessible and missing targets get measured native dialogs. Reuse the same command resolver for menus, keyboard and toolbar.

## Implementation sequence after Control Panel priority

1. Backend evaluation: build disposable Linux-explorer/XFE examples; benchmark GIO adapters. Compare copy, rename, cross-filesystem move, symlink and monitor behavior with current safe primitives. Keep UI unchanged. Record explicit retain/adapt decisions.
2. Safe launch parser and Programs-root shortcut; profile capability objects and command-state tests. Integrate lazy tree only after namespace adapters and worker scheduling exist.
3. Tree rendering, keyboard focus, splitter and independent window state. Reuse shared scrollbar/menu primitives and exact native font metrics; no filesystem I/O during painting.
4. Four view modes and durable per-folder settings. Details columns/sorting and status totals must share one item model.
5. Complete toolbar dispatch, transactional operations/Undo, progress/cancel/retry, external refresh and cross-window drag. Native association, properties, Find and Folder Options follow as separate accepted features.
6. Add profile-specific Web View/customization only after classic feature acceptance. Keep unavailable device features visibly disabled with concrete reasons, not fake success.

## Acceptance and regression protocol

For each feature, select a named native configuration; capture original and ours at equal **guest** resolution, font size, color depth, window bounds, selection, focus and open menu state. Record host viewer zoom separately. Save raw unscaled framebuffers and metadata/checksums; only align explicitly anchored crops, never resize screenshots to hide differences. Produce full image, anchored crop, overlay, difference mask, mismatch count/ratio and control-edge/text-baseline measurements. Check normal, hover, focused, selected, disabled, pressed, checked and scrolled states. Native gray tracks/disabled embossing/menu gutters and title baseline are acceptance requirements.

Behavior matrix per command: no selection / one file / one folder / shortcut / system object / multi-selection; valid/invalid clipboard; writable/read-only/disappeared target. Exercise mouse, keyboard and toolbar entry points and assert identical command resolver results. Confirm errors, cancellation and restart persistence. Test folder-to-folder, desktop-to-folder and Start-menu organization with drops near icon edges, label area, inter-icon whitespace and folder border; measure tolerance against original rather than guessing.

Unit/regression candidates:

- Launch: quoted paths and switch order; `/root` escape prevention; `/select` missing target; new vs reused window; unsupported switch native error; no shell execution.
- Tree: expand/collapse and keyboard; stale/out-of-order results; deleted/recreated keys; inaccessible/disconnected directories; link loops; two-window state; paint makes zero filesystem calls.
- Views: every mode at small/large fonts; ordering tie breakers; column width/scroll; rename boundaries; selection retained after refresh; empty/huge folder.
- Operations: same-folder Copy of naming; collision races; move across filesystems; partial permission failures; symlinks; read-only targets; cancellation and Undo after each operation; shortcut target icon and broken targets.
- Menus: each option's label/order/mnemonic/shortcut/check/gutter geometry and contextual capability; toolbar and menu enabled states must agree; Help/About scaling and top-left system menu included.
- Preferences: version migration, corrupt input fallback, atomic writes, independent window/folder preferences and settings after session restart.

Existing entry points to extend: `tests/test_edit_commands.py`, `test_selection_profiles.py`, `test_explorer_operations.py`, `test_explorer_namespace.py`, `test_browsing_preferences.py`; guest `dev/check_computer_view.py`, `check_selection_details.py`, `check_folder_windows.py`, `check_file_dialogs.py`, `check_reference_ui.py`. Their existence is not evidence they all ran in this pass.

Proposed performance budgets, not measured acceptance: cached input-to-paint p95 ≤ one 60Hz frame; no UI-thread folder enumeration; first visible rows incremental on slow storage; cancellation acknowledges promptly; startup must not scan entire trees. Measure on the actual guest with recorded CPU/RAM/disk/profile, warm/cold state and repeated samples. Test 640×480, 800×600, 1024×768 and configured modern resolutions without inferring DPI from resolution. Require no overlap/clipping and stable pointer scaling; native pixel comparison only where the original can render the same mode.

## Completed development and evidence limits

Added unintegrated `src/win95lx/explorer/tree_model.py` and **13 passing tests** in `tests/test_explorer_tree_model.py` (0.032 seconds on this host in the final run). Tests cover lazy reads, no drawing I/O, independent windows, keyboard, collapsed late results, stale refresh, removed/recreated node generations, retryable errors, blocked cycles, invalid/duplicate entries, a 10,000-folder viewport, sorting/hidden items, links/outside roots and permission errors. A defect found during construction allowed an old callback to attach to a removed/recreated path; monotonic per-window generation tokens fix it and a regression test covers it.

The model is not an Explorer GUI, does not schedule its own workers and does not establish native visual acceptance or slow-storage responsiveness. UI integration remains deliberately paused for upstream reuse evaluation and Control Panel completion. No new Explorer functionality has been deployed. Five original captures exist; no corresponding new-tree screenshot, zero-difference report, guest feature acceptance or whole-UI performance claim is supplied.

Next handoff: evaluate reusable backends, capture classic Explorer when its VM is free, then accept launch/tree as one bounded feature using the protocol above. Preserve native checkpoints and private assets; do not redistribute proprietary artwork with code merely because an upstream repository includes it.

## Priority integration blocker: stacking and focus across applications

Root's current integration experiment found a desktop-level defect, beyond individual Explorer features: the fullscreen shell paints all internal Explorer frames, while applets and accessories are separate undecorated `Gtk.Window`s. Raising/focusing the shell to use Start or taskbar can cover those native windows with the desktop. Avoiding the raise alone leaves shell-painted menus/Run behind native applets. Manually raising every app together is a diagnostic workaround, not acceptance. Source corroboration: `shell/app.py` accessory launch calls `present()`, close/task-minimize returns focus to the shell, and shell input paths focus the fullscreen GDK window. `apps/property_sheet.py:136` accepts Escape without excluding Control, so Ctrl+Esc can cancel an applet instead of opening Start. Root observed the integration failure; this child has not independently replayed or fixed it.

This is **P0 before increasing the number of applets/features**. Preserve the eight working applet backends, property-sheet chrome and pending edits. Distinct folder paths and pixel-perfect controls cannot establish a working desktop if activating Start hides unrelated applications.

Actual reusable WM capabilities were inspected, not inferred from screenshots:

- [Linux-explorer client management at the pinned revision](https://github.com/JackTulli/Linux-explorer/blob/0e50375e22231811b16398fd12d85ccf780a0f69/wm/client.c) has decoration-hint handling, transient ownership/raising, native focus, minimize/restore and client reparenting. Its `wm.c` processes MapRequest/ConfigureRequest/UnmapNotify; `input.c` registers global keys. These are meaningful machinery absent from a painted virtual-window stack. They do not prove compatibility with our GTK windows or justify adopting its taskbar/desktop wholesale. Twenty pinned WM source files and hashes are in `private/research/explorer-plan/wm-source-fetch.json`.
- [IceWM client code](https://github.com/ice-wm/icewm/blob/17907bdef5de6d18f9002a11d5c11abb8c1f6a42/src/wmclient.cc) handles WM_TAKE_FOCUS, WM_DELETE_WINDOW, transient hints and _NET_ACTIVE_WINDOW. Its frame/manager sources provide actual native window management. This makes it a candidate for a window-management-only nested trial; disable competing taskbar/desktop rather than showing two shells. Existing style/GTK compatibility still needs verification.
- [XFWM4 focus](https://gitlab.xfce.org/xfce/xfwm4/-/blob/master/src/focus.c) and [stacking](https://gitlab.xfce.org/xfce/xfwm4/-/blob/master/src/stacking.c) are another important baseline since this project already targets XFCE. Event code explicitly deals with vanished windows, transient relationships and focus-stealing prevention. Exact downloaded source hashes are in `wm-alternatives-fetch.json`; these moving-branch files are not pinned commit acceptance evidence.

The lowest-disruption path to evaluate is **retain applets and their native GTK windows, reuse a real X11 WM for focus/stacking, and adapt shell surfaces gradually**. A real WM alone cannot reorder Explorer frames inside one fullscreen shell separately from applets. Separate desktop background, taskbar and popup/menu surfaces; expose each Explorer frame as its own undecorated native window using existing renderer/backend state. Keep desktop below normal windows, taskbar in its intended layer, owner-relative dialogs above owner, and popup menus above relevant applications without raising the desktop. Set explicit desktop/dock/normal/popup and transient relationships. Decide who owns Ctrl+Esc/Alt+Tab/system shortcuts; there must be exactly one global routing authority.

Perform this only as a nested-display/VM-checkpoint experiment first. Do not rewrite applet controls, file operations or settings to fit another project's toolkit. Compare existing XFWM4, minimal IceWM and Linux-explorer WM-only feasibility before choosing. The all-in-one latter may require disentangling its shell surfaces; record that cost instead of assuming a switch disables everything. An alternative is implementing native focus/stack management in our shell, but it means owning X11 client lifecycle/global key/transient protocols; it is a larger maintenance commitment. No shared GUI migration is authorized by this plan or performed here.

Acceptance scenarios for the integration spike:

1. Open two overlapping Explorer folders, Notepad with unsaved text and two property sheets with unapplied changes. Click Start/taskbar/background repeatedly. Inactive windows remain visible wherever not physically occluded; no window jumps below the desktop.
2. Open Start submenus over each native applet and Run over Explorer. Menus remain visible, input goes to the top intended surface, clicking outside dismisses only the menu and restores previous app focus.
3. Press Ctrl+Esc while every applet control has focus, including text entries, lists, sliders and modal message boxes. Start opens according to native modal behavior; no Cancel/close action occurs and pending edits persist. Plain Escape still cancels/dismisses its proper target.
4. Task-button minimize/restore, Alt+Tab and owner/dialog activation agree. Minimized windows stay minimized; restoring preserves location, selection, scroll and unsaved text. A dialog cannot disappear behind its owner, and closing an owner has defined transient handling.
5. Move, resize and maximize each native/internal migrated window with mixed applets open. Verify title active/inactive pixels, z-order, task selection, pointer capture and scaling at 800×600 and modern modes.
6. Launch/destroy an external GTK application, simulate an app crash and open a new app while Start is open. No stale task entry, lost keyboard focus or fullscreen desktop raise. Reboot/restart preserves the chosen session architecture.

Instrument X window IDs, active-window/stacking properties, focus events, screenshot timestamps and task states before/after each action. Pure tests cover routing priority, modifier-aware Escape handling, transient ownership and window lifecycle models; guest regressions must use real mixed windows and assert both visibility and input. Capture original Windows 95 equivalent multi-app states at equal resolution, then ours; a single isolated applet screenshot cannot pass this gate. These are planned tests; no new passing integration count is claimed.


Follow-up isolated experiment completed: see `reports/WINDOW_MANAGER_FEASIBILITY.md`. Actual copied shell on private Xvfb reproduced no-WM covering, verified XFWM4/IceWM stacking improvements, confirmed covered Start/Run and Ctrl+Esc cancellation, and demonstrated native-popup layering. No production deployment.

## Implemented lessons — namespace drops and shortcut cells, 27 November 2026

The earlier gap list is historical. The current shell has Small Icons, List and
Details namespace layouts, free icon rearrangement where supported, and typed
virtual-object drops. This does not accept the planned Explorer tree or every
view/operation. See `NAMESPACE_SHORTCUT_FIDELITY_2026-11-27.md` and
`SHORTCUT_VISUAL_AUDIT_2026-11-27.md` for measured scope and evidence.

- Dispatch by object capability: a drive/Control Panel object is not an ordinary
  file. Native left-drop offers a shortcut; right-drop offers Create Shortcut(s)
  Here/Cancel. Do not pass C: through a file operation on Linux `/`. A shortcut
  is a typed `.desktop` Link, not a symlink and not binary `.lnk` compatibility.
- Preserve the original image-to-pointer offset through ghost rendering and final
  placement. Distinguish within-pane rearrangement, cross-pane transfer and
  namespace shortcut creation. Exclude covered windows and nonclient bands.
- Queue repaint **before** entering a blocking modal after release. A real-input
  regression reproduced 202 stale ghost pixels in the previous candidate; the
  fix produces zero at both tested sizes. Calling draw after clearing model
  state cannot establish that the displayed framebuffer was cleared in time.
- Measure HWND bounds before staging frames or hit targets. The native question
  is 326×119, not the initially guessed 326×118. A wrong crop can compare exactly
  to itself while accepting incorrect geometry. Preserve rejected evidence.
- Resource IDs differ from icon indexes: GROUP_ICON29 is a sharing hand; 30 is
  the shortcut arrow. Native selection tints the base but keeps the arrow
  untinted. Inspect the actual startup renderer, not merely its resource loader.
- Full icon/label cells reveal omitted behavior: opaque system-desktop-color
  label unions, palette-index focus inversion, long-label expansion on active
  selection, and IE4 folder Y−1/selection phase1. Classic/Plus artwork and label
  rules differ; keep each profile's evidence and overrides independent.
- Keep writes exclusive, validate destinations at release, preserve original
  objects on cancellation/failure and initialize only the application's known
  profile Desktop. Disposable tests must explicitly map their test drive;
  assuming C: still maps to a temporary Documents directory is unsafe and stale.
- UI caches must have bounded lifetime and immutable source identity. The new
  selection-mask cache retains at most128 source/phase pairs; its component
  microbenchmark is not a whole-desktop latency claim.

Verified references are three prepared OSR2.5 configurations, not every Windows
95 release. Remaining work includes16px shortcut acceptance, additional modifier
combinations, complete folder post-drop focus and general native-window stacking.

The older Ctrl+Esc cancellation observation above is also historical:
`PropertySheet.key` now intercepts Ctrl+Escape before ordinary Escape and forwards
to the shell; the existing control-panel checker asserts pending edits survive.
That bounded routing correction does not resolve the larger fullscreen-shell
stacking/surface separation gate, which remains independent acceptance work.

## Applet integration lessons — 27 November 2026

Add Printer's actual installed inventory exposed an initial selection hidden
outside both list viewports. Request reveal on page entry and Back, give focus
to the selected list, and keep manual scrolling separate from selection. Fixtures
with only two rows cannot test this. The previous immutable candidate fails the
new deep-inventory regression; the corrected wizard passes. A working Add Printer
command also retained old disabled-gray label styling in the shell; capability,
action routing and normal/selected rendering must change together.

Read-only discovery success does not prove write authorization. Validate through
the real non-admin UI and narrowly scoped guest service, using an owned endpoint,
then read back actual device state and preserve original queues/defaults. Keep
blocking discovery, driver negotiation and job polling off the GTK thread. Seed
native window captions from known cached display names while refreshing stable
backend identities asynchronously; do not expose random internal queue IDs.

Theme testing exposed saved-but-unrendered wallpaper and stale settings
controllers. Verify actual desktop pixels and preference consumers after Apply,
reopen and injected failure. Preserve pending edits rather than silently closing
another Properties window. The current bounded implementation rejects conflicting
selected components and reloads authoritative closed-app preferences at the
transaction boundary. This is not general shared-controller synchronization.

Palette follow-up: a low-color source bitmap is not automatically the physical
VGA output. The prepared QEMU reference expands six-bit DAC components using its
recorded adapter rule. Keep logical native BMPs and named physical-palette
product derivatives separate; never transform the independent screenshot to fit
ours. The current ≤256-unique-color optimization is scene-dependent: adding
other windows/icons can cross that threshold and invoke fixed-cube conversion.
Passing one preview does not accept global palette ownership/realization across
multiple Explorer windows. Compare the actual composed framebuffer, not only a
DrawingArea method that bypasses the final GTK palette filter.

Live-input evidence must synchronize with the guest consuming input, not just
QMP acknowledging an event. Root's fast type→Next sequence advanced before the
last characters were consumed; the backend preserved the shorter received name.
A later screenshot also caught Run midway through typing; a settled capture
showed the complete command and correctly reopened applet. Pace automated input,
observe the expected field/page before the next action, and retain/reject
transitional captures separately. Stable pixels alone cannot establish that an
expected operation completed; check its semantic result too.

## Recycle Bin interaction validation — 28 November 2026

User observation/backlog: a menu remains exposed or retains focus when a Recycle
Bin alert/confirmation appears. Reproduce in Win95LX and the classic/IE4/Plus
reference profiles before changing behavior. This is queued Explorer work, not a
claim that this defect is fixed in the Themes/screensaver release.

Acceptance requirement: dismiss the originating menu and all submenus, release
pointer/keyboard grabs, then show the owned modal prompt with native default
button/focus. Background shell actions must not fire while the prompt is open.
After Yes/No/Cancel/Escape (where native supports it), restore focus to the
correct folder/desktop owner without reopening the menu or repeating the action.

Experimentation and regression matrix:

- Empty Bin from desktop context menu, Bin window File menu and background menu;
  test empty/nonempty Bin, selected/unselected items and multiple independent
  folder windows. Compare prompt text, icon, counts, buttons and default focus.
- Delete/restore/empty one file, multiple files and nested folders; include same
  names, inaccessible targets, interrupted operations and failed writes. Use a
  disposable filesystem fixture; preserve actual user files.
- Open menus by pointer and keyboard, then trigger prompts. Exercise nested
  submenu, outside click, Alt, Escape, Enter, Tab/Shift+Tab, repeated activation
  and held-button/double-click sequences. Assert exactly one operation.
- Verify menu visibility and GTK/device grab state before the modal appears;
  use real pointer/key events, not only direct handler calls. Confirm that a
  click intended for a prompt cannot fall through to the desktop or folder.
- Close/destroy the owner while a menu or prompt is active; test focus transfer
  and safe cancellation. Capture original and ours at matching guest resolution,
  theme, focus and selection; distinguish actual guest behavior from VM scaling.

Unit tests should cover menu-to-modal transitions, ownership, command counts and
failure rollback. Physical UAT/regression should cover focus/grab release,
button/keyboard responses and reopen. Capture exact prompt regions separately
from broader interaction acceptance. No destructive experiment on user data.


## Bounded folder-surface migration — December 16

Design study only, against the exact installed tree
`private/cpl-focus-delivery-20261216/src`; source identities and the existing plan
prefix hash are in `private/folder-surface-plan-20261216/source-study.json`.
No runtime edit, VM input or acceptance is introduced by these notes.

Use **one normal undecorated GTK surface per existing Window model**, not one
union surface for all internal folders. A union would raise inactive folders
along with the active folder and cannot preserve `Folder A < Calculator < Folder B`
interleaving. Keep the current model, navigation, renderer, geometry and taskbar
identity. This is transport/ownership separation, not a replacement window manager.

The smallest unpublished candidate needs a new `shell/folder_surface.py` registry
and narrow `shell/app.py` glue. Start with one My Computer model and its same-window
navigation: the surface follows model identity even when kind changes to drive,
Control Panel or Printers. Render through existing `Shell.window()` and suppress
that migrated model in `draw_desktop()`. Do not copy namespace rendering or add the
surface to `accessory_windows`; its existing model task entry remains the sole row.
Do not deliver this prototype until the interaction gates below pass.

Preserve world coordinates in model layout, viewports and hit records. Use
`computer_view.geometry()` unchanged, including maximized `x−4/y−4/width+8/height+8`;
do not “fix” measured hit bounds during migration. At scale `s`, allocate the
physical rectangle with floor(left/top) and ceil(right/bottom). Translate Cairo
by the negative physical origin, then apply the existing scale, preserving the
global fractional pixel phase. Convert local pointer coordinates to the existing
global input units and let the existing scaling handler divide exactly once.
Preserve actual root coordinates, timestamps, modifiers and button state.

Each surface needs its own immutable hit snapshot. Normal input uses only its
owner's snapshot; drag destination lookup uses the current snapshots of all mapped
owners and the desktop. A small scoped render/event context can adapt existing
`Shell.hit` callers, but must save/restore safely across nested dialogs and never
leave the last-painted window's hits globally authoritative. Geometry/scroll/DPI
changes invalidate that owner's snapshot before input can use it.

Reuse installed `window_activation.ensure_click_activation` on the surface so the
first click raises/focuses **that surface** without consuming its control event.
Guard the current `Shell.press()` unconditional fullscreen focus request on this
path. Keep model selection/order for existing actions, but derive caption and task
activity from actual owner focus; `state.active` alone cannot mean an internal
folder is active while a native applet has X focus. Queue the affected surfaces
when model state changes rather than relying solely on `shell.area.queue_draw()`.

Two cross-window dependencies are mandatory release work, not optional polish:

- Context/File menus that extend beyond a folder need a bounded owned popup surface
  using existing menu geometry/painting. Combine that owner's header hits with its
  popup hits for hover/held tracking. Do not expand the folder to screen size or
  paint overflow on the backing desktop. Errors/dialogs must use the actual owner;
  close owned popups before destroying/minimizing that owner.
- Desktop↔folder and folder↔folder drags must retain the original source's motion/
  release ownership across X11 boundaries. Verify implicit capture physically;
  use a scoped pointer capture only if required. Move the current desktop-painted
  ghost into a bounded input-transparent feedback surface so it remains visible
  outside the source without stealing focus. Drop routing must reject a folder
  covered by a native app, using read-only X stacking/top-window observation;
  model list order alone is insufficient. This does not require managing arbitrary
  X11 clients. Release once, outside cancellation, modifiers and owner destruction
  must retain current filesystem/namespace semantics.

Expected source scope: two initial adapter/glue files; normally five to seven
source files for a release candidate once popup/drag feedback, focus/task identity
and read-only top-target helpers are included. Existing `model.py`,
`computer_view.py`, `namespace_view.py` and explorer layout/backends should remain
unchanged unless a named seam proves unavoidable. No Display/System applet or
other internal kind migrates implicitly. Add pure geometry/hit-context tests and
one bounded physical surface fixture; do not claim a full Explorer migration.

Release gates: compare the same whole folder before/after transport at 800×600 and
1280×720, normal/maximized and 96/120dpi, including scroll and clipped half-open
hit edges. Assert X focus separately from model selection. Open two folders and
Calculator; verify independent interleaving, click activation, minimize/restore,
close, taskbar reuse/no duplicate entries and unchanged backing-desktop stacking.
Physically drag desktop→folder, folder→desktop and folder→folder, with a native
applet covering a destination; inspect the ghost **before release** and verify
actual effects/cancellation/failure recovery. Open a menu at every screen edge,
hover/hold across headings, release once/outside, then close its owner and check
no orphan grab or popup. Record idle draw/restack counts to reject event storms.

Pin the full installed baseline with `tools/candidate_scope.py`, including added
files/native libraries, and keep the default launcher mouse-source contract for
actual guest UAT. Native visual/profile evidence and new surface transport evidence
remain separate. A passing one-window drawing prototype cannot accept cross-X11
drag, overflow menus or all internal-folder ownership.


### Private transport prototype checkpoint

Candidate only: `private/folder-surface-20261216/src`, full installed 8f source with only `shell/app.py` and new `shell/folder_surface.py` allowed by the complete-tree audit (`scope.json`). No live runtime changes or VM input. Source hashes are frozen in `source-manifest.json`.

Owned Xvfb, explicitly `GDK_BACKEND=x11`, 800×600×24: the full 512×461 My Computer surface equals the original painter at **0 differing pixels**; all 24 owner hit records equal the original world-coordinate hit records. This proves transport preservation, not native Windows visual acceptance. `evidence/old-painter.png`, `surface.png`, and `result.json` retain the comparison.

Independent XQueryTree order passed Desktop < Folder A < Calculator < Folder B. Physical XTest clicks on exposed A and B captions raised/focused just their owner; final orders were Desktop < Calculator < B < A and Desktop < Calculator < A < B. Authoritative XGetInputFocus and model-active assertions passed; fullscreen Shell never acquired focus. Idle draw counts stayed A=5/B=3 across two settled frames. Whole desktop evidence: `evidence/interleaved.png`.

Release remains held. Scroll dispatch, destroy/minimize/taskbar lifecycle, popup overflow, cross-X11 drag transfer/ghost/occlusion, non-default scaling and keyboard workflows are unaccepted. The fixture exposed the expected lifecycle gap when a mistaken caption coordinate actually hit Minimize: the model minimized but its separate surface stayed mapped; this is retained as a concrete blocker rather than accepted behavior. No replacement WM or blanket desktop raise was introduced. Cleanup emits the pre-existing Shell `gtk_main_quit` warning because this fixture pumps GTK without entering Gtk.main; all acceptance assertions finished before cleanup.

### Private lifecycle checkpoint

The candidate registry now reconciles model removal/minimize/title/bounds after existing model actions and before backing-canvas draws. Minimize hides the owner surface; the original single model task row restores that same surface/XID and focus; Close removes/destroys its registry entry and row. Registry teardown disconnects its draw hook and restores the original Shell methods, with idempotent repeated close. No native accessory task duplicates are added.

Owned physical XTest lifecycle, focus/stack and owner-hit assertions pass at 800×600/96dpi, 1280×960/96dpi and 1280×960/120dpi. Each full folder comparison remains **0 differing transport pixels**, all 24 world-coordinate owner hits equal the original painter. The 120dpi run starts at logical (61,61), exercising fractional physical origin; physical hit scaling is tested by caption/minimize/restore/close actions. Title and bounds mutation are asserted. Logs: `private/folder-surface-20261216/lifecycle-{800,1280,120}.log`; captures/results under `evidence-{800,1280,1280-120}`. Scope audit remains PASS; current exact hashes in `source-manifest.json`.

This supersedes the prior model-minimize/surface-mapped failure for the tested paths. Release is still held for popup overflow, cross-X11 drag/ghost/drop occlusion, scroll dispatch, broader external model lifecycle/keyboard workflows and native visual acceptance. No live runtime source or VM input changed.

### Embedded foreign-renderer lesson — 19 December 2026

The saver monitor prototype demonstrates that a correctly clipped foreign X11 window can still bypass our Win95 palette renderer. Preserve Win32 HWND versus XID ownership and use an owned live composition path when classic device-color conversion is required. Raw Wine Nature differs at every monitor pixel; the existing independently specified VGA6 conversion makes the displayed152x112 target exact. This is a named profile/engine proof, not permission to transform all foreign app output. Keep original animation versus static-preview behavior, actual parent identity, clipping, owner focus and teardown as separate gates. See SCREENSAVER_EMBEDDING_2026-12-19.md before reusing this bridge for Explorer content.


## Themes integration lesson — 19 December

IE4 band allocation must consume separately realized control fonts and toolbar wrapping, not one global font or a caption-height delta. Original Golden Era and Nature show different address-header and entry/toolbar font ownership; Nature's toolbar wraps to55px. The shared candidate `shell/explorer_layout.py` matches six native viewport allocations with explicit measured metrics. Its live appearance producer, address/toolbar glyph reflow, menu/popups and wheel/drop targets still need migration before release. Classic lacks the IE4 rebar and has a different status height; preserve that profile. Detailed scope, native captures, negative tests and remaining font records are in reports/THEME_EXPLORER_LAYOUT_2026-12-19.md.


### Measured font records ready — 19 December

The extended catalog now supplies the observed MS Sans Serif−16 and Century Gothic−11 header cells, plus ten candidate/customization variants. Actual runtime font specimens pass42native regions on host and normal guest account; old fallbacks pass4. Preserve Golden Era menu italics; do not infer regular menu/header ownership from a regular-font inventory. Verify all13preset control records before deriving the live font/wrapping producer. See reports/THEME_EXPLORER_FONTS_2026-12-19.md for source/asset, setup and remaining-window gates.


### 19December: fonts, user test release and remaining consumers

All13 Plus preset font owners and English toolbar button plans are measured for existing/reopened windows;66-record atlas includes the missing italic header. The broader provisional viewport gate still matches8/26: retain separate lifetime/history behavior before live binding. User-authorized V28 delivers validated colors/caption fixes while those experimental rules stay disconnected. New user defects: Web View artwork white rectangles and applet bodies remain stock gray. Audit WordPad, Notepad, Calculator, Event Viewer and all other reproduced windows via config/theme-consumer-audit.json, with distinct native reference scopes. Detailed source/native/delivery evidence: THEME_EXPLORER_FONT_OWNERSHIP_2026-12-19.md and THEME_TEST_BUILD_V28_2026-12-19.md.


### Native lifetime and coordinate lessons — 20December

WordPad now proves that cached marker/icon DDBs retain birth device indices,which recolor when system slots change; a fresh window can differ from an existing one. Do not cache RGB alone or recolor source assets globally. Actual control fonts may remain fixed even when NCM changes. Combo arrow geometry also depends on birth scrollbar metrics; the13px reference is prepared but its consumer remains unfinished. Carry these distinctions into Explorer combo/address/toolbar controls rather than assuming every system request updates every child live.

Publish prepared frame/fringe groups atomically and bound sprite blits. Mirror Cairo fill rules into qualification masks; even-odd holes must exclude client artwork. Verify actual GDK root caret/input coordinates,not just logical focus: the discovered WordPad caret was2px left of native. Exact full-window states now exist at800/1280 for the settled Dangerous window,not all themes or product levels. Evidence and reusable gates: WORDPAD_DDB_LIFETIME_2026-12-20.md,check_wordpad_art.py and check_wordpad_typography.py. No unsupported release evidence inheritance.

WordPad combo gate lesson (20 December): matching a closed control does not accept its separate popup window. Inspect popup CSS ownership,row height,current-value selection,owner caption activation,input grab and Escape/outside-click teardown. Current WordPad native arrow metrics now match at birth13/16,but its open GTK list remains a recorded defect. Preserve independently measured creation/live differences instead of stretching a shared bitmap. See WORDPAD_COMBO_METRICS_2026-12-20.md.

Entry focus lesson: an application Ctrl+A accelerator must honor the focused editable field instead of selecting the document behind it. Original WordPad confirms size Entry selection[0,2];source17 now passes custom18.5/reset10 input. Also measure actual dropdown windows: native requested dropped bounds197px produce a171px integral-row list. Unopened native combo lists may be populated lazily;do not treat count0 as a driver failure.

20 December shared-control lesson: owned numeric popups need independent field/popup metric lifetimes, palette-provider inheritance, Window-level grabbed motion, explicit application close-up focus and duplicate-click filtering. Keep hover pending until commitment and replay outside clicks exactly once. WordPad candidate24 input passes800/1280 but two native caret-phase pixel gates remain failed; this is not permission to propagate an accepted generic combo. Details: WORDPAD_COMBO_POPUP_2026-12-20.md.

Custom/editable combo lesson: independent classic/IE4/Plus native probes overturned the initial Home/End and deferred-keyboard-selection assumptions. Keep actual editable-child routing, temporary typed text and last committed selection distinct. Tests must challenge the native behavior, not merely duplicate the model; the new actor fails against the previous frozen guest. See the candidate27 follow-up in WORDPAD_COMBO_POPUP_2026-12-20.md; caret animation and generic reuse remain open.

Caret/performance lesson: source31's active-only clock passes both phases and teardown, while damage-bounded pointwise conversion and a guarded no-frame-pixels skip avoid full-window work for a tiny field. Preserve256-color count/qualified semantics and fractional sampling coordinates. Freeze setup-generated libraries and record the loaded engine;fallback bundle timings cannot accept an accelerated installation. Do not infer larger-native resolution or physical pointer acceptance from fixed-window comparisons. Details: WORDPAD_CARET_PERFORMANCE_2026-12-20.md.
