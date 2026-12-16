# Calculator Standard artwork and menus — measured states accepted

The default 276×272 Standard Calculator window now matches the original IE4
OSR2.5 capture exactly at 800×600 and 1280×720. Full Edit/View/Help popups and the
measured negative, decimal, memory, division-by-zero and keyboard-held 7 states
also match their recorded original regions at zero differing pixels. This is
bounded visual acceptance, not complete Calculator acceptance: Scientific mode,
unmeasured states and installed-guest validation remain open.

The application uses original MS Sans Serif 8 menu/readout glyphs and actual
System 10pt keypad glyphs from `vgasys.fon` FONT 31. Shared native bevels and real
Gtk.Button effects remain in use. Root staged the new font through
`tools/stage_calculator_assets.py`, with original source/output hashes in
`private/shell-assets/calculator-art-provenance.json`. There are no finite
key-label screenshots or complete popup screenshots in the renderer. Dynamic
readouts consume the live model/label; native error wording is applied only to
verified DivisionByZero cases. Generic InvalidOperation wording remains unchanged.

Edit now has clipboard-dependent Paste capability. View contains Scientific
above checked Standard; Help has its native separator. Actual GTK menus retain
navigation, mnemonics, accelerators and activation while app-specific bitmap row
painting supplies measured geometry/raster. Menu-active Enter/Escape are owned
by the menu, preserving pending arithmetic. Scientific explicitly reports that
its implementation is unfinished and keeps Standard active. Fonts/check surfaces
are cached after assets bind. Destroy disconnects the singleton clipboard signal;
queued asynchronous clipboard callbacks ignore a closed window.

## Final source and evidence

Frozen `src/win95lx/apps/calculator.py` SHA256:
`0c95dbb3536cb2fe71428cafac9058d7cd7c72c3382eb92dac136cdcba323e52`.
The isolated wrapper is
`private/calculator-menu-20261212/src/win95lx/shell/accessories.py`, identical to
root's `private/game-menus-20261212/accessories-frame-only.py`, SHA256
`3bf65a5a0b8a847e2ebd850ebf8caf1f32c3d39f9051e1b913aee42b02cbc73e`.
Calculator opts into root's frame padding/spacing/native-edge correction; shared
wrapper changes belong to root. No shared file was edited by this agent.

`dev/check_calculator_menus.py` passed in owned isolated Xvfb at both resolutions,
with 60-second per-run bounds. Each final run contains seven scenario summaries
and 17 region comparisons, all zero-difference. Four pure arithmetic tests passed
in `tests/test_calculator.py`: native division/reciprocal-zero messages, CE/C/digit
recovery, retained memory and unchanged generic InvalidOperation wording.

Final reports, logs and actual GUI captures:
`private/calculator-menu-20261212/teardown-final-800/report.json` and
`teardown-final-1280/report.json`. Executed source/asset hashes are pinned in
`private/calculator-menu-20261212/source-manifest.json` and verified unchanged.

| Named region/state | Result at both resolutions |
| --- | --- |
| Whole default 276×272 window |0 differing pixels|
| Caption, menubar and Standard body |0 each|
| Initial readout, empty memory indicator, Back/CE/C and keypad |0 each|
| Full Edit 109×40, View 91×40 and Help 126×49 popups |0 each|
| Negative, decimal and stored-memory readouts |0 each|
| Active memory indicator |0|
| “Cannot divide by zero.” readout |0|
| Key 7 keyboard-held raster |0|

Physical XTest checks open all menus, close them with Escape without clearing
arithmetic, invoke Copy with Return rather than equals, open Edit with Alt+E,
change real clipboard contents and paste, and evaluate with closed-menu Enter.
The test asserts exact model and label state before dynamic captures. It also
holds/releases a real pointer on 7, verifying no action before release and one
action on release. The native held 7 source used a held keyboard key and draws
that button normally: it does **not** qualify native pointer-pressed artwork.
That separate pointer-held capture is retained without a native pixel claim.
Clipboard signal teardown and both queued capability/direct Paste callbacks after destroy are checked. Independent review identified the latter direct Paste path, which now also ignores a closed window.

The earlier `final-*` dynamic captures omitted settling after direct model changes
and retained stale 5. artwork. Root's visual review identified the test defect.
Those dynamic figures are withdrawn. Corrected `settled-*` captures proved the
readout font exact; subsequent native frame/memory/heading/error fixes produced
the final all-zero results above. Rejected/intermediate evidence remains private.

## Native references and remaining work

IE4 originals are `private/game-menus-20261212/calc-{normal,e,v,h}.png`, with
source-menu command identity in `calc-resources.json`. Full popup rectangles are
Edit `[47,84,109,40]`, View `[77,84,91,40]`, Help `[112,84,126,49]`; outer face bands,
bevels and full margins are included. Implementation popup origins differ only
by the recorded window-position offset.

