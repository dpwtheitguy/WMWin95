# Taskbar tabs and compact menu — implementation progress

The full active goal is **incomplete**. Always on top still needs a real separate
stacking surface so raising the taskbar cannot raise the entire desktop over apps.
The new tab/compact changes are in the worktree, **not deployed**. Test VM remains
release1a1576b59e47281a with the earlier menu-gesture fix.

## Changes and measured evidence

Replaced equal-height synthetic tab buttons with independently captured OSR2.5
IE4 strips for both pages, selected/unselected and keyboard-focused states.
Retained live page controls. Corrected checkbox HWND hit rectangles to183×16
at y225/256/287/318, mnemonic assignments and focus outlines. Clicking a tab
retains its keyboard focus; arrows switch tabs; Ctrl+Tab moves to an enabled
page control. Initial enabled checkbox receives focus while Always on top is
still disabled. The Programs artwork initially overpainted the tab seam; the
render check exposed nine wrong pixels and the final tab strip is painted last.

Compact menu uses107×194,20px rows,8px separator gap, no branding sidebar.
Normal and all nine selected root states match the original full menu with
**zero different pixels**, at800×600 and1280×1024. A separate measured hit/selection
origin was one pixel above the icon row; the selected-state check exposed and
corrected this. Text origin, arrow Y, separator and top bevel were also corrected
against native pixels rather than updating expected captures. Icons/masks come
from independently captured normal/selected native pairs; no runtime extraction.
Small-icons Apply updates actual drawing, shared row geometry and hit targets;
persistence and Cancel tested. Preview now uses the native compact-menu state.

`dev/check_taskbar_tabs.py` checks four tab-strip states, ten full compact menu
states, real XTest tab click/focus, keyboard arrow transition, Settings hover,
Apply/Cancel and persistence. Evidence:
`private/taskbar-tabs-matrix2-20261211/report.json`,
`private/taskbar-tabs-matrix-large-20261211/report.json`.
Existing taskbar functional checks and menu pointer regression pass under
`private/taskbar-existing-regression-20261211/` and
`private/taskbar-menu-regression-20261211/`. Full check-ui not run yet.

## Independent profiles and remaining acceptance

Original inputs: `private/taskbar-fidelity-20261211/ie4/synced-*`,
`plus/synced-*`, `classic-clean-*.png`, `ie4-small-start-confirmed.png`,
`ie4-small-selected/row-*.png`.
`tab-profile-comparison.json` shows four Plus/IE4 tab-strip states identical.
Classic tab strips differ (1314/1662/1802 pixels in recorded comparisons), and
its compact root uses a different width/row spacing. No classic inheritance or
universal-profile acceptance is claimed. The product baseline is IE4. RTM/OSR1
not tested. Classic metadata capture failed earlier; these later classic captures
were physically observed after closing Finished DOS windows, at origin78,64.
IE4 small-icons setting was restored to unchecked/applied; screenshot
`ie4-restored-confirmed.png` verifies it. Classic's existing checked value kept.

Still required: Always on top implementation and effects, real guest delivery
and input at both font scales, full sheet/preview/checkbox focus comparisons,
additional keyboard/failed-write recovery tests, profile-specific classic support,
and remaining applet workflows. Tab/compact regional matches do not accept the
entire applet. No new packages/services. Private-input inventory and asset-cache
dependencies updated for tab strips and selected-icon capture pairs.

## Subsequent stacking implementation (same day; worktree only)

Always on top is now enabled in development, backed by a separate shaped,
non-focusing GTK/X11 dock surface. Off hides this surface and paints the bar
beneath internal windows. On paints the bar above native applications; open
Start/context regions join its shape. Root SubstructureNotify events maintain
stacking for foreign X11 windows as well as GTK apps. This uses existing libX11,
no window redirection and no new polling timer. The paint surface and shape are
cached. GTK map/focus/click emission hooks preserve application focus, deliver
an outside native click once, and close Start. Application areas outside the
shape remain clickable. Keyboard menu focus returns to the prior application.

New test `dev/check_taskbar_stacking.py` passes real XTest/native-window overlap,
a foreign non-GTK X11 client, on/off, input pass-through, Start click, outside
native click exactly once, auto-hide and reveal. Evidence:
`private/taskbar-stacking-cached-20261211/report.json` at800×600,
`private/taskbar-stacking-foreign-120-20261211/report.json` at1280×1024/120dpi
(the latter predates the surface-cache optimization; affected latest96dpi test
passes). Both tests are wired into check-taskbar-ui. No full check-ui run yet.

Defect discovery exposed desktop focus raising the fullscreen shell over the
application when clicking Start. Dock input now avoids desktop focus, and the
menu takes keyboard focus separately. A second failure showed outside native
clicks left Start open; an emission hook closes it without swallowing/replaying
the native click. A complete checkbox-region comparison exposed labels one
pixel too low; corrected them. The full183×109 checkbox/focus region now exactly
matches native IE4. Evidence:
`private/taskbar-enabled-checks-aligned-20261211/report.json` (four tab states,
checkbox region, ten compact states, persistence and physical tab click).

