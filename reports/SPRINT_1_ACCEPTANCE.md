# Sprint 1 acceptance — 2026-11-25

Eight of eight revised sprint assignments have passing evidence for the controls and behaviors described below. This accepts the documented increments, not complete Explorer/WordPad compatibility or whole-screen pixel identity. The revised scope is in WIN95LX_PLAN.md; it prioritizes the user's reported defects over the earlier proposed cosmetic sprint.

## Validation

- 47 unit tests passed, zero failures (`python3 -m unittest discover -s tests -q`).
- 12 distinct new interaction scenarios passed at 800×600 and 1280×720 on the host and inside the KVM Linux guest: 48 scenario executions, zero failures. Additional runner verification is repetition, not additional coverage.
- 12 native pixel regions per run, 48 comparisons total, zero differing pixels in these specific regions/states.
- Existing GUI regression suites passed: menu seams once; independent folder windows, common file dialogs, and reference UI each at both resolutions (seven suite executions). These suite counts are separate from the 12 scenarios.
- First host suite invocation encountered a temporary Python-wrapper import-path problem; rerunning with `PYTHONPATH=dev` passed. First guest invocation used an incorrect extracted Xvfb directory; correcting PATH passed. A new runner also initially inherited the host Wayland backend despite starting Xvfb, causing three visual scenarios per resolution to fail; the runner now forces `GDK_BACKEND=x11`. Failed artifacts remain in `repeatable-run`. These setup failures are preserved, not counted as product passes.
- Checks run in isolated homes with disposable fixture files. Source and assets identities, native capture hashes, rectangles, scenario durations and render times are recorded in each JSON report.

Evidence root: [private/screenshots/sprint-20261125](../private/screenshots/sprint-20261125). Machine reports: [host 800](../private/screenshots/sprint-20261125/host-800/report.json), [host 1280](../private/screenshots/sprint-20261125/host-1280/report.json), [guest 800](../private/screenshots/sprint-20261125/guest-800/report.json), [guest 1280](../private/screenshots/sprint-20261125/guest-1280/report.json).

## Accepted increments

| Assignment | Original behavior and implemented increment | Evidence and discovery |
| --- | --- | --- |
| S1-001 | Folder targets accept near misses around icon and label; dragged items cannot become their own destination. Shared geometry matches 31 observed native target samples and a four-pixel initiation threshold. | Three new geometry unit tests; folder-window suite covers independent state and bidirectional transfers; sprint tests exercise normal pointer handlers, redraw the ghost before release, then drop into Recycle Bin. Self-target exclusion prevents rearrangement from attempting a filesystem move. |
| S1-002 | Explorer caption uses measured native text origin and baseline, clips to the caption, and reproduces the tested capital-letter raster. | Native title text region 140×18 has zero differing pixels; fixes the reported high text baseline. |
| S1-003 | File popup begins at measured menu-bar boundary, with native label gutter. Close mnemonic raster matches. Word Wrap has a native checkmark instead of a GTK square checkbox and toggles editor state. | Popup anchor/gutter assertions; Close 26×13 and marker 7×7 exact comparisons; seam suite and menu keyboard/pointer regressions. Removed the extra File-menu Alt+F4 label present only in the native system menu. |
| S1-004 | Native WordPad toolbar button geometry, disabled artwork, font/size fields, ruler and editor edges. Shared bevel/band drawing prevents duplicate white outlines. | Complete 592×30 file and format bands, 592×23 ruler, editor top/left edges and New button compare exactly. Discovery found GTK default edge colors and full-width band highlights; corrected both. |
| S1-005 | Palette selection changes the complete rendered shell and accessory/dialog controls. Checkbox updates before Apply; Apply persists; Cancel discards pending changes; tray icon follows saved preference. | Gradient samples produce 16 colors, 246 colors, 4106 RGB565 colors and 4107 true-color colors. Notepad and its popup stay within 16 colors. Found Cairo memoryview was being interpreted as separate channel values; fixed pixel-word decoding. Checkbox 13×13 is exact. |
| S1-006 | Browse selects real guest images, previews and persists placement, handles invalid files, and cancels without saving. Native named patterns and custom 8×8 editing persist and draw. | Browse/invalid-image/Cancel cases; chooser, cell-click and custom Save/Apply cases. Discovery found a cursor baked into the captured Pattern caption; recaptured with pointer outside the artwork. Clean caption and command buttons now compare exactly. |
| S1-007 | Successful Notepad and WordPad opens/saves update a shared bounded recent list. Start > Documents includes My Documents, deduplicates, hides missing files, and reopens documents. | Two history unit tests; successful open/save and actual Start-menu reopen scenario; persistent JSON with locking. Fifteen-item cap; alphabetic displayed list. |
| S1-008 | Copy into the same folder creates “Copy of …”, then “Copy (2) of …”, matching direct native experiments. Errors use the shared native prompt. Bin supports trash, collision-safe restore and permanent-delete confirmation. | File-operation/trash unit tests, clipboard copies, pointer-driven trash/restore round trip, and native error-dialog scenario. Selected bin item now opens properties rather than restoring immediately. |

## Screenshot and pixel evidence

Original reference: Windows 95 OSR 2.5 with IE4 Desktop Update, 800×600, classic system colors and small fonts. Original captures and private extracted artwork remain outside Git. Implementation comparisons run at both viewport sizes; each JSON lists the precise reference rectangle and implementation origin. Artwork-based controls also have interactive tests; an exact static frame alone does not establish functionality.

- [WordPad before](../private/screenshots/sprint-20261125/before/wordpad-controls.png) and [after](../private/screenshots/sprint-20261125/guest-800/wordpad-after.png).
- [Pattern caption before](../private/screenshots/sprint-20261125/before/pattern-caption.png) and [after](../private/screenshots/sprint-20261125/guest-800/pattern-chooser-after.png).
- [Broken 16-color rendering before](../private/screenshots/sprint-20261125/before/palette-16.png) and [after](../private/screenshots/sprint-20261125/guest-800/palette-0-after.png).
- [Explorer File popup after](../private/screenshots/sprint-20261125/guest-800/explorer-file-menu-after.png), [caption after](../private/screenshots/sprint-20261125/guest-800/explorer-title-after.png), [Word Wrap after](../private/screenshots/sprint-20261125/guest-800/word-wrap-checked-after.png).

Before files are discovery-stage captures from this work session, not a claimed clean historical release baseline. The live pre-deployment WordPad desktop is also preserved in `before/wordpad-live.png`. Exact comparisons establish the named regions only; full desktop images differ in content and window positions.

## Performance

Measured render-only median milliseconds (PNG encoding excluded): host 800×600 9.02; host 1280×720 16.73; guest 800×600 9.69; guest 1280×720 17.48. These are diagnostic samples during scenario execution, not frame-rate guarantees. There is no equivalent clean baseline measurement, so no speedup is claimed. End-to-end boot/reboot timing remains Sprint 2 work.

## Remaining discrepancies and blockers

No blocker prevented these eight scoped increments. Remaining work is explicit:

- Explorer File has reduced contents, including direct New Folder rather than the full native New submenu. Exact measured gutter and Close text do not establish all menu contents or all states.
- WordPad document font metrics still depend on Linux fonts; print/preview, alignment and bullets need fuller implementation. Ruler extension beyond the default native capture needs additional native evidence.
- Palette modes constrain rendered colors; the X11 server remains at its configured 24-bit depth. This is not hardware indexed-color switching.
- Recycle Bin uses home freedesktop Trash; cross-filesystem trash needs further work. Its properties prompt is not the complete native property sheet.
- General management of arbitrary X11 app windows remains outside this sprint. Desktop boot branding, complete sound mappings, every resolution and fractional viewer scale are not accepted by these tests.
- UI tests use deterministic pointer/keyboard handlers and Xvfb windows. Human testing of host mouse capture in the visible QEMU viewers remains useful.

## Repeatable checks and next sprint

`make test` runs units. `make check-ui` includes `make check-sprint-controls`, which saves screenshots and JSON for both resolutions through `dev/run_sprint_checks.py`. Requires Python GTK/Cairo and Xvfb; isolated extracted runtimes were used where host packages were missing. Agent instructions require pointer-free artwork, native region/state measurements, boundary discovery, guest checks and honest evidence scope.

Sprint 2: complete native Explorer menus and property sheets; extend WordPad behavior/font metrics; cross-volume Trash and file-operation dialogs; fractional scale/input tests; general X11 window management; startup sound and measured boot/reboot work.

## Interactive comparison

Both visible QEMU windows are running simultaneously. The Linux KVM guest has the staged and validated release activated. The original Windows 95 reference uses TCG with legacy instruction timing. Both show empty WordPad windows at 600×411, positioned at desktop origin for comparison. [Unscaled side-by-side screenshot](../private/screenshots/sprint-20261125/side-by-side.png): original Windows 95 left, Win95LX right. These are contemporaneous framebuffer captures joined without resampling; host viewer positions can differ. Visible remaining differences include WordPad menu contents and status-bar details, and desktop/taskbar contents.

The corrected repeatable X11 runner passed all 24 scenario executions (12 at each resolution); these repeat the coverage above. Both launchers now default to native-size viewers with zoom-to-fit disabled. Matching standard desktop resolution is 800×600; the Linux saved preference was checked separately from the viewer geometry.

## Explorer follow-up

The subsequent whole-File-menu comparison exposed the limits of the original Close-only acceptance. My Computer now has a complete selection-dependent namespace File profile and additional IE4 bands. See [the Explorer iteration report](EXPLORER_PARITY_2026-11-25.md) for complete-menu measurements, fifty-observation disposition, broader regression results, and remaining work. The earlier eight accepted increments remain scoped to their original recorded regions and behaviors.

## November 26 follow-up: Control Panel controls and layout

The Sounds closed scheme field now has an independently measured zero-difference
310×25 border/padding/text comparison at 800×600 and 1280×720, with long-name
clipping regression. See [Sounds alignment evidence](SOUNDS_ALIGNMENT_2026-11-26.md).
The unit suite passed 243 tests before the subsequent shared-button integration;
that count is a checkpoint, not acceptance of later changes.

User testing then exposed Control Panel namespace icons overflowing a single row
and drawing outside the restored window. The source correction now provides responsive
view layout, overflow scrolling, content clipping and clipped hit targets.
Isolated forced-X11 tests passed 76 captured states across two resolutions,
including description wrapping, resize, movement and each implemented view mode.
See [namespace layout evidence](CONTROL_PANEL_NAMESPACE_LAYOUT_2026-11-26.md).
The regression is included in `make check-ui`; combined guest validation passed (`make test check-ui`, exit 0). No corrected release has been activated
in the user's manual-test VM during this work.

### Combined guest acceptance checkpoint

On November 26, the isolated developer Xvfb run in
`/home/developer/win95lx-combined-qa-20261126` completed `make test check-ui`
with exit status 0: **254 unit tests passed**, followed by all configured rendered
and interaction checks at 800×600 and 1280×720. Fonts additionally has its own
1280×800 evidence. Log: `private/combined-ui-20261126.log`. This includes the new
namespace layout regression, 88 native button cases per resolution, Fonts,
Multimedia, volume popup, Sounds, property sheets, pointer schemes, Mouse, menu
seams, sprint regressions, Explorer selection details, independent folder
transfers, file dialogs and reference UI regions. Named pixel regions retain
their individual reports; passing the suite does not establish whole-desktop
pixel identity or completion of all Control Panel capabilities.

The first combined attempt found the layout harness's moving Git HEAD dependency.
A later attempt waited on an error dialog because the isolated test checkout
lacked its original custom CUR fixture. The historical comparison dependency
was removed, the required fixture was staged, and Mouse's check now validates
its presence before any interactive window opens. The complete corrected suite
then passed. These were test-harness defects, not concealed passing product
results. The user's visible session was neither driven nor restarted.

Fresh independent sound-library staging also verified all 286 WAV files and
semantically identical catalog content. The full asset preparation pipeline now
includes that library explicitly, rather than depending on a prior manual stage.

Remaining Control Panel work includes unregistered Network service/permission
acceptance, additional applets, detailed native-state comparisons, and the
separate window-stacking architecture limitations. Accessibility input backends
and a coalesced volume-update prototype are separate ongoing work, excluded
from this acceptance checkpoint.


## November27 lunch follow-up