Independent Plus originals are in
`private/calculator-menu-20261212/plus-{normal,edit,view,help}.png` plus negative,
decimal, memory, error and keyboard-held captures. Native sessions saved recovery
checkpoints first and restored them after capture; receipts are `plus-capture.json`
and `plus-dynamic.json`. Input was keyboard-only, so no swapped-button assumption
was used. Existing reference windows/state were restored. Source identity:
OSR2.5 prepared configurations, 96dpi/default colors/original fonts. No RTM,
retailSP1, OSR1, OSR2 or OSR2.1 acceptance is inherited.

The installed nonadmin desktop must still qualify actual packaged source/assets.
Remaining work includes Scientific functions/bases/statistics/settings/layout,
full arithmetic/error/clipboard edge behavior, unmeasured pointer-pressed/focus
states, Help/About visuals, theme variants, viewer scaling, other native profiles
and broader physical guest scenarios. Standard measured states can be delivered;
Calculator must remain labeled incomplete as an applet.

## Independent classic reference check — December 16

The frozen final source was additionally checked directly against the independent
classic captures `private/minesweeper-fidelity-20261212/classic-calc-{normal,e,v,h}.png`.
All eight comparisons passed at zero differing pixels: the whole default window
and all three full popups, each against the existing 800×600 and 1280×720 actual
implementation captures. No production file or VM state changed for this check.
This establishes evidence for the recorded classic states themselves, rather
than inheriting their acceptance from IE4.

Classic native rectangles: window `[66,66,276,272]`, Edit `[69,106,109,40]`,
View `[99,106,91,40]`, Help `[134,106,126,49]`. Frames show active Calculator,
Standard mode, empty memory and 0.; Copy selected with Paste disabled, Scientific
selected with Standard checked, and Help Topics selected above its separator.
The pointer lies outside the compared regions. Original frames are 800×600; the
prepared reference is OSR2.5 classic/pre-IE4. The supplied four frames do not carry
per-capture API receipts for DPI, depth, locale or component versions; these
conditions are not inferred from equality. No other release or dynamic classic
state is accepted by this comparison.

The reproducible comparison and input hashes are retained in
`private/calculator-menu-20261212/classic-cross-profile/compare.py` and
`classic-cross-profile/report.json`, bound to final Calculator source SHA256
`0c95dbb3536cb2fe71428cafac9058d7cd7c72c3382eb92dac136cdcba323e52`.

## Menu tracking correction — December 16

Actual guest UAT exposed a missing interaction gate: moving from open Edit across
View/Help left Edit open, although all static pixels matched. The old fixture
only clicked headings independently. It also missed a held-heading drag released
outside, which the new physical regression reproduces as a failure on the frozen
baseline. Host automatic heading hover passed while guest hover failed; host
success alone was not accepted as guest behavior.

The new candidate preserves the original GtkAccelLabel as the sole MenuItem child
and paints its full allocation after GTK's normal drawing. Removing the Overlay
and DrawingArea preserves native menu-shell enter/grab routing and label semantics.
The label's accelerator widget is cleared after accelerator registration so its
invisible accelerator width does not inflate the popup. A narrowly scoped release
handler cancels outside all popups/headings; GTK still handles row releases, so
commands invoke exactly once. No custom hover timer or global grab manager was
introduced.

Candidate Calculator SHA256:
`902979b72a6cc5daafcc7bc80dd7484afcb57b11c51f8688258db5652479de1e`.
This candidate uses the complete exact installed source tree from
`private/calculator-delivery-20261216/installed-source/src`, copied to
`private/calculator-tracking-20261216/src`. Only Calculator changed. The full-tree
receipt `private/calculator-tracking-20261216/scope-before-uat.json` passes an
explicit Calculator-only allowlist, including non-Python files, additions and
modes; it supersedes earlier selected-file host scope assumptions.

`dev/check_calculator_menu_tracking.py` passes four physical XTest scenarios at
both resolutions: click-open heading hover, Alt+E-open heading hover, held press
sliding Edit→View→Help→Help Topics with one callback on release, and outside
release cancellation with no callback or arithmetic change. Evidence is
`private/calculator-tracking-20261216/sole-label-800/report.json` and
`tracking-1280/report.json`. The baseline outside-release failure remains in
`baseline.log`. Both full visual fixtures also pass all 34 comparisons at zero
pixels in `pixels-800/report.json` and `pixels-1280/report.json`, including full
default window and all popups. No production/shared module other than Calculator
was edited for this correction. Actual guest revalidation is owned by root and
remains required before treating the tracking issue as delivered.

