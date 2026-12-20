# WordPad menu ownership and inherited pointers

This is partial shared-control qualification, not WordPad, Themes or Control Panel completion. The visible V38 guest remains unchanged; these candidates run through the ordinary launcher on owned non-admin guest displays. No new runtime dependencies or private assets were introduced.

## Native observations and implementation

Independent classic, IE4 Desktop Update and Plus95 OSR2.5 probes use the same800×600,8-bit,96DPI,English-US conditions and contrasting Dangerous system colors. They record component versions, NCM/icon metrics, focus class, selection and screenshots. Each probe saves/restores a VM snapshot; all three references restore with zero framebuffer differences and unchanged attached media. They establish no RTM/OSR1 acceptance.

A directly focused size Edit retains focus/selection while File is open. The caret freezes in its current phase: each reference records160 samples over about4.37seconds without a transition during the menu loop, versus two colors during ordinary editing. Native captures include both frozen phases across the three independent profiles. `CaretClock` now supports a paused state that cancels its source without hiding/resetting the phase. `EntryCaret` observes GTK grab changes, permits its own size popup and pauses for a foreign menu grab. Closing the menu resumes one timer; focus loss and destruction still cancel it.

The initial full-window review caught another distinction that an exact field crop missed: clicking File from the open native size list closes the list and returns focus to RichEdit, **without opening File**. A second click opens File. A second independent probe verifies that sequence on all three references. The numeric popup consumes that owner-menubar click, returns to the explicit document focus target, and leaves the next physical click to GTK. Other outside clicks retain their existing replay path; clicks outside the owner never reactivate it as part of dismissal.

The popup has no explicit GDK cursor. Actual XFixes readback verifies correct root inheritance for `(None)`, `3D Pointers` and `Plus! / Animated / Apple`: exact staged pixels, dimensions and hotspots at three list/scrollbar positions after live scheme changes, including all four Apple animation frames. No cursor override was added. This tests the staged cursor chain, not independent native-art acceptance of every installed scheme.

## Evidence and tests

Private paths below are relative to `private/wordpad-theme-colors-20261219/` in the primary checkout.

- `native-menu-focus1/*-menu1`: first native timing/focus probes, source/build receipts and snapshots.
- `native-menu-focus2/*-menu2`: seven-state first-click/second-click confirmation, full screenshots and restore receipts.
- `evidence31-inputdiag2` guest output (preserved on guest and exported archive): pre-fix timer/focus diagnosis; the earlier syntax-error actor is retained separately as a harness failure.
- `evidence32-inputaccept4/capture`: actual on/off menu pause, pointer-frame/hotspot and focus tests pass. `menu-field-gate1/result.json` has18 exact50×21 field comparisons/18,900 pixels, zero masks/differences. This gate alone did not establish surrounding menu visibility; source32 was held after the full-window inspection.
- Source33 corrects first-click consumption. Its complete210-file source uses the same3,101-file/3,100-record asset bundle and the independently recorded ABI1 accelerator. Final export, visual and input results are recorded in the continuation below.

The targeted unit coverage is66 tests:37 WordPad tests,10 caret tests,17 combo-list/input tests and2 guest-helper tests. Seven are new: both frozen phases/resume, paused focus-loss/destruction, foreign versus owned grabs, owner versus peer outside clicks, consumed first menubar click, and two script-identity/failure-cleanup tests. These are tests, not counts of repeated matrix states. A first WordPad test command omitted `PYTHONPATH=src` and failed import; the corrected command passes37/37. No application defect is inferred from that invocation error.

## Harness defect and prevention

The old `guest_admin.py` uploaded every script to one fixed remote file. Overlapping jobs replaced the payload while a shell was reading it, producing a shell syntax error after a successful owned GUI unit. The updated helper uses a UUID path with restrictive creation permissions, preserves exact reviewed bytes and removes only that invocation's file on exit. `--project-root` lets an isolated worktree use the existing private connection inputs without copying credentials. A separate recipe derivation mistakenly replaced digits inside an immutable actor digest; its guard stopped before interaction. Both failed orchestration receipts remain separate from successful GUI terminal receipts. Subsequent recipes substitute named paths only.

## Remaining work

Full File-menu command inventory/artwork is still incomplete; the native menu contains commands absent from the current app. All13 full theme presets, long-field editing, clipboard/Page/repeat/autoscroll, nonuniform caret brushes, full WordPad functionality, native larger resolutions and physical input/DPI remain open. Fresh-session default blink alignment and large/fallback palette performance are separate work. This change adds no boot-speed or whole-system performance claim; paused menus have no field timer or timer-driven redraw work. The all-app/applet theme matrix and functional-level work remain active.


## Final source33 checkpoint

Package SHA256 `04033ef8bf4de3e817ba03ddcba5e9933319ce4e6520dbc87631930694207a35`; the source32-to33 delta changes only `apps/combo_popup.py`. `source33-parent-diff.json` records both stages. Assets remain manifest `576f59fd55893aeed4ae9ef2269b9182e8024e48f7b997384a9054412ab4301d`; recorded accelerator SHA is `78b964e8af37e5882da2bf734b22fab02fa762a8df222c0361e511b37418d8d4`,ABI1. Guest bundle/provenance checks pass before and after the owned jobs.

- `unit33-targeted.txt`:66/66 affected tests pass, including seven new regressions.
- `exports33.json`:six successful owned guest exports; ordinary launch and real pointer/keyboard input. `evidence33/capture` and `evidence33-inputaccept6/capture` verify both frozen menu phases, focus/first-click/second-click behavior and all tested inherited cursor frames.
- `caret-gate6/result.json`:24/24 full600×411 comparisons,5,918,400 pixels, zero masks/differences, with explicit engine identity.
- `official33-fresh-summary.json`:60/60 full-window custom-text/keyboard comparisons, zero differences. Of these84 full-window comparisons,42 match native800 viewports and42 are fixed-window invariance checks at Linux1280 against native800. This does not accept larger native resolutions.
- `menu-field-gate2/result.json`:18/18 field-state comparisons,18,900 pixels, zero differences/masks; native first/second-click source is pinned independently per profile.
- `menu-first-click-full-window.json` preserves the first unmatched-phase attempt:15 document-caret pixels differ per profile. No mask was introduced. A second physical-input fixture waits for the actual document caret-off phase, records root RGB at95,200, then captures. `menu-first-click-full-window-phase-off.json` passes3/3 complete600×411 windows,739,800 pixels with zero differences/masks against the native first-click state. See its `popup-menu-dismissed` state metadata in `evidence33-inputaccept6/capture`.
- `helper-concurrency-results.json`:two simultaneously launched reviewed guest payloads each finish with their own start/end markers and exit0. The corrected helper is also used for the four final GUI jobs and exports. The old orchestration failures remain preserved; they are not counted as product defects.
- `acceptance33-pins.json` seals34 input/result receipts. All prepared native references are restored, media unchanged; visible development V38 and its user work are preserved. Source33 is a Git checkpoint, not a visible-VM promotion.

Full-window inspection of the opened File menu still shows the known missing command inventory. Those screenshots are behavior evidence only; their full menu artwork is not accepted. The next priority returns to the all13-preset consumer/app and Control Panel theme matrix, with default caret-rate alignment and the remaining WordPad workflows tracked separately.