Visible guest refreshed to `59dbd3dd304c5c52`: supported Printers namespace and
queue management, My Computer/Control Panel rearrangement, corrected shortcut
overlay, and selected-label clipping correction. Full validation, native
comparison limits,355-unit-test run with two skips, live captures and checkpoints
are recorded in [delivery evidence](LUNCH_DELIVERY_2026-11-27.md). This does not
accept the Add Printer wizard, all Explorer view/menu parity, Desktop Themes or
the Easter eggs.


## November27 namespace and shortcut fidelity

Current visible release `70026f549a5d4525` adds original virtual-object drag/drop
shortcut offers, direct logical-secondary drop context, preserved grab offsets
and corrected32px desktop shortcut labels/selection/profile artwork. Actual
non-admin VM creation was verified.379 guest tests ran with one opt-in skip;
rendered and interaction regression groups completed with failures and
corrections preserved in the evidence. [Consolidated delivery and limits](NAMESPACE_SHORTCUT_FIDELITY_2026-11-27.md),
[native behavior](NAMESPACE_CROSSDROP_2026-11-27.md), and
[shortcut visuals](SHORTCUT_VISUAL_AUDIT_2026-11-27.md) separate measured regions
from whole-OS claims and describe Classic/IE4/configured-Plus coverage.

## Applet follow-up — 27 November 2026

Release `ecf12b033a5104fe` adds the working Desktop Themes wallpaper/pointers/
sounds subset and real create-only Add Printer workflow. Control Panel now has12
entries. Final-source guest units:426, one opt-in skip; a preceding full check-ui
pass and final affected-target reruns are recorded separately. Actual non-admin
UI effects, exact preference restoration and owned queue cleanup were verified.
Checkpoint `applets-printer-themes-ready-20261127` exists and was verified.
[Applet delivery](APPLET_DELIVERY_2026-11-27.md) records native regions, genuine
findings, known photo-preview discrepancy, unsupported controls and evidence.
This does not expand the original eight assignments into whole-OS acceptance.

## 10 December: Install/Uninstall delivery

Working registered-program installer and Control Panel icon deployed as `02684156b8f1e859`. 49 applet/service unit tests and 12 related route/preparation checks pass; 11 native full-sheet comparisons are exact. Real guest install/remove, cancellation with unchanged full inventory, and reopening were tested. Windows Setup/Have Disk/Startup Disk remain incomplete. Evidence, source-capture corrections and capability list: `reports/ADDREMOVE_DELIVERY_2026-12-10.md`.

## 10 December — Event Viewer retry and local Setup groundwork

Event Viewer prototype release70019b7e861fcd8b is deployed; its read-only broker
is active and Start→Run opens it. Two-size fixture checks verify search,
properties and adapter-failure/retry;54 event/source/package-service tests pass.
Fourteen local-DEB inspection/wizard-navigation model tests pass. A real Ubuntu
Vim Tiny DEB is readable by the normal guest on its desktop. Local-DEB installation
and the blue Setup UI are incomplete; native2000 visual acceptance is pending.
See `reports/EVENT_SETUP_PROGRESS_2026-12-10.md` for exact evidence and limitations.

DEB artwork follow-up: guest release3d1aeb328e8c69cc uses original staged setup
artwork for case-insensitive DEB filenames through the shared desktop/Explorer
association. Three unit regressions pass; raw desktop evidence is linked in
`reports/EVENT_SETUP_PROGRESS_2026-12-10.md`. Installation association remains pending.

Continued10December: Event Viewer severity/search UI passes at800/1280 and is
deployed in5922e787601b3571. Local-DEB staging/resolver now has a real guest
one-package Hello install simulation and a Vim no-op simulation; no software was
installed.31 DEB/icon/navigation tests pass. The local-DEB interactive installer
remains incomplete; see the progress report. Follow-on Display/clock/Explorer
queue is recorded in ADDREMOVE_NEXT_STEPS_2026-12-10.md.

## Local DEB Setup functional delivery — 10 December

The desktop/Explorer and Add/Remove package-file routes now share a working blue
Setup wizard. Installed packages offer Remove/Reinstall. Real guest installation,
actual same-version unpack/configure during reinstall and maintenance removal
passed;103 relevant unit/regression tests and two-size physical-input fixtures
pass. The first real reinstall test exposed the conflicting APT --no-upgrade flag;
that defect was corrected and a command regression added. Native installer
full-window pixel acceptance, version-changing upgrades and broader Advanced
options remain incomplete. No RTM/OSR1/Plus profile acceptance is inferred.
See reports/SETUP_WIZARD_DELIVERY_2026-12-10.md for evidence and limitations.

## Taskbar first slice and menu tracking — 10 December

DEB/shortcut icons are corrected in common file dialogs. Explorer open menus now
switch headings on hover and execute held-pointer commands on release; physical
XTest checks pass at800/1280 and120dpi. Existing File-menu/native Open-Save region
regressions pass. Taskbar Properties has working Show Clock/Auto hide, persistence,
clock double-click, Advanced and Clear Documents. Full context/drag behavior,
Always on top, small icons, shortcut Add/Remove and full-sheet visual gates remain
incomplete. See reports/TASKBAR_MENU_PROGRESS_2026-12-10.md for actual evidence.

## 11 December: Explorer menu gesture timing

See [menu timing regression](MENU_GESTURE_TIMING_2026-12-11.md). A reproduced
release-before-repaint race is fixed and deployed in guest `1a1576b59e47281a`.
Physical menu checks pass at two sizes and 120 dpi; 12 sealed IE4 pixel regions
remain unchanged. Classic/Plus timing parity and whole-suite acceptance are not
claimed.

## 11 December: Taskbar tab/compact-menu worktree progress

See [bounded evidence and remaining work](TASKBAR_FOCUS_COMPACT_PROGRESS_2026-12-11.md).
Four native IE4 tab-strip states and ten compact root-menu states compare exactly
at two sizes. Functional small-icons Apply/Cancel/persistence and physical tab
click tested locally. These changes are not deployed; Always on top remains
unimplemented and the active Taskbar Properties goal remains incomplete.

Taskbar follow-up: Always on top is now implemented locally through a shaped
X11 dock, with passing native and foreign-client stacking/input tests. Complete
checkbox region also matches IE4 exactly. Delivery and final acceptance remain
pending; see the same taskbar progress report for failures found and corrected.

Taskbar guest gate: candidate rejected after QEMU/X11 framebuffer discrepancy.
Test VM restored to1a1576b59e47281a; experimental ShadowFB setting removed.
Development changes retained. See taskbar progress report for failed attempts,
independent captures, verified snapshot and next diagnostic steps.

## 11 December: reusable focus gate and final taskbar Options delivery

See [FOCUS_WORKFLOW_2026-12-11.md](FOCUS_WORKFLOW_2026-12-11.md) for source,
actual guest release, exact named visual comparisons, physical input,
snapshot and unresolved scope. Six extended focus cases and thirteen taskbar
unit tests pass. A subsequent three-case quick gate includes expanded physical
arrow/wrap coverage. This accepts the requested Options/focus/context placement
slice, not the complete Programs wizard or all applets. The broader dirty
Themes import failure remains explicitly separate.

## 11 December: taskbar commands, shortcut customization and live-test fixes

See `reports/TASKBAR_FOLLOWUP_2026-12-11.md` for native geometry, source-selected
91 passing unit tests, isolated physical/visual gates, actual guest Add/launch/
restart/Remove, command captures, stale-Undo correction, Edit single separators,
verified snapshot and remaining incomplete capabilities. Visible release is
9e2b2071f316e8e8. This does not accept the whole Taskbar applet or all check-ui.


## 2026-12-16 — accessory menus and shared CPL activation

Delivered development release `8f80950494e2000e`. Calculator and Minesweeper use original private font/sprite assets and measured menus; exact match claims are limited to the states in their individual reports. Current focused unit run: 23 passing tests (Calculator engine/font and Minesweeper engine/assets). Production CPL activation at 800×600 and 1280×720 passes four caption/body focus+stack transitions, exactly-once tab action, idempotent controller and modal focus protection. No injected implementation is used by that gate.

Actual QEMU mouse input confirms Calculator Help dismissal followed by keyboard7, Minesweeper caption movement from (100,65) to (180,125), and Network/Keyboard click activation. The moved Minesweeper default160×239 matches the original IE4 OSR2.5 capture with0 differing pixels. Network launches through its Control Panel icon; unchanged OK and Cancel preserve independently measured addresses, routes, DNS and active connection identity. Evidence: `private/cpl-focus-delivery-20261216/guest-checks.json`, `mines-drag-pixels-valid.json`, production focus evidence in `private/cpl-activation-20261216/production-{800,1280}/`.

Incomplete: Calculator Scientific/WinHelp, unmeasured Minesweeper secondary dialogs, Network editing/secondary-backend acceptance and wireless. Shell canvas can cover accessory windows on folder activation; taskbar restores them. Start/Run foreground ownership requires its own change, informed by classic and IE4 native probes. RTM/OSR1 remain not_tested. Invalid covered-window crop evidence is retained and explicitly rejected. No laptop volume changes or new Network service activation were performed.


## 2026-12-16 — Network normal desktop effects

On release8f80950494e2000e, seven actual staticIPv4 dummy readbacks and122independent primary watcher samples pass through ordinary UID1001 GUI input. Includes persistence/reopen, restore, pendingCancel, invalidmask, unavailable-service failure and recovery. Temporary policy/service/adapter completely removed; primary baseline equal.10mock cleanup tests pass. See reports/NETWORK_NORMAL_DESKTOP_2026-12-16.md and private/network-normal-desktop-20261216/acceptance.json. No full Network, physical hardware, DHCP/DNS/Wireless or whole-dialog pixel acceptance is implied; no runtime or performance change claimed.


## 2026-12-16 — default Start Escape and inactive captions

Release2ac728998624758e retains taskbar focus only after explicit rootStart Escape in default always-on-top/non-autohide settings. Baseline incorrectly restored Calculator and typed7. Regression covers keyboard reopening, context return, outside click and semantic inactive text color; four grouped cases pass at800/1280, idle restack delta0. New native Plus capture confirms212inactive title glyphs must be192gray. Fixed shared TitleText/InactiveTitleText roles; six local and three actual-guest inactive wholeCalculator comparisons are0pixels; active actual default also0. Installed full source exactly equals tested candidate. See reports/START_CANCEL_FOCUS_FIX_2026-12-16.md and private/start-caption-final-20261216/. Non-default settings, full taskbar keyboard navigation and bounded folder menus/drag remain incomplete. Folder transport/lifecycle/scale prototype stays private and unreleased.


## 2026-12-17 — distinct window identity

Fixed value-equal window instances being confused during Close, cycling and selection ownership. Six new unit cases pass; 35 relevant tests pass against the pinned installed candidate. Owned XTest Close/Alt+Tab checks pass at800×600 and1280×720 using deliberate identical-model fixtures. No art or geometry changes; no new native parity claim. VM deployment remains pending. See reports/WINDOW_IDENTITY_2026-12-17.md.


## 2026-12-17 — small wins guest delivery

Releaseed0d368b13f71f72 delivers11new bounded recovery/input/filesystem corrections plus the previously committed window-identity fix.79related unit tests pass, including14new methods; two-size ownedXTest recovery checks and10actual UID1001 installed backend workflows pass. Complete exported source matches reviewed candidate after explicit0644 mode normalization. QMP Recycle Bin open/close and pointerStart/Escape smoke pass; CtrlEscape afterfolderclose remains unresolved. Verified recovery/working snapshots retained. No new native visual parity or complete applet claim. See reports/SMALL_WINS_2026-12-17.md.


## 2026-12-17 — second small-wins batch

Releasea8427feb2aa0fd18 delivers11bounded fixes across file/tree recovery, DateTime recovery, shared preference transactions/atomic saves, delayed Run clipboard ownership and independent taskbar hit boundaries.147related tests and22new tests on installed code as UID1001 pass without skips; crowded and sparse StartRun checks pass at800/1280. Actual guest mouse Run open/type/Escape/reopen-empty and Programs submenu pass; full installed source equals the six-module candidate. The universal Run arrow change was rejected by native classic/IE4 evidence and removed. No all-hotkey, full-applet or new visual-parity acceptance claim. Verified recovery/working checkpoints retained. See reports/MORE_SMALL_WINS_2026-12-17.md and reports/RUN_KEYBOARD_VARIANTS_2026-12-17.md.


## 2026-12-17 — Diagnostics optional-component pilot