Actual guest retest of the sole-label candidate still failed heading hover on
both click-open and Alt-open paths. Root retained
`private/calculator-delivery-20261216/tracking-{click,alt}-hover-{view,help}.png`.
Therefore host tracking passes do not close delivery of this issue. Both host
and guest report GTK3.24.41. Root confirmed the QEMU Virtio Tablet source is TOUCHSCREEN, while the
XTEST pointer source is MOUSE. `gtk-touchscreen-mode` is false: GTK chooses
touch behavior dynamically from the event source device. The legacy Notepad
touch caret handle agrees with this diagnosis. Root is correcting the VM
pointing-device setup rather than adding fake app hover behavior; actual-input
delivery remains pending that correction. No further widget changes were made. Static pixel acceptance remains separate from
this failed actual-input gate.

## Actual guest input closure — December 16

The permanent default development launcher now uses the USB absolute pointing
device. `private/calculator-delivery-20261216/cold-input-source.json` passes after
a cold boot: `QEMU QEMU USB Tablet` is a GDK MOUSE, the expected mouse exists and
the legacy touch device is absent. The old `QEMU Virtio Tablet` was classified
as TOUCHSCREEN; `hotplug-device-sources.json` records the two classifications
side by side. `gtk-touchscreen-mode` remains false, confirming that this was
per-device GTK behavior rather than that global setting. XTEST was always MOUSE,
which explains why its hover success did not establish actual tablet behavior.

Root's actual USB gestures now pass View/Help hover switching, held Copy and
outside-release cancellation. I inspected `usb-hover-view.png` and
`usb-hover-help.png`: the corresponding popup is open under its heading and the
previous popup is closed. `usb-held-copy.png` and `usb-outside-release.png` show
closed menus after the respective root-driven gestures. The actual gesture
results come from root's UAT; screenshots establish the visible states rather
than independently proving callback counts. No app-specific fake hover behavior
or additional widget change was needed after correcting the device setup.

Root reports combined release `28bd134a34d26b90`, containing Calculator source
`902979b72a6cc5daafcc7bc80dd7484afcb57b11c51f8688258db5652479de1e` and the
combined wrapper beginning `817137`. Root also retained the prior zero-difference
guest default/full-menu comparisons and six dynamic native region comparisons.
The independent cold input receipt closes the device contract; final cold
Calculator smoke and a verified recovery snapshot remain in root's consolidated
guest delivery workflow. No Scientific or unmeasured-state acceptance is added.

Input receipt, screenshot hashes, inspected observations and scope are recorded
in `private/calculator-tracking-20261216/guest-input-closure.json`. This addendum
supersedes the pending actual-input status above for the recorded USB gestures;
it does not extend the default VM contract to unrelated physical hardware.

## Native explanation dialogs — December 16

Calculator Help Topics and the Scientific-unavailable explanation now call the
shared `apps.dialogs.message_box(..., Gtk.MessageType.INFO)` instead of constructing
a raw Gtk.MessageDialog. The unused `run_dialog` import was removed. Existing
original information-icon artwork, bitmap caption/text and native commands are
reused; no new asset, package or service is introduced. Full WinHelp and the
Scientific application mode remain explicitly incomplete.

Final Calculator source SHA256:
`4d897356a1b3ac1a058d3635f0a079aa5ac493102f9a3e1ce012d6d626f30743`.
The prior 902 candidate remains preserved in
`private/calculator-tracking-20261216/src`; the new candidate is
`private/calculator-dialogs-20261216/src`. Full-tree `scope-final.json` passes with
Calculator as the only allowed/actual changed file.

`dev/check_calculator_dialogs.py` passes three owned physical scenarios at both
resolutions: Help Topics opens the shared native Cairo canvas and closes with
Escape; Scientific explanation closes via its OK button; Help Topics closes via
its caption Close button. Each case verifies original-art canvas/commands,
unchanged arithmetic, restored Calculator X input focus and no remaining menu or
modal grab. I inspected the resulting Help/Scientific captures. The same fixture
rejects the 902 raw-dialog baseline, retained in `rejected-902-baseline.log`.

Evidence is `private/calculator-dialogs-20261216/native-{800,1280}/report.json`,
screenshots and logs. Initial full-window/menu/dynamic collateral remains exact:
`pixels-{800,1280}/report.json` passes all 34 comparisons at zero pixels, and the
four arithmetic regression tests pass. Reports/imported/live source hashes were
verified unchanged in `source-manifest.json`. Each UI run was bounded to 60 seconds
on an owned Xvfb. This qualifies the shared native explanation flow and its input
behavior; it does not claim the original WinHelp interface or a completed
Scientific implementation. Root owns final combined guest delivery identity.