The introductory remaining-work statement describes the earlier checkpoint;
stacking is now implemented locally. Goal remains **incomplete** until candidate
assembly, actual guest deployment/physical checks, profile review and final
regression/performance acceptance. Override-redirect popups/tooltips and foreign
client outside-menu dismissal need explicit review; current GTK outside-click
proof must not be generalized to all toolkits. Do not mark the applet complete.

## Guest release gate — held, reverted to prior release

Scoped candidate assembly is reproducible with
`private/taskbar-delivery-20261211/assemble.py`: HEAD source plus only taskbar
hunks/modules, excluding unfinished wireless/recycle work. Candidate tab and
stacking fixtures pass (candidate-tabs/report.json and candidate-stacking/report.json).
The supplied runtime packages were already installed: libX11 2:1.8.7-1ubuntu0.1,
python3-cairo1.25.1-2build2 and python3-gi3.48.2-1. No package install occurred.
Snapshot `before-taskbar-layer-20261211` was created and verified before delivery;
HMP inventory is preserved in the candidate directory.

Further tests found that native override-redirect popups must remain above the
dock. Root stacking now queries mapped ordinary children in a short server-held
transaction and places the dock directly above the highest ordinary window,
rather than raising it over popups. The hold protects child lifetimes during
QueryTree/GetWindowAttributes; it does not redirect/manage other windows.
`taskbar-stacking-popup-120-20261211/report.json` verifies popup priority.
The surface is now bounded to bar/open-menu extents with translated pointer
coordinates, instead of a fullscreen surface. `taskbar-bounded-surface-20261211/`
passes overlap, popup, focus, outside-click-once and auto-hide checks. This also
reduces default surface storage from full-screen to one28px bar.

Actual guest testing exposed a **release-holding framebuffer discrepancy**:
X11 root captures show the complete correct desktop while QEMU screendumps and
the displayed scanout lose most of it, often retaining only the clock. Guest
has modesetting/virtio without glamor. Tried shape-before-map, bounded surface,
ShadowFB (verified enabled), whole-scene composition and a complete guest reboot.
Startup sometimes appeared correct but interaction reproduced the artifact.
No attempted workaround is accepted as a fix. The whole-scene composition
experiment was removed from the worktree because it did not solve the defect.
The experimental ShadowFB file was removed. Preserve failed captures and candidate
releases; do not replace their evidence with later output.

Attempts: c7d453f45121df18, d48b9acd4a2c5eba, b3ea2883e0f2b9d9,
2d56bf6749d8ff38. All remain **unaccepted**. Compare
`guest-after-properties-delay.png` with `x-properties.png` in the delivery
directory for independent QEMU/X11 evidence of the discrepancy. Fresh boot
captured in `guest-fresh-boot.png`; subsequent `fresh-properties.png` reproduces.
Current test VM was restored to prior accepted menu-fix release
**1a1576b59e47281a**. No user editor was open during these session resets.

Next: verify baseline after rollback, isolate virtio scanout/GTK surface damage
with a minimal reproducer and an alternate VM graphics device if necessary,
then redo actual guest Properties/Apply/Cancel/stacking/persistence checks and
final performance/profile gates. The active goal is incomplete; this is not a
request to shrink it. No final complete-app or whole-feature fidelity claim.

## Rendering isolation, actual option effects and native frame progress

The scanout discrepancy reproduced with a minimal independent GTK popup on the
prior accepted release, including after a fresh QEMU process. Standard VGA also
reproduced it, so virtio alone was not established as the cause. Plain vector and
image-grid test windows rendered correctly; evidence lives under
`private/taskbar-isolation-20261211/`. PageFlip=false and GDK_RENDERING=image did
not establish a fix. Those experimental settings were removed; original virtio
GPU and default GTK rendering were restored. Launcher `--video std` is an
explicit diagnostic option; default remains virtio.

Starting `xcompmgr -a` (automatic server-side compositing, no shadows/fades) with
the session retained the desktop through independent-popup and actual taskbar
interactions. An on/off/on trial did not reproduce failure immediately on stop,
so it is not claimed as a clean reversible causal proof. Restarting X with the
compositor and default GTK rendering also passed; actual virtio candidate checks
then passed. This is bounded validated operating configuration, not a claim that
we fixed a kernel/GPU bug. Installed xcompmgr1.1.8-1, libxcomposite1
1:0.4.5-1build3, libxrender1 1:0.9.10-1.1ubuntu0.1; resolver log preserved and
runtime/session setup recorded in installer dependencies. No install on click.
The session starts this plain compositor before the shell. GTK renderer option
documentation: https://docs.gtk.org/gtk3/running . Experiments using software
shadowing and whole-scene composition were not accepted and were rolled back.