Release `fae5d79b979ea424` binds Windows Setup → Diagnostics tools to a real optional Event Viewer package. Actual active non-admin desktop removal/reinstall, missing-payload launch refusal, open-viewer veto, child Cancel, native dependency Details, log retention and shell-restart persistence passed. Real reinstall exposed a local `file:` repository/cache failure; changing installer registration to `copy:` corrected it after audit-verified maintenance. Failed evidence is preserved. 195 targeted tests pass on the exact installed-source export with zero skips, alongside bounded two-size isolated input checks. Recovery and working VM snapshots are verified. Remaining Windows Setup bindings, Have Disk, Startup Disk, cross-profile full visual parity and foreign-client popup dismissal remain incomplete. See reports/WINDOWS_SETUP_INTEGRATION_2026-12-17.md.


## 2026-12-18 — internal Explorer system-menu fix

Build75c9896b0b08205f corrects the127×117 popup width, text origin, underlines, disabled emboss and frame corners; enables scoped system-menu mnemonics and disabled-row navigation; distinguishes mouse/keyboard opening and corrects maximized placement. All12 accepted native whole-popup states match exactly. Actual normal/maximized guest popup comparisons each have0/14859 differences with no masks.13 related unit methods and22 scoped physical assertions per viewport pass; GTK popup rasters remain unchanged. Complete installed source matches the frozen three-module candidate. Recovery and working checkpoints verified. VM USB input stalled after restart; selecting the existing VMware absolute adapter recovered delivery, without a permanent driver/power change. Desktop context-menu replay and missing IE4 mouse evidence remain held. See reports/EXPLORER_SYSTEM_MENU_2026-12-18.md.


## 18 December: desktop context and shared dialog delivery

Release a7737718ba4714ad delivers the bounded menu/input and modal-owner fixes. Forty-eight measured desktop-menu regions and twelve existing system-menu states remain exact; 102 primary and 28 additional isolated input checks pass. Eight integrated dialog workflows pass. Actual guest mapped/queued clicks deliver once and held drag-out cancels activation. General WM focus remains unqualified; New/Active Desktop children, shortcut wizard and overflow reachability remain incomplete. See reports/DESKTOP_CONTEXT_DELIVERY_2026-12-18.md for complete installed-source audit, snapshots, evidence and limits. This does not change whole-Control-Panel acceptance.


## 18 December: applet keyboard corrections

Release99a09cadaf3760ce corrects Date/Time Alt+A interception and Accessibility FilterKeys radio mnemonics. Physical owned-X11 checks pass both viewport sizes; actual StartRun/tab/radio/Cancel guest checks pass. No applet-complete or all-release claim is made. Details and remaining keyboard gates: reports/APPLET_KEYBOARD_DELIVERY_2026-12-18.md.


## 18 December: System tree, radio and Keyboard navigation

Current8414088e24dd3fd4 delivers the bounded System category/radio/queued-key and Keyboard native tab/modifier fixes. All149 installed hashes are verified with recovery/working snapshots. Native and actual guest evidence, exact regions, inherited-disabled command differences and remaining gaps are in reports/SYSTEM_KEYBOARD_DELIVERY_2026-12-18.md. No complete applet or release parity is claimed.


## 18 December: Run, Regional navigation and focus delivery

Release6981203218213665 passes the scoped Run, popup-origin/caption and
close-focus gates. All161 installed source hashes match; actual guest Cancel
preserves Regional preferences and a working checkpoint is verified. The native
CPL taskbar audit found remaining membership/selection differences; no whole-
applet or release parity is claimed. See
reports/RUN_REGIONAL_FOCUS_DELIVERY_2026-12-18.md for exact counts and limits.


## 18 December: Add Fonts and session preservation

Release96d4b156f53ff1a0 delivers bounded native-style Add Fonts workflows,
correcting a discovered733→552 face-loss defect before acceptance. Actual
copy/link/removal retain the Windows collections (733→734→733), decline is
non-destructive, all163 installed source hashes/modes match and the working
checkpoint is verified. Fonts remains incomplete. Full evidence and capability
limits: reports/ADD_FONTS_DELIVERY_2026-12-18.md.


## 18 December: bounded Keyboard edit delivery

Release9bd3ece629d6dacf delivers measured access keys, caret/text alignment,
plain Edit clipboard semantics and linear viewport painting. All163 installed
source hashes/modes match and a working checkpoint is verified.18 Control Panel
suites,246 primary and42 predictive full native comparisons pass. The separate
42-frame native selection-history raster series remains unaccepted, along with
other whole-applet capabilities. See reports/KEYBOARD_EDIT_DELIVERY_2026-12-18.md.

## December18 filesystem Edit checkpoint

The bounded native filesystem menu increment and actual guest transfer results
are recorded in [the delivery report](EXPLORER_EDIT_DELIVERY_2026-12-18.md).
14 unit tests and71 physical checks at each of two resolutions pass. IE4/Plus
popup states match exactly under aligned cursor conditions; Classic placement
and three cursor states remain discrepant. Hidden-file Select All warning,
address-editor menu and real Undo remain open. This does not accept Explorer
or any entire Windows release profile.

## December18 Control Panel transport held checkpoint

[The held transport report](CPL_SURFACE_HOLD_2026-12-18.md) records fixed
input-grab/owner/listener defects and passing bounded169-file checks. The
candidate is not deployed: cross-window drag/drop/ghost/occlusion is a required
release gate. Prior P1 Computer fixtures that imported the wrong source are
explicitly unqualified. No complete applet/profile acceptance follows.

## December18 file-drag source delivery

[The source-guard delivery](FILE_DRAG_SOURCE_DELIVERY_2026-12-18.md) fixes
unintended file moves after held keyboard/navigation/owner closure and stale
release repaint.12unit tests,72 physical hook cases and actual guest bytes/
preferences pass within scope. Current165-file guest is86e2ebd6772100fb with
a verified working checkpoint. No whole-applet/native drag policy acceptance.

## December18 Desktop Themes live Colors increment

See [bounded delivery and evidence](DESKTOP_THEME_COLORS_2026-12-18.md).
Guest eb43dd94bcc55aa2 and working checkpoint verified; whole Themes applet
remains incomplete. Colors-only effects, Save/Delete/Cancel and165 installed
source files checked. No cross-release or complete DPI acceptance.

## December19 caption/task input delivery and complete stock preview matrix

[Canvas R2](CANVAS_ACTIVATION_2026-12-19.md) is deployed as509d60525fa74342,
including the live-discovered rapid-click regression fix and verified recovery
checkpoint. [All-theme preview comparison](THEME_PREVIEW_MATRIX_2026-12-19.md)
records current0/13 and separate recovered private52/52 exact stock samples.
The private renderer is held for component toggles and remaining applet gates;
no whole Themes, desktop font/metric or release-profile acceptance follows.


## Theme event preservation — 19 December 2026

Three previously dropped Plus! sound aliases now survive staging and backend loading. Ten new tests pass; a separate frozen-source run passed 141 existing regressions. Existing assignments and WAV bytes are preserved. Playback and user-VM delivery remain unaccepted. See [scoped evidence](THEME_SOUND_EVENTS_2026-12-19.md).


## Live theme font prototype — 19 December 2026

Original GDI record lookup corrects the measured bitmap-strike and FreeType differences in a private candidate. Six focused tests,576 exact whole-text samples and the existing both-viewport Themes preview/dialog gates pass. Independent review and actual desktop Apply/layout/restart gates remain; no user-VM deployment or complete applet acceptance. See [live-font evidence](THEME_LIVE_FONTS_2026-12-19.md).


## Themes live routing and font-core review — 19 December 2026

Shared optional native-font core and10 portable regressions are published;17 existing appearance tests pass. A separately held v7 fixes caption/icon font routing,32 native label areas and6 actual GDK caption slices. Independent discovery caught and corrected startup, catalog qualification, cache and long-label regressions. Full applet/desktop Apply and user-VM delivery remain incomplete. See [scoped acceptance](THEME_LIVE_ROUTING_2026-12-19.md).


Themes font-core follow-up: an additional40,001-byte nested catalog exposed a startup RecursionError below the size limit. Qualification now runs before parsing. Eleven portable tests and the real startup recovery probe pass; user VM unchanged. See the follow-up in [live-routing evidence](THEME_LIVE_ROUTING_2026-12-19.md).


Fresh-scroll default correction: independently measured classic/IE4 values16 now initialize new sessions, while saved/preset13 values remain13. Eighteen appearance tests and V10 both-size preview/dialog gates pass. This does not accept other metrics, themed desktop colors/history or user-VM delivery. See [fresh-session evidence](THEME_LIVE_ROUTING_2026-12-19.md).


## Themes combined post-merge gates —19 December2026

See [combined gates](THEME_COMBINED_GATES_2026-12-19.md): private187-source candidate passed49-font/588-label proof,59 affected regressions, four catalog compatibility gates and7 reader boundary cases. Both-size13-preset color and11-state history input sequences pass;22 native specimen comparisons and6 Current fullwindows are exact. Remaining fullwindow saver differences, failed obsolete error-fixture assertion, generic wallpaper and actual guest delivery are explicitly held. Themes is not complete; the user VM has not been replaced.


## Themes actual guest QA —19 December2026

[Guest validation](THEMES_GUEST_QA_2026-12-19.md) records QA releasef6af7c94d843ded1, full187/2991 verification, exact pending Nature specimen under matched conditions, all-eight Apply, actual Wine saver and native theme saves. Fullscreen taskbar overlap and unthemed Save frame remain product defects. The previous build is checkpointed; this is not final Themes acceptance.


## Fullscreen saver taskbar correction —19 December2026

[Ownership correction](SCREENSAVER_TASKBAR_LAYER_2026-12-19.md) adds16 regressions and passes147 existing/new tests, both-size25-state X11 suites and focus/task regressions. The corrected source still needs real Wine guest replay and native fullscreen evidence. No whole-applet acceptance.


## Themes delivered saver fix and release guard —19 December2026

The user VM now runs `8f0814011e917d3c`:166 reviewed source files, all2817 assets unchanged, all12 top-level preferences unchanged. The two-file fullscreen saver fix passes147 regressions and both-size focus/task suites. Actual Wine Nature at800×600 hides the taskbar, exits on Escape and restores owner keyboard input. A working checkpoint is verified. Ten source-archive regressions prevent stale bytecode and unreviewed files from entering a delivery. See [saver delivery](SCREENSAVER_TASKBAR_LAYER_2026-12-19.md) and [release guard](THEMES_RELEASE_GUARDS_2026-12-19.md).

Themes remains incomplete. The newer file-dialog candidate has exact recorded states but still needs remaining behavior and guest integration. Original Plus reference Apply testing was interrupted by a host QEMU crash; recovery is running with58 cursor-only differing pixels, so full-frame restoration is held. See [incident evidence](PLUS_REFERENCE_RECOVERY_2026-12-19.md). No RTM/OSR1 acceptance is inferred.


## Themes dialog combined validation —19 December2026

The private189-source/2993-asset candidate matches57 List/Details/filename states and8 additional default/Nature dialogs at each of800×600 and1280×720, with17 file/Details workflow groups per viewport. A discovered stale bundle count is rejected by the new11-test asset-inventory guard; corrected metadata is a separate preserved successor. Setup reproduction, remaining UI states and guest delivery remain held. See [scoped integration evidence](THEMES_DIALOG_INTEGRATION_2026-12-19.md).


## Real eight-component Themes matrix —19 December2026

[Guest milestone](THEMES_EIGHT_COMPONENT_QA_2026-12-19.md): visible candidate `2a39249c2268c4be` has192 source/2993 assets. Actual UID1001 guest passes30 distinct customization workflows at800×600 with all eight providers, including real Wine prefix/configuration and natural idle routing; saver presentation rendering is a separate gate. Seven-provider host runs pass30 at each size with selected-effect/no-op guards. Actual QMP Save As survives a session restart and Other reopen; Delete No/Yes work. Larger guest resolution, final cleanup/readback and source-promotion audit remain in progress. Themes/full Control Panel parity is not accepted.


### 19 December — durable Themes QA and measured desktop label width

The separate1280×720 eight-provider rerun finishes30 distinct scenarios/30 unique payloads with durable child exit0 with a durable tested-child exit record; all12 user preference files unchanged. The earlier143 run remains a preserved held attempt, not retroactively accepted. Desktop-only label capacity71 corrects a native-measured shortcut wrapping defect; eight fresh plus32 retained native label regions are exact. Source regression checks pass11/11. Prepared V21 integration passes144 units with one licensed-font skip; guest/activation acceptance remains pending. Details and evidence are in `THEMES_EIGHT_COMPONENT_QA_2026-12-19.md` and `DESKTOP_LABELS_2026-12-19.md`. These scoped results do not establish whole Themes, desktop or Control Panel parity.

