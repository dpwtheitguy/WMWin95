# Taskbar and Start-menu follow-up

## Requested work

Cascade, horizontal/vertical tile, Minimize All and Undo; clock Adjust Date/Time;
shortcut Add/Remove; Recycle Bin sound audit; Taskbar Properties task-button
exclusion and initial lower-left placement. This remains a feature-level
acceptance record, not a declaration that all taskbar toolbars or shortcut
features are complete.

## Native observations

Fresh OSR2.5 IE4 Properties opening is(2,169,344,400) at800x600 with the taskbar
starting at572: three pixels separate the dialog bottom and taskbar. It has no
task button. Evidence: private/taskbar-followup-20261211/native-properties-opened.png.
Earlier(78,65) captures were not evidence of initial-placement behavior.

The original CRT-free measurement tool records CascadeWindows/TileWindows for
2–6 explicit resizable windows. Separate classic, IE4 and Plus runs agree in
45 rectangles-list comparisons, recorded independently in
config/taskbar-arrangement-reference.json. These are Win32 API observations;
actual taskbar-click behavior and different work-area sizes remain separate.
Native tile divides integer cell sizes and leaves remainder pixels; it does not
stretch the last row. Cascade reserves eight22px steps and reverses list order
in the observed default-metric800x600 state. Higher counts/other metrics need
additional original measurements rather than extrapolated parity claims.

Create Shortcut first page442x323 is equal in IE4 and Plus captures. Classic
has13 differing pixels entirely in the blinking caret; no other page pixels
differ. These are three OSR2.5 configurations, not RTM/OSR1 acceptance.
The folder page includes Desktop and Start Menu roots; native New Folder creates
an inline Program Group(n) editor immediately. Enter commits and advances to
Title; Escape cancels the wizard, retaining the created folder. A pre-test
reference snapshot was restored to remove test mutations. Raw images are in
private/taskbar-followup-20261211/native-newfolder*.png.

## Sound

See reports/RECYCLE_SOUND_AUDIT_2026-12-11.md. Win95's default EmptyRecycleBin
mapping is ding.wav; replacing it with Win98 recycle.wav would be incorrect.
The applied guest mapping plays successfully with exit0 and an unmuted40% sink.
Existing user Trash contents were preserved. Eleven outcome/routing tests cover
success/cancel/failure and custom schemes. Host loudspeaker audibility and an
Empty All click on that existing user data are not claimed.

## Acceptance progress

Taskbar command effects and undo pass against disposable internal and GTK
windows. Properties is excluded through skip-taskbar metadata and starts at the
measured lower-left location. Physical command mnemonic tests pass; release
commit/drag-out cancellation are being added. The initial three-case focus gate
passes after enabling Add/Remove. Final integrated gate and guest delivery are
pending while tree rendering and New Folder semantics are completed.

## Remaining scope

Toolbars/Quick Launch configuration, taskbar docking/resizing, custom icon
selection, Desktop/root Start-menu destinations, full keyboard tree navigation,
all native wizard states and general external-X11 window management require
explicit validation. Disabled destination choices need accessible reasons.
No full applet or complete Windows command-line parity claim is made.


## Live-test follow-ups

The user found a stale Undo Minimize All option after manually restoring all
windows. The command now filters visible eligible windows, preserves history on
a no-op repeated minimize, offers Undo only while newly minimized live windows
remain, and does not restore windows already minimized beforehand. The isolated
physical command regression exercises these transitions.

Guest script runs overlapped manual exploration; those interrupted first-popup
runs are not accepted evidence of a specific focus defect. The taskbar now
explicitly synchronizes its one menu-focus request before the independent Xlib
focus query. PointerRoot first-interaction checks pass; definitive guest input
acceptance must use an uninterrupted pass.

## Final delivered candidate

Visible guest release `9e2b2071f316e8e8` contains the requested command and
Properties changes, the shortcut customization slice, stale-Undo correction,
and Edit separator fix. Actual guest evidence is
`private/taskbar-followup-20261211/guest-final-report.json` plus raw captures.

- Fresh Properties is(2,169,344,400), with no task button in an otherwise empty
  task area (`guest-properties-no-task.png`).
- Full442x323 first Add page has zero differences from the native IE4 frame,
  with pointer parked outside (`guest-create-shortcut-clean.png`). The first
  cursor-contaminated capture was retained rather than accepted.
- GUI Add created a disposable Calculator shortcut with the inherited calc
  icon; Start launched it. After session restart it remained and launched again.
  GUI Remove showed confirmation and removed only that test shortcut; no QA
  shortcuts remain. Existing Trash data was preserved.
- Actual keyboard/pointer captures show horizontal tile, vertical tile,
  cascade, minimize and undo. Manually restoring both minimized windows removes
  the stale Undo row (`guest-no-stale-undo.png`).
- Clock context opens Date/Time Properties. Properties is left open for testing.
- `guest-edit-single-separators.png` visibly shows one group separator after
  Undo and one before Select All. Whole Edit-popup parity is not claimed.

The final source-selected unit run passes91 tests
(`private/taskbar-followup-20261211/release-unit.log`). Eight extended focus
cases passed in `focus-sync-gate/summary.json`; the subsequent stale-Undo
transition has its targeted physical regression in `undo-context-regression/`
and actual guest capture. Fifteen wizard scenarios and five named native row
comparisons pass against the scoped candidate in `candidate-wizard-final/`.
This is not an all-green full check-ui claim: the unrelated dirty Themes import
failure remains outside this release.

A verified working snapshot is recorded in
`private/taskbar-followup-20261211/working-snapshot.json`.
The native-input helper's uppercase QEMU-keycode bug was also corrected and has
two tests; it was a harness failure, not a product defect. Interrupted mixed
input runs and the cursor-over-art capture were not counted as acceptance.

Installer-stage validation also found the new asset builder returned None,
which the committed preparation pipeline could not extend into its manifest.
It now returns the nine asset records. A private-input integration test passes
manifest creation and unchanged cache round-trip without rebuilding. This
setup-path correction does not change the delivered runtime image bytes.