Actual release b3ea2883e0f2b9d9 was byte-verified against the scoped candidate
before activation. QMP screenshots show correct desktop and enabled controls.
`guest-top-effects.json` records actual native-window overlap: before/apply-pending
pixel stays taskbar gray192,192,192; Apply-off exposes native red255,0,0; Apply-on
restores gray. `guest-small-start.png` proves compact Start after actual Apply.
Original default small-icons setting was subsequently restored to false.

Native frame work then removed1934 remaining full-sheet differences. Static
frame/page art is independently captured, live controls cleared/repainted.
Programs button HWNDs were aligned with measured IE4 geometry (Add78px,
Remove80px, Advanced/Clear78px) and the old classic page body is no longer mixed
into the IE4 frame. Full default and tab-focused Options sheets compare exactly
locally. Release a28b8e93daddb7c1 gives **zero differing pixels across the actual
344×400 Options sheet** in QMP capture:
`guest-native-options-focus-exact.png` / corresponding JSON. Earlier mismatched
captures remain preserved with their state errors. No whole Programs workflow
acceptance is inferred from frame reuse; Add/Remove Shortcut wizard still absent.

Guest keyboard testing exposed a second issue: the caption Close hit shares
Cancel's action, so the base focus-order deduplication put Cancel ahead of page
controls. Taskbar's focus order now excludes caption-band hits and preserves
footer Cancel after OK. This final focus-order correction and the subsequently
requested context placement fix are local/candidate tested, but not deployed yet.
All default captions/checks/buttons remain rendered through native/measured
assets and shared controls. The original taskbar goal remains active until final
candidate delivery, guest focus/input/persistence and final test/performance gates.
The new context request is tracked separately in TASKBAR_CONTEXT_PLACEMENT_2026-12-11.md.

## Reference-origin correction and final regression discoveries

A later scalar native GetWindowRect measurement in
`private/taskbar-context-20261211/classic-2/metadata.json` proves the classic
Properties origin is **78,65**, not the earlier assumed78,64. Recomputing with
that independently measured origin gives zero tab-strip differences for classic
Options normal/focused. The earlier `classic-clean-programs.png` was also
mislabeled: visual review shows Options still selected. It is excluded, not
profile-variation evidence. A visibly selected Programs tab in
`taskbar-context-20261211/classic-0/screen.png` gives zero normal-tab differences
with the measured origin. Classic Programs tab-focus remains not_tested. These
facts supersede earlier claims of classic tab-strip metric differences; classic
compact-menu/body-content differences remain real. Preserve both the rejected
comparison and `tab-profile-comparison-corrected-origin.json`. Do not choose a
crop solely to make it match; the new origin comes from the independent API.

Actual release88895062087372c3 validates full344×400 default and tab-focused
Options states with zero differences: `final-options-default.png`,
`final-options-tab-focus.png`, `final-guest-visuals.json`. Properties-row capture
in that same file had63 cursor-contaminated pixels and is not accepted as a row
match; local/native cursor-free row comparison is exact. A subsequent attempt
to park the cursor exposed spurious GDK virtual FocusIn dismissal. XGetInputFocus
proved the taskbar still owned keyboard focus. The worktree now queries actual
X11 focus before accepting a focus-transfer dismissal, and observes real layer
FocusOut for foreign clients. Regression covers virtual FocusIn, hover outside
without click, outside click once and destroy with an open menu; display teardown
is guarded against querying a closed X connection. These latest changes still
need guest delivery.

Broad `make check-ui` was actually attempted. Environment repairs supplied
private xauth/PyGI bridge and removed inherited WAYLAND_DISPLAY. Themes and the
printer/drag/popup/scrollbar/accessibility/button/font/multimedia/sound groups
passed before old Control Panel and Mouse fixtures failed because they targeted
nonexistent `$temporary_home/Desktop` instead of `shell.desktop_folder`. Those
fixtures now use the real disposable shell desktop; product error semantics were
kept. Logs are under `private/taskbar-suite-tools/`.

The sprint regression then hung while creating a second Shell. Root monitors
competed for immediate adjacency above the highest ordinary window, generating
an endless restack loop. The owned live runner/child were inspected and stopped;
`two-shell-ordering-loop.png` preserves the state. Stacking now recognizes
_NET_WM_WINDOW_TYPE_DOCK peers, excludes them from ordinary/popup comparisons,
and moves only when a real stacking invariant is violated. New bounded two-Shell
regression counts actual restacks and rejects a storm. The resumed sprint run now
passes the previously hanging display/persistence step and subsequent palette,
browse, pattern and document tests. Full-suite remainder is still running; no
all-green claim yet. The latest direct stacking/lifetime fixture passes.