## Desktop Themes file dividers, 19 December 2026

[The divider check](THEME_FILE_DIVIDER_2026-12-19.md) covers the Details header in Save Theme and Open. The hosted Linux candidate matched all 144 measured cursor images and hotspots at both sizes. Name and Size can collapse to zero and reopen by dragging. Complete window comparisons still show differences in narrow labels, retained text after resizing, and the contents of Linux folders. These changes have no development guest acceptance yet.


### 19 December — V21 actual guest delivery

V21 `f0cdf21567009707` is active:192source/2995assets, retained newer file-operation API, measured desktop71 label width and control-owned Details divider pointers. Before activation, the real non-admin800 matrix passed30 distinct eight-provider Themes workflows with durable exit0. Actual visible QMP drag collapses Name to zero, reopens it and returns keyboard focus correctly through Escape/Tab; exact source/art inventories and12 original preference files are unchanged. Verified before and working checkpoints are preserved. See `THEMES_EIGHT_COMPONENT_QA_2026-12-19.md`; native collapsed/narrow full-window discrepancies and incomplete Display body/theme migration remain explicit. No whole-applet or all-profile acceptance is asserted.

### 19 December — Display role setup

[Display role setup](DISPLAY_ROLE_SETUP_2026-12-19.md) reproduced four stock frames and all nine private role assets. Two independent additions to the verified V21 bundle matched across 3,004 files. The setup checks rejected each altered input and restored damaged cache outputs. This covers the IE4 calibration and asset delivery path only. Display behavior and full installation still require their own checks.


## V25 delivered increment — 19 December 2026

The visible non-admin test VM now runs release9b1fc41305e526fc (193 runtime source files,3004 assets). Final byte/mode inventories match, no runtime bytecode is present, and all12 user preference files remain unchanged. The running working checkpoint `themes-v25-validated-20261219` was verified in3.92seconds.

Display bodies now use measured semantic colors and preserve applet-creation/page-entry color lifetimes. Reopening an existing Display window preserves pending edits; failed tray launches cannot change its tab. Actual V24 guest checks cover body/lifetime at800×600 and1280×720, two native missing-section imports with real rollback/retry, and malformed-file recovery. V25 fixes Run pointer hit-record unpacking and focus handoff;33 actual input checks pass at each guest size, including zero-event-time focus races. Visible keyboard and pointer launches activate Display, and pointer Cancel closes it.

The selected public suite has391 tests:384 pass,3 explicit private-media skips,4 expected failures documenting measured native import gaps. These are not whole-project totals. Current pinned V24 preview evidence is56/56 exact393×333 regions; it does not establish complete applied-desktop parity. Native calibration gives20 full windows exact and4 larger Settings windows differing only in the recorded resolution-data area. See DISPLAY_BODY_COLORS, RUN_FOCUS, THEME_PARTIAL_IMPORT and THEME_PREVIEW_MATRIX reports dated2026-12-19.

Themes remains incomplete: four native partial-import behaviors, named workflow-plan coverage, arbitrary wallpaper/device color realization, full font ownership/non-ASCII, per-saver presentation and actual audio playback still require acceptance. RTM/SP1/OSR1 evidence is not inherited from prepared OSR2.5 configurations. Older collected systemd units cannot independently corroborate exits: only durable child records support those runs. New retained units were verified before exact owned-unit cleanup.


### V26 partial-field completion increment

V26 b8177f4e7f76d100 is active with193 source/3004 assets; this changes only theme_import.py from V25. The four expected native import gaps reported above are now corrected and ordinary passing tests: missing Desktop, empty Cursors, omitted Arrow and omitted known AppEvents. All225 selected theme unit tests pass; the11 partial-import tests detect6 failures/errors against V25. Six actual non-admin guest workflows at each800×600/1280×720 pass actual effects, Cancel/reopen, real provider rollback after injected ENOSPC and retry. Source/art inventories and12 original preferences remain unchanged. See THEME_PARTIAL_IMPORT_2026-12-19.md and private/theme-partial-fields-implementation-20261219/final-r3. These counts are scoped suites/scenarios, not whole-project or full-applet acceptance. Themes and broader Control Panel parity remain incomplete. No new runtime dependencies or artwork.

V26 visible gate correction: final screenshot inspection found desktop/taskbar paint loss following Display close, corroborated by X11 root pixels. The same defect reproduces on restored V25; Run open/cancel restores paint. V25 remains active and V26 promotion is held. The checkpoint with validated in its name is not accepted as a working visual checkpoint. Importer unit/isolated guest evidence remains valid within its recorded scope; shared paint failure is next priority.


### V26 gate reclassification and verified input

The preceding redraw-failure interpretation is falsified by raw PNG comparisons: the allegedly missing icon/Start regions are0 pixels different from pre-change, and isolated before/after captures have identical complete hashes. No rendering fix is delivered. A real QMP vmmouse routing problem is verified; explicit USB tablet selection and actual X11 coordinate readback now qualify visible pointer Run OK and Display Cancel. V26 is active again with193/3004 inventories intact and12 original preferences unchanged. New pointer-selection tooling has5 passing units; the225 theme units and12 isolated guest partial-theme scenarios remain passing. See QMP_INPUT_VALIDATION_2026-12-19.md. Earlier checkpoints/incorrect interpretations remain preserved; Themes still incomplete.


### V26 sound transport and installer dependency gap

ActualUID1001 unmodified SoundPlayer/pw-play passes4 private-graph transport cases: PCM16, originalPCM8, PlusMSADPCM natural completion and controlledStop. Captured/source correlations are0.990876/0.897287/0.999771/0.999983; Stop3.32ms is a backend measurement. No physical speakers or host volume involved. All owned processes ended,193/3004 inventories and12 original preference files remain unchanged. Three new audio-manifest tests plus five installer guard regressions pass. The new audio group captures the previously undeclared existing runtime dependencies; APT simulation needs0 installations/removals. GUI Play/Stop/error/retry and default session routing remain unaccepted. Details and limitations: SOUND_TRANSPORT_2026-12-19.md.


### Themes sound preview GUI acceptance

On unchanged V26,11 flows pass at each800×600/1280×720 (9 XTest pointer/keyboard and2direct owner teardown, one held-button).56 screenshots, actual kernel peer/process identities, captured source-correlated audio, natural completion, Stop/selection/tab/close cleanup, native error/retry and X11 focus are preserved. Nine QA-oracle/primary-player units pass. The initial failed sound correlation is a corrected alignment-oracle false negative, not a production sound defect. Live USB/QMP separately verifies preview navigation/unassigned playback/close; positive sound is isolated from normal speakers. Runtime193/3004 and12 user preferences stay unchanged. Reusable audio checker and optional dependency profile are documented; current APT cannot locate xvfb, so provided-tool success is not clean installer acceptance. See THEME_SOUND_PREVIEW_QA_2026-12-19.md. Whole Themes/Control Panel and new native pixel/profile acceptance remain incomplete.

### Native Themes keyboard discovery

The Plus95 OSR2.5 preview keeps Close alive while Space is held and closes on release; current Win95LX destroys it on key-down. This defect is not fixed or accepted yet. Two mistaken Play-target traversals were inspected and excluded: they focused Close and the filename edit. Native VM checkpoint restoration is verified0 pixel differences with identical media and original paused state. See THEME_PREVIEW_KEYBOARD_NATIVE_2026-12-19.md for evidence and the concrete next regression/fix gate. No runtime/source change.

Themes Close candidate passes14 actual guest input runs (7 workflows at2 sizes),36 captures,21 selected units. Pressed-state feedback is corrected but80 exact button focus pixels remain wrong, so delivery is held. See THEME_PREVIEW_KEYBOARD_NATIVE_2026-12-19.md. Reference restoration metadata records initially running; earlier paused wording was an intermediate-state interpretation.

Themes Close follow-up resolves the80 focus pixels:8 exact75x23 comparisons now0 differences (native800 Plus source;4 states at2 Linux sizes). Actual guest7 workflows per size pass/52 captures;245 selected Themes units pass. Candidate remains off visible V26 pending remaining profile/full-window/physical-input gates. Detailed scope: THEME_PREVIEW_KEYBOARD_NATIVE_2026-12-19.md.

V27 4f240a1e2b87ff2a delivered: native-release Close timing and dotted/pressed raster. Exact V26 source baseline+one file,193/3004 inventories and12 preferences unchanged.21 full guest runs/7 workflows at3 sizes pass;12 named stock-button comparisons and3 visible states are0 pixels. Native1280x1024 is matched; unsupported native720 is documented. Earlier ancestor-based Close QA is superseded by source-pinned V8. Native profiles/CPL/modes and verified checkpoints are linked in THEME_PREVIEW_KEYBOARD_NATIVE_2026-12-19.md.245 selected Themes units pass; whole Themes/Control Panel remain incomplete.

Embedded monitor prototype: actual Wine Starfield/Nature parented into Gtk.Socket, then XComposite/Cairo composition reuses the existing device palette conversion. Settled native Nature monitor matches0/17024 live pixels; Starfield frame changes are confined to the target. Both host/SCR exits0, owner focus preserved,119 selected saver tests pass. V27 unchanged. Product ownership, compositor coexistence, failure teardown and remaining engines still pending. See SCREENSAVER_EMBEDDING_2026-12-19.md; no full applet acceptance.

Preview session backend: one lease now spans parent and SCR startup/cleanup.22 new lifecycle contracts and164 existing selected tests pass (186 total). Real startup-failure, natural-close and failed-stop/retry workflows pass at800/1280 with competing owners blocked; composed Nature stays0/17024 native pixels. This is an isolated candidate, not new Display registration; V27 and12 preferences unchanged. See SCREENSAVER_PREVIEW_SESSION_2026-12-19.md for actual exits (including controlled-15), source identity and remaining UI/compositor gates.

Parent controller candidate: unique IPC/off-screen NOACTIVATE, atomic ready and heartbeat watchdog.200 selected controller/saver tests pass;6 real workflows at each800/1280 pass,24 captures. Sampled startup focus stays GTK,4 framebuffer boundary comparisons and2 Nature monitor comparisons are0 pixels. Timer-allocation fault/no renderer and cancellation/stop recovery are covered; literal process crash, normal compositor/taskbar and Display registration remain pending. V27/12 preferences unchanged. See SCREENSAVER_PARENT_CONTROLLER_2026-12-19.md.

### Themes priority change and preset consumer regression — 19 December 2026

At the user's request, embedded saver preview is parked with a committed handoff. All13 shipped Themes presets now have a reusable seven-provider real chooser/Apply check at800×600 and1280×720 (26 runs,130 captures). This discovered an address-bar icon consumer that ignored live theme assignments. A scoped candidate fixes explicit overrides while preserving the native stock address icon;120 selected units pass, two new regressions fail on V27, and the stronger real guest oracle fails on the old renderer. All26 selected-icon cells match the expected composition; default cell is unchanged0 pixels. Original themed native anchoring remains a promotion gate, so the visible VM stays V27 and12 preferences remain unchanged. Toolbar/address gray artwork, full applied desktop/font/metric/native preset comparisons remain unfinished. These are not full Themes acceptance or native screenshot identity claims. See THEME_PRESETS_APPLY_2026-12-19.md for hashes, failures, rejected stock regression, timings and next work.


### Native Themes icon gate corrected the previous assumption

Original Plus95 Icons-only Apply changes desktop icons but leaves existing and fresh My Computer window icons stock. The prior address replacement candidate and its selected-icon oracle are withdrawn. A corrected desktop/window ownership helper retains stock caption/task/status icons and the original address frame;124 selected units pass. Initial real guest checks cover13 presets, two sizes and two component masks (52 runs/208 expected-composition cells); a stronger final fixture adds unselected-component preservation. IE4 caption/address native crops are exact; the prepared Plus stock icon has an unresolved one-pixel offset (86/100 pixel differences), so promotion remains held and the visible VM stays V27. Three independent full-width color-calibration profiles restored0 and prepare the next toolbar/address binding. See THEME_WINDOW_ICON_OWNERSHIP_2026-12-19.md.

### Explorer theme bands — implemented candidate, 19 December 2026

Twenty source-bound toolbar/address pieces now use semantic colors, with cached palette/width surfaces, protected repeated-strip coverage and a corrected clipped-label paint order. Actual Nature toolbar improves21,794→0 pixels (504×46, no masks); address-right24×26 is also exact. The reusable native gate passes22 regions and detects16 failures on V27.207 selected unit/cache/installer tests pass;13 presets across two sizes and three input scopes give78 runs/1,014 captures, including physical maximize/restore, keyboard Control Panel and pointer Up/Back. Normal-user12 preferences remain unchanged. Setup stages21 role files with no new packages/services; declared consumer-code cache dependencies are now enforced. Candidate194 source/3025 assets is not activated while the known Plus stock-icon discrepancy and final delivery gates remain open. Full Themes/Control Panel/profile acceptance is not claimed. See THEME_EXPLORER_BANDS_2026-12-19.md for hashes, rejected packaging/context attempts, exact scopes and next work.

## Themes appearance recovery — 19 December 2026

Corrected a reproduced font/metric rollback defect under failed redraw callbacks. Seven new regressions and260 selected Themes tests pass;4 actual guest fault/retry scenarios pass at each800×600/1280×720 with24 captures. The22 named native band regions remain exact. Full evidence, old-source failures, initial fixture failure and authoritative-state limits are in [the recovery report](THEME_APPEARANCE_RECOVERY_2026-12-19.md). V27 remains active; no whole-app acceptance or new delivered release is claimed. Screen saver preview remains deferred.

## Themes caption geometry — 19 December 2026

Corrected the normal-window caption commands’ one-pixel offset using shared paint/input rectangles.10 new and260 existing Themes unit tests pass;24 native primitive regions and12 actual guest command regions are exact. Six real command-edge workflows pass at each800×600/1280×720. The larger Golden Era caption is measured/qualified as a primitive; full client sizing and icon realization remain incomplete. See [caption geometry evidence](THEME_CAPTION_GEOMETRY_2026-12-19.md), including the rejected stale-binary probe attempt. V27 remains active; no full-app parity or new release is claimed.

## 19 December: Themes caption icon planes

Shared native AND/XOR sprite and pinned regression gate saved. 158/158 native regions and six complete GTK caption bands exact; visible VM unchanged. Themes incomplete; saver preview deferred. Remaining live layout/profile binding and evidence limits: [report](THEME_ICON_PLANES_2026-12-19.md).

### Themes client allocation gate

Added executed-renderer vs original HWND geometry regression. Stock/Fonts-only pass; Metrics-only and combined Fonts+Metrics fail. Two new native isolated Apply/reopen runs restore0pixel differences and equal media. Evidence and exact remaining offsets: [Themes report](THEME_ICON_PLANES_2026-12-19.md). This is a held migration gate, not a new accepted applet or VM release.


## 19 December: Themes Explorer band consumer

Shared IE4 layout and renderer consumption saved: six explicit-native viewport cases match independent HWND bounds, including Nature toolbar wrapping; fixed-height mutation fails the hold-out.349 selected unit tests and22 existing named raster regions pass. Seven new original-VM runs restore0pixels/equal media/running; two diagnostic mistakes are rejected and preserved. The live/default geometry gate still fails2of4, so no applet completion or VM promotion is claimed. [Detailed acceptance and remaining work](THEME_EXPLORER_LAYOUT_2026-12-19.md).


## 19 December: Explorer/control font extension

Twelve measured requests added without changing the53base records.448 whole strings and42native framebuffer regions match. Actual FontLibrary/Painter passes42/42 on host and UID1001 guest; old catalog4/42 with5,891differing pixels.420 selected unit tests pass.19current preference files/modes and visible V27 release remain unchanged; no full Themes/UI/input or new VM deployment acceptance. [Evidence, setup and next binding work](THEME_EXPLORER_FONTS_2026-12-19.md).


## 19December: prepared Explorer fonts and V28 user test delivery

Native26-state Plus font ownership/button-plan gate passes156 checks; one missing italic request is independently qualified by32 whole strings and3 framebuffer regions. The66 catalog preserves all65 predecessors, and the legacy stager remains byte-identical.384 selected unit tests pass; default-width and missing-italic negatives fail as intended. Provisional allocations still match8/26 and are not wired live.

User-authorized test release4939c5d652850654 is active with198 source/3038 assets. Native band/caption gates pass22/24 regions respectively; actual normal guest26 preset runs and12 caption workflows pass at two sizes. All30 config entries match promotion-time state, and verified before/working checkpoints exist. Full Themes/app parity is not accepted. Web View/app body and all33 app/shared GUI theme audits are explicit remaining work. Reports: THEME_EXPLORER_FONT_OWNERSHIP_2026-12-19.md; THEME_TEST_BUILD_V28_2026-12-19.md.


### Theme inheritance skill and coverage guard

Added the automatically discoverable `win95lx-themes` skill, installed under the host skills directory and versioned in .agents/skills/win95lx-themes/SKILL.md. AGENTS.md routes all visible UI changes to it. The coverage guard inventories33 current GUI modules, caught six missing shared entry points in the initial27-app index, and has six meaningful regressions for omitted windows/dialogs/factories, unsupported statuses and redirected sources. `check-theme-consumers` participates in check-ui. The guard does not accept pixels or theme effects; every consumer still needs native/live evidence. Both skill copies validate.


### WordPad theme audit: failed baseline

Original and actual V28 guest WordPad captured at matched600×411 bounds with the same Dangerous Creatures color/font/metric records. Existing, repainted and fresh Linux windows retain stock styling; full unmasked comparison fails222,341/246,600pixels. The native capture completes and restores0pixels/equal media/running. A fixture's raw-theme icon-spacing assumption is rejected; the corrected comparison uses native readback. This is failure evidence and next work, not an accepted feature. See THEME_WORDPAD_AUDIT_2026-12-19.md and config/wordpad-themed-reference.json.

### Control Panel Web View background candidate,19 December2026

Two native-qualified background planes integrated in the candidate;24 initial/held-out region comparisons and103 relevant unit tests pass. No full-window/guest promotion acceptance yet. See THEME_WEBVIEW_BACKGROUND_GATE_2026-12-19.md.

V29 incremental delivery:Control Panel Web View background fix active in test VM;52 actual guest background checks pass across13 presets/two sizes.30 configuration entries preserved. See THEME_TEST_BUILD_V29_2026-12-19.md; remaining consumer failures are not accepted.

### My Computer background profile candidate

24 exact native region comparisons and97 relevant tests pass for separate prepared IE4/Plus artwork indexes. Guest promotion pending; V29 remains active. See THEME_MYCOMPUTER_BACKGROUND_PROFILES_2026-12-19.md.

V30 incremental delivery:My Computer background fix active;both prepared artifact candidates pass actual guest13-preset/dual-resolution checks,208 background-region checks (496652 pixels),32 config entries preserved. See THEME_TEST_BUILD_V30_2026-12-19.md. Full product/app acceptance remains incomplete.

### Shared accessory caption candidate

168 scoped guest color/focus/fresh cases pass for Notepad,WordPad,Minesweeper at two sizes;36 unit tests pass. Calculator needs authenticated graphical-session validation. Candidate held;V30 remains active. See THEME_ACCESSORY_CAPTION_2026-12-19.md for rejected fixture runs and limits.

V31 delivered:shared accessory caption color/coverage/refresh passes280 authenticated guest cases across five apps and37 relevant unit tests.31 config entries preserved. Full app/theme parity is incomplete;host check-ui lacks production bundle. See THEME_TEST_BUILD_V31_2026-12-19.md.

Themes Visuals audit: original Plus Current/named selections distinguish native blank wallpaper/saver picture states from a reproduced missing stock Network Neighborhood icon. Candidate cache/default fix has two demonstrated negative regressions and35 related passing units; guest promotion held. See THEME_VISUALS_AUDIT_2026-12-19.md for restoration, failed attempts, diagnostic1401-pixel delta and remaining work.

V32 delivered stock Network Neighborhood default/reset to normal test VM;36 relevant units,48 isolated guest row/input cases and actual USB/Run route. Native800 stock picture78×62 exact,zero/4836pixels;31 settings entries unchanged. Both checkpoints verified. Whole Visuals/Themes remains incomplete; missing16px stock art and filename/focus gates open. See THEME_TEST_BUILD_V32_2026-12-19.md and THEME_VISUALS_AUDIT_2026-12-19.md.

Small Network Neighborhood artwork:original16px variants now prepared independently for classic/IE4/Plus; source exports explain one-pixel profile difference. Nine native regions exact,zero/5184pixels;84 relevant tests pass; output reproduction exact. New bundle/guest gate pending,V32 remains visible. See NAMESPACE_SMALL_ICON_PROFILES_2026-12-19.md.

V33 delivered profile-specific16px setup artwork and repaired independently verified inherited manifest bindings.198 source unchanged,3047 assets,31 settings preserved.97 relevant units,48 guest row/input cases,12 exact16px Painter regions (larger viewport fixed-raster scope only); full schema2 host/guest inventory passes3046records. Before/working checkpoints verified. Themes remains incomplete. See THEME_TEST_BUILD_V33_2026-12-19.md.

V34 delivered native Visuals solid black focus frame;39 units,216 guest row/input cases,26 preset edge checks,16 exact list regions plus normal USB desktop crop. Initial no-frame interpretation was disproved and held before release.31 settings preserved;both checkpoints verified. Static-label roles and filenames remain open. See THEME_VISUALS_FOCUS_2026-12-19.md and THEME_TEST_BUILD_V34_2026-12-19.md.


V35 delivered nine Themes preview WindowText label roles and teardown-safe live repaint.47 units;216 actual guest row/input cases,108 page-label checks,all13 color presets/two sizes,live changes/rollback on three pages.90 exact label regions plus16 list regressions and normal USB desktop checks pass.31 settings preserved;two snapshots verified. Initial missing-listener failure, tooltip interference and anomalous native paint capture preserved;two repeated native sessions qualify the stable edge. Whole Themes remains incomplete; see THEME_PREVIEW_LABELS_2026-12-19.md.


Default-theme asset cause identified: preparation erased DEFAULT.THM's four COOL.DLL associations. Candidate now retains original32/16px pairs;58 targeted units pass and four32px native regions match exactly.16px/full bundle/Apply/filename gates pending,V35 remains live. A rejected model fallback passed24 guest row cases but failed empty-bin pixels and was removed. Suspected main clipping was disproved by full-frame decoded equality; no workaround. See THEME_DEFAULT_ICONS_2026-12-19.md.


V36 delivered original Windows Default16/32px icon bindings and native filename spelling.70 targeted units;216 guest row/input cases,108 label-page checks;actual Apply/Cancel/custom reset,reopen/new Shell persistence at800/1280.24 whole344x400 Visuals windows/3,302,400pixels exact,plus24 native two-size/icon-background regions/15,360pixels. Complete3055-file seed-based bundle reproduced exactly;full inherited provenance passes.31 settings unchanged,normal USB/Run route and both snapshots verified. Corrected two fixture assumptions/lifetime issues without changing product chooser semantics. Whole Themes and Current provenance remain incomplete. See THEME_TEST_BUILD_V36_2026-12-19.md.

Current resource follow-up:13 native factory Apply/reopen scenes,78 rows and52 original source bindings qualified;independent312 Win32 icon regions exact,199680pixels.98 focused units pass. Factory-picture diagnostic was disproved as a runtime defect:V36 already selects native4bpp previews in256-color mode;seven regressions now protect this without changing desktop assignments. Current-name candidate remains undelivered pending actual guest/full-window gates;V36 remains available. See THEME_CURRENT_RESOURCES_2026-12-19.md.

Current candidate guest gate held by host storage exhaustion:QMP independently reported I/O nospace. Test was stopped,V36 resumed and user settings verified unchanged;no acceptance/release claimed. All snapshots preserved;read-only cleanup proposal lists12 superseded V30–V35 snapshots. See THEME_CURRENT_RESOURCES_2026-12-19.md.

Saved Current frames uncovered13filename-scroll failures among72windows;native Edit permits290pixels versus288used. Scoped painter correction passes72host diagnostic composites exactly/9907200pixels;not new guest or workflow acceptance.109focused tests pass,including7host-capacity checks. Original preview ES_READONLY verified78states;manual customization paths remain separate incomplete acceptance. Storage hold and snapshot approval pending. See THEME_CURRENT_RESOURCES_2026-12-19.md.

Themes preview label inventory now has a native-source guard:all14pointer,20sound and6visual labels/counts match pinned original THEMES.EXE.11new guard tests plus8existing resource/dialog tests pass;real label mutation rejected. No order,animation,playback,guest-input or whole-page acceptance inferred. Original PLUSTAB templates separately inventoried for the missing manual-icon page. V36 and snapshots unchanged;storage hold remains. See THEME_CURRENT_RESOURCES_2026-12-19.md.

Sounds preview audit:166assigned original WAVs pass metadata/picture decoding,162embedded pictures;source bytes/full provenance verified.38sound-related tests pass,including4real silent-process lifecycle tests. A mock-only termination-race proposal was disproved and rejected;no runtime fix claimed. Audible/native/guest playback checks remain held for storage. See THEME_CURRENT_RESOURCES_2026-12-19.md.

Storage hold resolved:approved12V30–V35snapshot deletion verified;100other development snapshots and all original reference media/snapshot lists preserved. Combined user cleanup leaves about120GiB free. Corrected candidate2 frozen. Full guest reruns exposed a no-server wineserver-k=1 fixture assumption;real guest diagnostic and8helper tests qualify narrow fix. Product runtime unchanged;v7full matrix pending. See THEME_CURRENT_RESOURCES_2026-12-19.md.

V37 f0b8b042f95314a9 delivered:Current original resource labels and290pxfilename viewport.135targeted units;156Current+24named-default fullwindows exact/24768000pixels;actualApply/reopen/cancellation/reset/persistence. Normal USB/Run window exact,198source/3055assets and31preferences unchanged;both checkpoints verified.21actualguest modes (20modern+800),pointer-opened Start and fixed implementation-menu pixels pass;original mode restored. Theme-dialog,DPI/fractional/hardware andPlus lifecycle remain incomplete. Root resolution-driver.pyc contamination caught,preserved/removed specifically,and-B fixverified. See THEME_TEST_BUILD_V37_2026-12-19.md.


Themes dialogs: V37 passes126 implementation-baseline full-window states at21modes with settings/files unchanged. Shared FileDialog AltF4 Cancel candidate has5unit regressions,5original native cancellation cases and8isolated guest cases including edited filename/list focus; full asset provenance verified and V38 staged, not activated. Earlier held-opening-key fixture rejected and corrected. No DPI/hardware/full-Theme acceptance. See THEME_DIALOG_CLOSE_2026-12-19.md.


V38 released72f13a0751dbfdfa:normal Start/Run AltF4 Save/Open checks pass at800/1280,12full-window inter-resolution states exact.31preferences/files unchanged,198source/3055assets exact and full provenance valid;before/visible snapshots retained. Fresh-session focus sentinel and pointer-before-opening capture corrections are test-only;failed runs preserved. Whole Themes/Plus lifecycle/DPI remain incomplete. See THEME_DIALOG_CLOSE_2026-12-19.md.


V38 Themes customization revalidation:30distinct eight-provider workflows/30unique payloads pass as actual UID1001 at800×600,durable child exit0.30captures,source/assets inventories and full provenance verified;31user settings unchanged. Old V21 results are not silently inherited:22source paths/12loaded modules changed.1280successor is running,not accepted. See THEME_CUSTOMIZATION_REVALIDATION_2026-12-19.md.


V38 revalidation completed:30distinct eight-provider customization workflows pass at BOTH800/1280 with durable child0,30unique payloads/30captures per mode. Six partial-import Cancel/real-effect/controlled-failure rollback/retry/reopen cases per mode also pass,12frames per mode and53import units. All31real settings unchanged,complete source/art identities/provenance verified. No whole-native/error-pixel/audio-playback/animation/DPI or applet-completeness claim. See THEME_CUSTOMIZATION_REVALIDATION_2026-12-19.md and THEME_IMPORT_RECOVERY_V38_2026-12-19.md.


Imported cursor defect documented:override ANI takes static GdkPixbuf/CUR-header path;28of39original Plus files fail host loading,all39decode through existing decoder. New preparation-only timeline has11unit passes and nonadmin guest microbenchmark with zero warm reads/decodes;not wired/released. Independent original API403/428steps exact,25held(size/last-frame);reference restored exactly. Runtime transport/timer/CPU and whole-native preview gates remain open. See IMPORTED_CURSOR_TIMELINE_2026-12-19.md.


User AddRemove theme report:fixed captured body and explicit live list/text colors found. Candidate semantic list/text correction passes4regressions(prior V38fails3),all31AddRemove and6audit units. Native OSR2.5three-profile color captures completed;manual review rejects stale earlyframes and role analysis holds ambiguousActiveTitle/ButtonLight pairs. No recolored artwork staged or release activated. Native normalization/source identity,checkbox/focus/all-theme/live guest/performance gates remain. See ADDREMOVE_THEME_INHERITANCE_2026-12-19.md.


Shared theming priority broadened per user:AddRemove,DateTime,allCPL bodies and WordPad. V38source inventory16direct PropertySheet consumers is review scope,not proof all fail. Fresh actual nonadmin V38WordPad4-state capture matches native configuredcolors/fonts/metrics but whole600x411image fails213186pixels,no masks;paired image preserved. No applet or all-profile acceptance. See CONTROL_PANEL_THEME_INHERITANCE_2026-12-19.md and WORDPAD_THEME_V38_2026-12-19.md.

## 19 December: shared property-sheet theme candidate

See PROPERTY_SHEET_THEME_COLORS_2026-12-19.md. Latest isolated Add/Remove rendering passes72 native-region comparisons across800/1280 and three OSR2.5 configurations;304,560 pixels,0 differences.15 new contracts/producer tests pass. No whole-applet or release acceptance; visible V38 unchanged. Remaining all-preset, focus, input, font/metric and performance gates are explicit in that report.

Shared property-sheet follow-up: reproducible reconciled3065-file assets pass;42 all-preset live/fresh/reopened consumer cases per800/1280 pass,420 captures. Controlled Apply/paint workload timings and native focused-list discrepancy are recorded in PROPERTY_SHEET_THEME_COLORS_2026-12-19.md; no whole-applet or performance completion.

Final source200 shared-sheet/focus candidate:18 exact native row/input comparisons pass70,980 pixels, including empty classic focus, alongside72 exact body/intro comparisons304,560 pixels.10 new focus units pass; all13-preset propagation reruns pass. Dangerous Creatures middle-palette focus and full-applet gates remain incomplete; no VM promotion. Evidence and timings: PROPERTY_SHEET_THEME_COLORS_2026-12-19.md.


20 December WordPad checkpoint: native role staging and ordinary guest candidate reduce settled whole-window mismatch to7490 pixels;261 prepared-art comparisons pass259110 pixels. Fresh-window discovery still fails1566 pixels and holds publication.26 targeted tests pass; warm ruler callback median49.83µs→2.70µs. No full applet/theme/scaling acceptance; visibleV38 unchanged. See WORDPAD_THEME_COLORS_2026-12-20.md.


WordPad lifetime follow-up: native birth-device-index/XOR marker defect corrected;882 prepared runtime-art comparisons pass994968 pixels,including previously failing fresh states. Candidate5 ordinary nonadmin guest launch and XTest edit/selection/clipboard preservation across themes pass;source202/assets3099 verified.19 WordPad tests pass. Whole-window7490-pixel font/border failure remains;visibleV38 unchanged. See WORDPAD_THEME_COLORS_2026-12-20.md.


20 December WordPad chrome:72 native primitive comparisons pass717192 pixels across independent OSR2.5 configurations; expanded gate caught/fixed a Menu-versus-ButtonFace seam. Caption/menu/status/frame and shared even-odd coverage are corrected. Candidate9 guest click/hover/Escape and live edit preservation pass at800/1280; whole-window remains50 differing pixels,no masks. No full-app/themes/scaling acceptance or visibleVM promotion. See WORDPAD_CHROME_2026-12-20.md.


Final WordPad chrome candidate10 independently repeats normal nonadmin menu/editor input at800/1280,204 source/3099 assets verified,whole Dangerous50/default35 pixels different. No visibleVM promotion. The contrast-seam primitive gate remains72/72 exact. See WORDPAD_CHROME_2026-12-20.md for frozen archives and residual work.


WordPad candidate13: first exact full empty settled Dangerous window at800/1280,246600 pixels per state,no masks;stock800 also exact. Fixed birth-palette icon conversion,9px marker fringe,ButtonLight editor edge and2px caret offset.963 art-region and90 chrome comparisons pass;525 native API answers separate. Fresh combo arrows still134 pixels different plus phase/global-setting qualifications;all themes/metrics/app behavior unaccepted. See WORDPAD_DDB_LIFETIME_2026-12-20.md.

### 20 December: WordPad birth combo metrics

Candidate15 existing and fresh Dangerous empty WordPad windows each match246600 pixels with zero differences/masks at800 and1280. Native art gate981/1061622 pixels exact;33 WordPad unit tests pass. Open popup discovery still fails native styling/caption focus;WordPad/Themes incomplete. Full packaging,input,performance,reference conditions and remaining work: [WORDPAD_COMBO_METRICS_2026-12-20.md](WORDPAD_COMBO_METRICS_2026-12-20.md). VisibleV38 unchanged.

WordPad follow-up: source17 fixes missing22/26 sizes,current-row selection and Ctrl+A stealing focus from the size Entry. Native16-size inventory across classic/IE4/Plus and original custom18.5 input verified;36 tests plus actual800/1280 input pass. Empty-window comparisons remain exact. Open-popup theming/owner activation remains failed;see the same combo report.

### 20 December: WordPad numeric popup

Candidate24 owned guest input passes at800/1280, including palette0–3 propagation and actual selected font-size effect. Native renderer gate24/24 exact205200 pixels. Full-window matrix22/24 exact; remaining two13-pixel classic-hover caret-phase differences hold exact acceptance. No visibleVM promotion, applet completion or RTM/OSR1 inheritance. See [WORDPAD_COMBO_POPUP_2026-12-20.md](WORDPAD_COMBO_POPUP_2026-12-20.md) for frozen inventories, defects, performance tails and remaining work.

Candidate27 follow-up: independent classic/IE4/Plus custom/editable probes correct unmatched-row/text selection,prefix completion,immediate Up/Down commit,Home/End edit routing and typed-popup cancellation.63 targeted units and actual800/1280 input/palette tests pass. Native renderer54/54 exact461700 pixels;initial full-window24/24 exact5918400 pixels,no masks. Fresh expanded800 gate15/30 exact;remaining15 each miss13 selected-field end-caret pixels. Previous frozen source24 fails the new actor at the reproduced custom-row defect. No promotion or applet completion;caret animation and broader parity remain open. Evidence: WORDPAD_COMBO_POPUP_2026-12-20.md.

### 20 December: caret phases and bounded repaint work

Source31 adds native selected/plain caret phases,live settings and timer teardown;132 targeted units pass (13 new scheduling/binding/damage tests).108 full600×411 comparisons are exact,no masks:54 matched native800 and54 fixed-region Linux1280 checks against native800.16-color damage conversion reduces measured conversion17.76→0.20ms/s in the earlier bundle. With a recorded accelerator at4K,the guarded frame skip reduces active-minus-inactive app CPU38.56→10.11ms/s;this is not zero cost or hardware/boot acceptance. Source31 full210-source/3101-asset inventory verified;visibleV38 unchanged. No Themes/WordPad completion. Evidence and remaining gates: [WORDPAD_CARET_PERFORMANCE_2026-12-20.md](WORDPAD_CARET_PERFORMANCE_2026-12-20.md).


2026-12-20 WordPad shared-control follow-up:source33 corrects menu-loop caret phase freezing and size-list first-click menubar dismissal, verified independently in classic/IE4/Plus OSR2.5.66 affected units pass;84 full-window prior-state comparisons,18 menu-field comparisons and3 matched-phase first-dismissal full windows have zero differences/masks. Native references restored;visibleV38 preserved. Three staged cursor schemes,including all4 tested Plus animation frames,inherit correctly. Guest script upload collision fixed with unique invocation paths and simultaneous-call tests. Detailed evidence,failed harness/phase attempts and remaining all-theme/menu/app work:reports/WORDPAD_MENU_FOCUS_2026-12-20.md. No whole Themes/Control Panel or RTM/OSR1 acceptance.


2026-12-20 Date/Time dynamic theme checkpoint:13 units pass,4 new;independent classic/IE4/Plus native vectors identify calendar day ActiveTitle/TitleText and weekday InactiveTitle/InactiveTitleText.72 named empty-background comparisons/4668 pixels now exact at800/1280;old baseline0/36 at800.78 full-preset propagation cases with real guest edit/tab/daylight/Cancel and pending preservation pass. Static header retains12 failures/1800 pixels;whole applet and user-VM release held. Original references restored0diff/media unchanged;visibleV38 preserved. See reports/DATETIME_THEME_COLORS_2026-12-20.md for captures,clock-region diagnostic,performance,private input inventory and remaining frame/control/effect gates.

2026-12-20 closed Date/Time fields: candidate shared renderer and ten new units
added;54 targeted host tests pass,one independent-private-fixture test skips.
Unmasked native field gate remains69/72 exact;three Plus focus-perimeter
failures total1059 pixels.132 native state captures across11 restored jobs
verify geometry and expose focus-history variation,including a contradictory
repeat of an activation-only hypothesis. No hardcoded profile exception,
consumer integration or user-VM promotion. Popup rows12/15,outer widths75/362,
native year bounds and outside-tab first-click dismissal remain implementation
work. Evidence and scope: DATETIME_THEME_COLORS_2026-12-20.md and
config/datetime-combo-reference.json. Whole Themes/Control Panel and unavailable
release/profile acceptance remain incomplete.

2026-12-20 Date/Time static frame migration:existing property-frame preparation
now selects independent classic/IE4/Plus role maps.18 prepared static cases
compare2,079,540 pixels outside explicit live/quarantined regions with0diff;
9 full prepared headers compare25,272pixels with0diff. New guest full weekday
headers12/12 exact at800/1280,33,696pixels;old0/12 with33,696diff.108 targeted
units pass,6new setup/cache guards;theme audit and its6 units pass separately.
78 live preset cases and actual edit/tab/daylight/Cancel pass;780 warm paints
forbid file reads. Apply medians4.54/4.45ms;no paired speedup/hardware claim.
Fullwindow diagnostic0/12 exact remains visible;pending Apply state,legacy
combo/clock/value/geometry and broader font/effect/persistence/scaling gates
prevent whole-applet acceptance or visibleV38 replacement. Full3,107-file
bundle/provenance validated before/after;all9 Add/Remove role planes unchanged.
Evidence:config/datetime-static-frame-validation.json and
reports/DATETIME_THEME_COLORS_2026-12-20.md.

2026-12-20 Date/Time readonly dropdown checkpoint:shared owned ComboPopup now
supports the measured12/15-row property-sheet lists through a small selection
protocol. Native generic-renderer baseline0/18/7902differences becomes18/18exact.
Final en_US/256-Color guest matrix at800/1280:36full popups1496952pixels,
36expanded fields165186pixels and36active captions243576pixels all exact,no masks,
with matched bounds and actual focus/DPI/font/palette metadata.84new native input
states across12restored jobs verify callbacks,keys and held selection.110 targeted
units pass,1old independent private fixture skips,13new tests.78live open-popup
preset cases plus actual Tab/peer/thumb/teardown checks pass;old source5 reproduces
Space/Alt-arrow discrepancies before correction. Combined owner+popup warm-paint
medians2.26/2.30ms;no zero-cost/physical acceptance claim. Closed focus/inactive
fields,pressed art/repeat/typeahead,wheel/full keyboard,per-zone daylight states,
calendar/clock/zone labels,backend/persistence/error/all-theme/scaling and whole
applet parity remain incomplete;visibleV38 unchanged. Native/guest snapshots,
intermediate harness failures and final source7 identity are recorded in
reports/DATETIME_READONLY_POPUPS_2026-12-20.md and
config/datetime-readonly-popup-reference.json.

## Date/Time daylight inventory — 20 December 2026

Reference discovery:156 actual zone states across classic/IE4/Plus;26 enabled and26 disabled per profile,check retained. Original TZI join has0 mismatches. All3 snapshots restored exactly/media unchanged/running. Runtime availability remains incomplete. See [inventory](DATETIME_DAYLIGHT_INVENTORY_2026-12-20.md).

## Date/Time daylight candidate — 20 December 2026

Disabled availability now follows the independent52-zone catalog while retaining
preference.54 prepared unfocused control states and36 actual guest disabled crops
are exact;12 owned XTest scenarios and93 targeted tests pass. Focused border
candidate still fails18 states and is held. No whole-applet/actual time-setting
acceptance or visible V38 release. See [evidence report](DATETIME_DAYLIGHT_CONTROLS_2026-12-20.md).

## Date/Time Alt+D and checked theme patch — 20 December 2026

Alt+D now follows native enabled/disabled behavior. The checked control's64-pixel
stock patch was discovered and corrected. Latest96 targeted tests and12 actual
owned input scenarios pass;72 complete unfocused guest controls compare418176
pixels exactly. All12 focused diagnostics still fail only on border pixels and
remain held. No applet completion or visible release is claimed. See
[control evidence](DATETIME_DAYLIGHT_MNEMONIC_AND_CHECKED_THEME_2026-12-20.md) and
[native graphics investigation](NATIVE_FOCUS_PATTERN_REALIZATION_2026-12-20.md).

## Date/Time prepaint keyboard routing — 20 December 2026

The prior paint-built mnemonic mapping could misroute Alt+D across a zone or tab
change. Native27-state focus evidence and paired old/fixed owned-XTest stress
runs now support live model dispatch. Latest100 targeted tests pass;30 fixed
held-paint scenarios pass across800/1280,with the15-case old baseline reproducing
failures. This is input acceptance only;focused pixels and whole Date/Time remain
incomplete. See [report](DATETIME_LIVE_MNEMONIC_ROUTING_2026-12-20.md).

## Date/Time applied zone labels — 20 December 2026

66 full guest label regions/313170pixels exact at800/1280;110 targeted tests
pass. Six native clock-transaction diagnostics still fail1392pixels. Actual
Linux clock effects and full applet remain unaccepted. See
[report](DATETIME_APPLIED_ZONE_LABEL_2026-12-20.md).

## Date/Time actual time-zone effects — 20 December 2026

33 additional original states establish wall-preserving zone Apply and remaining
native date rollback requirements. Actual active non-admin KVM effects pass six
profile/resolution cases;24 full screenshots retained. A real timedated busy
race was reproduced and corrected.119 targeted tests pass. Date preview/rollback
and full native pixels remain incomplete;V38 unchanged. See
[report](DATETIME_TIMEZONE_CLOCK_EFFECTS_2026-12-20.md).

## Date/Time date/time transaction domains — 20 December 2026

Calendar preview now ticks and Cancel restores its opening date while retaining
applied time/zone;OK commits.147 targeted tests pass.81 native states/33 fresh
sheets are sealed per prepared profile.69 active-session scenarios and78 preset
retention checks pass at800/1280;84 full label fields/398580pixels are exact.
A callback teardown guard prevents dead popup model access. Corrected modal
capture timing has24 painted frames;older premature images remain invalid.
Year behavior,teal clock artwork,focused controls and full applet remain
incomplete. See [report](DATETIME_DATE_TIME_TRANSACTIONS_2026-12-20.md).

## Date/Time year input — 20 December 2026

The candidate now uses shared classic year editing and distinct native text/
keyboard-spinner/mouse-spinner transactions.18 actual non-admin guest workflows
pass at two sizes/three profiles;36 stock year fields/47628pixels match without
masks,with caret phases paired explicitly.176 targeted tests pass. Full source
and asset identities and clock restoration are preserved. The regular user VM
is unchanged. Held repeat,drag selection,all-theme coverage,blink timing,
failure/input-latency gates and the rest of Date/Time remain incomplete.
See [year-field report](DATETIME_YEAR_INPUT_2026-12-20.md).

## Year pointer selection and repeat — 20 December 2026

Native tracking-loop evidence corrects the mouse transaction to stage while held
and preview on release.30 actual guest workflows and60 exact year-field regions
pass;189 targeted tests pass. Pointer drag/double/Shift selection and short-hold
pause/resume work. Long-hold acceleration is discovered and still mismatched;
pressed artwork,full themes/timing/focus and whole Date/Time remain incomplete.
See [pointer report](DATETIME_YEAR_POINTER_2026-12-20.md).

## Year hold acceleration — 20 December 2026

The candidate now follows measured five-year alignment/endpoint wrapping and
resets acceleration after leaving the arrow.368 native model transitions match;
42 actual guest workflows,60 exact year fields and198 targeted tests pass.
The failed pre-release-snapshot harness assertion and corrected rerun remain
preserved. Pressed artwork,capture/focus loss,full themes,timing and whole
Date/Time remain incomplete. See [report](DATETIME_YEAR_ACCELERATION_2026-12-20.md).

## Year focus and capture recovery — 20 December 2026

210 targeted tests and72 isolated guest workflows pass, including focus loss,
capture transfer, controlled failure/retry and closing while held. The prior60
stock year regions remain exact; new focus-state pixels await caret-phase
pairing. Regular user VM unchanged; whole applet/themes remain incomplete.
See [report](DATETIME_YEAR_FOCUS_2026-12-20.md).

## Current WordPad preset revalidation — 20 December 2026

Current binary-qualified candidate repeats an exact Dangerous applied window
(246600pixels).13 preset inheritance/text-selection retention flows pass at both
800/1280,with52 captures. These are controller-driven inventories,not native
all-preset or full app acceptance. Repaint/fresh lifetime mismatches remain
explicitly unaccepted. See [report](WORDPAD_PRESET_REVALIDATION_2026-12-20.md).

## WordPad native preset sequence — 20 December 2026

Independent Plus captures expose44 failing and8 exact fullwindow comparisons
across13presets and existing/fresh states at two Linux sizes. Requests match;
rendered caption/menu/lifetime gaps remain. The native VM is restored exactly.
Three negative packet/source/profile guards pass;no deployment or full parity.
See [report](WORDPAD_NATIVE_PRESET_GAPS_2026-12-20.md).

## WordPad variable captions — 20 December 2026

Shared CaptionMetrics now drives WordPad caption/button drawing and targets.
55 units,24 prior native primitive regions and2 actual Close-edge tests pass;
old source fails the same input. Whole-window differences decrease1233180 to
714296 but44/52 checks still fail and Sports existing worsens;promotion held.
See [report](WORDPAD_CAPTION_METRICS_2026-12-20.md).

## WordPad menu metrics — 20 December 2026

Font-cell margins and ascent underlines make all13 fresh Plus menu bands exact.
59 tests,90 prior regions,312 guest rectangles and26 menu input flows pass.
Fullwindows improve to16/52 exact;14 live menu bands still fail with sampled
fallback quantization. No deployment or whole-app acceptance. See
[report](WORDPAD_MENU_METRICS_2026-12-20.md).

## Live menu palette boundary — 20 December 2026

Traced7 live frames with261–264 colors and added bounded semantic masks. All52
menu bands now match,removing163944 wrong pixels.77 tests and both guest input
matrices pass;wholewindows remain16/52 exact. Added measured menubar cost is
0.174–0.227ms/draw;no zero-cost or full-app claim. See
[report](WORDPAD_LIVE_PALETTE_2026-12-20.md).

## Winver and System Information commands — 20 December 2026

Integrated traditional Run aliases and original private Winver icon/body layout.
Agent v10 passes36 guest scenarios repeated at800/1280 and30 named native
Winver region comparisons across three OSR2.5 configurations. Combined-source
targeted backend/alias,asset,audit and live-palette units pass. Guest evidence
belongs to the agent source,not the combined release;not deployed. Exact Office95
MSInfo visuals,classic Print UI,indexed-mode integration and packaged Run gates
remain incomplete. See [report](SYSTEM_INFORMATION_2026-12-20.md).

## WordPad toolbar palette coverage — 20 December 2026

Bounded child painters and child-excluding toolbar background roles remove490702
differences:526790→36088 across52 canonical wholewindow checks.16remain exact;
36still fail.81units and both guest/menu-input matrices pass. Menu,ruler-art and
status bands exact52/52;toolbar36/52. Added four-strip CPU0.680–0.731ms;no
zero-cost claim. VisibleV38 unchanged;whole-app/release held. See
[report](WORDPAD_TOOLBAR_PALETTE_2026-12-20.md).

## WordPad editor/frame palette — 20 December 2026

Narrow strips and measured inner ButtonLight remove27020 wrong pixels,with
0newwrong pixels across52canonical comparisons:36088→9068.16wholewindows
remain exact;36still fail.110targeted units,90prior native primitives and both
guest/menu-input matrices pass. Gap/menu/ruler-art/status52/52 exact;editor38/52,
toolbar36/52. Editor added observed CPU0.055/0.228ms normal/large-width probe;
not latency or4K-mode acceptance. Combined edge1 diagnostic commands pass36
scenarios per size and30native Winver regions. No visible deployment;see
[report](WORDPAD_EDITOR_PALETTE_2026-12-20.md).

## Caption icon source/recovery research — 20 December 2026

12native controlled states across3OSR2.5 configurations establish handle/bitmap
dimensions,not renderer acceptance. Plus source-plane checks distinguish class
ICON1 from window ICON3. Larger nearest/filtered candidates remain rejected.
A terminal capture interruption was manually recovered exactly;the new TERM/INT
guard passes4unit methods and an actual interrupted owned-floppy rollback with
0framebuffer/media differences. Runtime/UI remains unchanged and9068pixel
differences remain in the prior WordPad matrix. See
[report](WORDPAD_CAPTION_ICON_RESEARCH_2026-12-20.md).


## Caption creation/payload follow-up — 20 December 2026

Native target-size icons retained from window birth match12/12 measured caption
crops across classic/IE4/Plus; current-size loading differs for existing IE4/Plus
windows. Generated-byte guard catches a real research-palette corruption; earlier
valid payloads pass. Corrected four-state Plus experiment completes with exact
framebuffer/media restoration;24-bit conversion remains rejected. Eight targeted
unit methods pass. Runtime9068-pixel remainder and visibleV38 remain unchanged;
no full-app acceptance. See the caption-icon research report.


## Caption device-plane measurement — 20 December 2026

Independent classic/IE4/Plus raw-plane captures and reconstruction match24native
icon regions/8688complete pixels,0differences,with exact framebuffer/media recovery.
Four new bounded-reader unit methods pass. The omitted DAC conversion explains
previous opaque RGB mismatches; corrected RGB exports also match opaque regions.
Raw indices remain necessary for XOR fringes. Runtime rendering/visibleVM and
the9068-pixel product remainder are unchanged. See
[device-plane report](WORDPAD_CAPTION_DEVICE_PLANES_2026-12-20.md).


## Caption creation probes — 20 December 2026

360 synthetic native region reconstructions / 128,800 pixels match exactly in
independently captured profile and traced follow-up packets, all with exact
restoration. Fifteen input/reader/signal unit methods pass. Input mutation and the
tested call-history sequence do not explain conversion; uniform gray projection
and edge sampling still need an exact producer. Simple/fitted models remain
rejected. Interrupted/count-rejected packets remain explicitly unaccepted.
Production pixels and visible VM remain unchanged; see the
[creation-probe report](WORDPAD_CAPTION_CREATION_PROBES_2026-12-20.md).


## Sports toolbar edge — 20 December 2026

Delivered source correction: WordPad raised toolbar inner edge follows Face,
not ordinary-command Light. Independently gated on classic/IE4 raw Sports roles
and sealed Plus. Frozen source218/assets3110 verify;87 targeted units pass.
The52-window matrix improves16→20 exact and9068→7092 wrong pixels. All four Sports
windows now exact;1976pixels fixed and0newwrong globally. Remaining32 failures keep
full parity/release held. See the
[soft-edge report](WORDPAD_TOOLBAR_SOFT_EDGE_2026-12-20.md).
# Scrollbar theme review — 26 December 2026

Quick shared-path audit and two contrasting Cairo role-vector regressions:
[review](SCROLLBAR_THEME_REVIEW_2026-12-26.md). Subsequently31 targeted
scrollbar/preview/combo test methods pass; see the review for exact scope and
durable logs. Fresh isolated QA preflight stopped before GUI mutation.
GTK stock-color leaks remain confirmed and System Information has two unstyled
scrollers; no whole-app, all-theme or scrollbar-input acceptance is claimed.

## Scrollbar theme fixes — 26 December 2026

Passed:150 actual guest thumb/stepper-face color samples and10 pointer/state
checks at800×600 and1280×720. The original seven themed-thumb failures are
corrected, and both System Information panes use shared styling. Failed:0 in
this targeted final guest matrix. Full native scrollbar pixel/state parity is
not claimed. See [fix evidence](SCROLLBAR_THEME_FIXES_2026-12-26.md).

## Desktop Enhancements switches — 26 December 2026

Passed:42 nonadmin guest workflow checks across800×600 and1280×720,12 captured
screens;229 unit/regression methods pass,3 skip,0 fail. Plus removal hides the
Themes applet and restores prepared default appearance including icon spacing;
IE4 chrome toggles independently with persistence and selection retention.
Browser integration is preserved in the candidate. Main deployment remains open. Startup branding now passes actual classic/IE/Plus
QA reboot checks; classic/Plus animation and early boot text remain open. See
[feature evidence](DESKTOP_ENHANCEMENT_LEVELS_2026-12-26.md).

## Startup profile branding — 26 December 2026

Passed: three next-boot artwork variants selected through the non-admin applet
and displayed in actual QA reboots; six boot-service unit tests pass, zero fail.
Failed/remaining: classic/Plus ribbon animation, early boot-text suppression and
main-VM promotion. See [boot report](BOOT_PROFILE_SWITCHING_2026-12-26.md).

V7 follow-up:44 guest checks pass,0 fail,14 screenshots at800×600 and1280×720,
including Help popup dismissal.223 source files match the checkout; the224th
member is the unchanged guest-built palette accelerator pinned to sealed V6.

## Classic Explorer menu spacing — 26 December 2026

Passed: native bitmap glyph identity; classic20px menu/text origins/client edge;
six actual guest regions compare0/7304 pixels each at two resolutions. Final V2
guest matrix:110 checks pass,0 fail. New layout tests:5 pass. Existing Explorer92,
control layout11,desktop-level12,drag12 pass; drop10 pass and3 private-fixture skips.
Failed/remaining: classic View contents/state marks,icon pitch,status sections and
full-window/native release parity. Main VM unchanged for this comparison.
[Comparison and acceptance scope](CLASSIC_EXPLORER_MENU_2026-12-26.md).

## Additional mode review and main release — 26 December 2026

Passed:294 checks in classic,IE4-only and Plus combinations at two resolutions.
Source/art inventories verify; main now runs classic-menu-d9a3a59, with user
settings preserved and My Computer open. Known wider classic discrepancies
remain. See [release evidence](CLASSIC_MODE_RELEASE_2026-12-26.md).

## External-window lessons and reusable gates —27 December2026

Passed:9 lifecycle receipt regressions and191 combined checks. Shared apps/focus
skills now distinguish coverage, mapping, task membership and process lifetime,
and require separate managed/no-WM evidence. A read-only snapshot helper and
transition receipt validator are available. Generic external-app live acceptance
and performance remain not_tested; main/browser runtime unchanged. See
[scope and evidence](EXTERNAL_WINDOW_LESSONS_2026-12-27.md).

## Network Wireless functional increment —27 December2026

Candidate XP-inspired Wireless page and key/options dialogs added.170 Network
units,361 combined regressions and44 final source-bound owned-GUI fixture checks
pass. Actual unprivileged NetworkManager inventory confirms no wireless adapter.
The optional settings tray icon defaults off. Real Wi-Fi effects, native pixels
and whole Network parity remain unaccepted; main VM not changed. See
[capabilities and remaining work](NETWORK_WIRELESS_2026-12-27.md).

## Reuse gate, virtual Wi-Fi and Plus color increment —27 December2026

Passed:377 combined checks;23 tooling tests;44 final-source wireless UI checks;
28 scheme/size cases with196 named color samples and pending-state retention.
Actual simulated NM/WPA2/DHCP/disconnect/saved-reconnect backend passes8 checks
under a privileged QA caller. Existing routes/resolver unchanged; not a normal
desktop authorization or physical-radio pass. Shared SystemDialog/map/staged hook
added; legacy controls remain debt. Main not modified. See
[Wi-Fi/color evidence](NETWORK_WIFI_SIM_PLUS_2026-12-27.md) and
[reuse guard](CONTROL_REUSE_GATE_2026-12-27.md).

## Shared GTK prompt migration —27 December2026

Passed:382 combined regressions and220 owned GTK/XTest checks across two sizes
and four color schemes. Shared name-entry and fallback notices now reuse
SystemDialog-derived controls; pending edits, safe defaults, pointer/keyboard
responses, actual focus and cleanup pass. Five original-art dialog implementations
remain AST-identical; no new native pixel acceptance or main deployment claimed.
See [migration sample](GTK_MIGRATION_SAMPLE_2026-12-27.md).

## Repository GTK/color exception enforcement —27 December2026

Passed:411 combined checks; new/staged GTK/color guards and skill validation.
Failed/full audit:740 authored code files yield818 undocumented production review
sites(165 GTK,653 color). No blanket exceptions added; two genuine shared-base/
coverage-mask reasons documented in code. Comments are not native acceptance.
See [audit and remaining queue](GTK_EXCEPTION_AUDIT_2026-12-27.md).

## Ten targeted theme fixes —27 December2026

Passed:431 unit/regressions;234 guest XTest/color/lifetime checks at two sizes
and four schemes;6 stock Linux before/after crops exact0 pixels. Ten targets
cover shared choice colors,Minesweeper modal colors and shared Notepad Find.
Main not deployed; native full-control/profile parity not claimed. Expanded
conditional-color detection reports861 current review sites vs878 on prior source.
[Target list and evidence](TEN_THEME_FIXES_2026-12-27.md).

Final ten-fix acceptance supersedes the initial harness evidence:441 units,238
private-runtime/private-bus guest checks and110 shared-prompt checks pass.6 stock
comparisons remain exact against an equally isolated baseline. The inherited
session runtime/bus gap in owned_x11 was corrected; prior runs remain diagnostics.
No main/browser release or native-Windows whole-control acceptance implied.

## Ten Event Viewer theme targets —27 December2026

Passed:475 host checks (one optional UI module skipped),48 GTK-capable guest
checks,441 two-size True Color theme/input assertions and110 shared-prompt
assertions. Shared console CSS replaces local fixed colors in ten areas.
Failed:256-color final-frame rounding and pre-existing scrollbar stipple
expectation. Stock Linux crops differ4387 pixels; native period-console parity
remains unaccepted. Main not promoted. See
[targets, evidence and remaining gates](EVENT_VIEWER_TEN_FIXES_2026-12-27.md).

## 256-color role-background correction —27 December2026

Passed:the named Event Viewer search/Details background failure is corrected
through operation-owned gap painting.511 host tests pass (one optional module
skipped),62 guest units,455 two-size256-color GUI assertions, ordinary RGB-twin
picture tests and two exact stock crops pass. The same new regression fails on
older source. Added measured median repaint CPU0.27–0.53ms. Native glyphs/whole
controls and scrollbar stippling remain unaccepted; main not promoted. See
[correction, limits and evidence](GTK_PALETTE_ROLE_GAPS_2026-12-27.md).

## Wireless Refresh increment —28 December2026

Passed:525 host checks (one optional UI module skipped),45 guest units,100 new
and44 existing two-size GUI assertions. Refresh now waits for completed scans,
preserves selection, supports retry/F5 and leaves the sheet responsive. Real
hwsim/NetworkManager completion measured10.031s under a guarded root fixture;
normal desktop authorization and physical radios remain unaccepted. No main
promotion or whole-Network parity claim. See
[behavior, evidence and remaining limits](WIRELESS_REFRESH_2026-12-28.md).

## Network core plan and live-readback foundation —28 December2026

Passed:581 host checks (one optional UI module skipped),55 initial guest tests,42 final runtime guest cases,14
recovery/error/retry XTest assertions and a real unprivileged NM/kernel address
readback. Active changes and rollback now have a live-state verification hook;
a protected hardware-bound policy candidate is prepared,not installed. The
ordinary-user Ethernet/DHCP/DNS change fixture,provisioning,wireless recovery and
native visual closure remain unaccepted. Main not promoted. See
[implementation plan](../docs/NETWORK_1_0_IMPLEMENTATION_PLAN.md) and
[foundation evidence](NETWORK_CORE_FOUNDATION_2026-12-28.md).

Network core real-effect follow-up:actual owned dummy address/DNS apply and restore pass with live verification,cleanup and primary unchanged. Fixed connected-before-address convergence,covered missing/old/current address sequence. Maintenance-root proof only;ordinary-user Ethernet/DHCP/DNS remains incomplete. See NETWORK_CORE_FOUNDATION_2026-12-28.md.
