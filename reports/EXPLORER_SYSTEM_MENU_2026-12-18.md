# Explorer system menu — 18 December 2026

Delivered in development build `75c9896b0b08205f`: the internal Explorer popup matches twelve independently captured native states. Actual normal and maximized guest popup comparisons are exact, and keyboard dispatch/opening behavior is corrected. GTK accessory layout and full Control Panel parity are not accepted by this change. The initial drawing research and integrated validation are separated below.

## Measured reference

Prepared classic, IE4 Desktop Update and default Plus references are OSR2.5 configurations, not RTM/OSR1 evidence. The normal Explorer system menu measures **127×117**, anchored at **104,87** for a restored window at100,65. Maximized native Explorer's menu is at **0,18**. The existing internal menu was126px wide. Native SPI_GETNONCLIENTMETRICS succeeds (340-byte structure), returning **MS Sans Serif**, height−11 and weight400 for the regular menu font. Existing matched800×600/256color/96dpi reference configuration is retained; fresh menu/font metadata and actual PNG hashes accompany each accepted case.

There are **no command icons** in these original Explorer system menus. Commands are Restore, Move, Size, Minimize, Maximize, separator and default bold Close, with Alt+F4. The displayed disabled states must be read from the actual popup: GetSystemMenu/GetMenuState in this probe returned unchanged template flags and does not prove runtime enabled states.

The apparent font discrepancy primarily came from placement and decoration:

- Native label origin is24px from the popup edge; old rendering used23px.
- Native mnemonic underlines were absent.
- Disabled, unselected text needs its white emboss; selected disabled text stays gray on navy.
- Two outer menu corner pixels are black, differing from the generic window-frame helper.
- Close's bold C underline includes one further endpoint pixel. Existing default bitmap glyph doubling already matches the actual bold Close/Alt+F4 raster at this font and size; no new font artwork was necessary.

## Exact acceptance cases

`private/explorer-system-menu-20261218/accepted-cases.json` seals twelve known-state references with complete PNG SHA256, actual control bounds, profile, keyboard/mouse opening, maximized flag, selected row and native font/version provenance. Row indices include the separator:0 Restore,1 Move,6 Close. Cases are:

- Classic and IE4 restored Alt+Space: disabled Restore selected, then Move selected.
- Classic and IE4 maximized Alt+Space: enabled Restore selected, then **disabled Move selected**.
- Default Plus restored Alt+Space: disabled Restore selected, then Move selected.
- Validated classic caption-icon mouse click: initially no selection; Down then selects disabled Restore.

All twelve full popup rasters have **zero differing pixels**, no masks, against the private frozen renderer; receipt `accepted-render/results.json`. The actual pre-change guest screenshot supplied by root differs in1143 of14859 pixels over the127×117 region; official comparison evidence is `comparisons/before-guest/`.

The old provisional render named `close-selected` used an incorrect state assumption: moving the pointer outside had cleared the selection. It is **not** an accepted Close-selected reference. All End-key hypotheses and unreliable IE4 mouse attempts remain preserved but excluded from the accepted manifest. IE4 caption-icon mouse opening remains unaccepted: probe retries did not consistently identify an actual visible popup, so no variant or placement rule is inferred from them.

## Native input facts

Windows95 keyboard navigation can select disabled system commands. In maximized Explorer, one Down from Restore selects disabled Move; filtering navigation to enabled commands is inaccurate. Enter on the selected disabled Restore in classic restored Explorer closes the menu without an action. Enter on selected disabled Move in both maximized classic and IE4 also closes the menu without moving the window. Corresponding before/after captures are in the `*-enter-*` directories. Normal IE4 disabled-Restore Enter was not independently accepted.

These facts inform the parent's separate mnemonic/navigation and keyboard-versus-mouse constructor work. The drawing fixture alone does not accept event dispatch or actual Move/Size/Minimize/Maximize effects.

## Source and ownership

Private candidate: `private/explorer-system-menu-20261218/src`, based on `private/small-wins-2-20261217/guest-final-src`. Full-tree audit `scope-final.json` permits only `start_context.py` and `system_menu.py`. The former changes only SystemContext.draw and preserves the plain row API and StartContext implementation; the latter changes MENU_WIDTH to127. Frozen start_context SHA256: `99268235bbb632562658412dee623e18e676a78ed7059dc52852b229cffb345e`.

No new runtime packages, architecture requirements, private font inputs or shipped assets are introduced. Existing Cairo and staged bitmap font supply the renderer. No shared runtime files or development guest input were changed by this task.

Every reference operation restored its fresh before snapshot with zero framebuffer differences and restored original floppy absence. Initial two captures inadvertently reused the prior task's transient checkpoint names `desktop-context-before-{classic,ie4}-20261217`; those temporary slots were replaced. Prior raw evidence and prepared boot/reference checkpoints remain intact. Subsequent captures use unique system-menu/profile/state names. All original VM leases are released.

Remaining acceptance belongs to the parent: integrated normal/maximized placement, all consumer keyboard/pointer routes, native IE4 caption-icon mouse evidence, actual effects, larger viewport checks and actual guest screenshots. Whole parent-window chrome is outside this popup comparison; do not infer a frame defect from the menu's former4px anchor offset.


## Integrated delivery

Build `75c9896b0b08205f` is installed in the visible development VM. The integrated
change is exactly three modules, based on the complete146-file installed
Diagnostics build `fae5d79b979ea424`. Installed export and frozen v2 source compare
identically, including modes (`private/system-menu-20261218/installed-source-scope.json`).

The internal renderer uses its own127px width; GTK retains its existing126px
minimum. Twenty before/after GTK popup comparisons at the two viewport sizes
remain byte/raster unchanged. Mnemonic positions and actions share the command
registry. Internal menus now dispatch enabled M/S/N/X/R/C commands, navigate gray
rows, distinguish caption-icon opening from Alt+Space, and use the maximized0,18
anchor. Other StartContext consumers retain their navigation policy.

Verification:

* 13 related unit methods pass, including5 new command/registry tests.
* 22 scoped physical-input assertions pass at800×600 and1280×720. Seven failing
 baseline cases now pass. Two menu-open Alt+F4 observations are excluded: bare
 Xvfb differs from the real guest's window-manager routing.
* Public `dev/check_system_menu.py` uses sealed, hash-checked reference captures
 and the original staged font. All12 complete popup/absolute-origin comparisons
 pass with zero differing decoded RGBA pixels. The old installed renderer fails
 the same case set (27,516 differing pixels across12regions in its first RGB run).
* Actual QMP guest screenshots match native normal and maximized popups with
 **0/14,859 differing pixels**, no masks, in each case: `live-pixels-normal-r2`
 and `live-pixels-max`. The actual guest also passed Move/Right/Escape,
 Size/Right/Escape, Maximize/Restore/Close, gray-row selection and disabled Enter,
 and mouse opening without initial selection. Captures live under
 `private/system-menu-20261218/guest-*.png`.

Native references use the prepared8bpp/96dpi configuration; Cairo produces24-bit
opaque surfaces. Exact decoded color equality does not prove identical display
server modes or custom-font/high-DPI support. Native depth/DPI provenance is
recorded separately from fresh menu-font measurements. The12captures are sealed
under `private/screenshots/reference/system-menu-20261218-*`.

Host CPU drawing measurements, three samples of 500 draws with the font preloaded,
were about 0.159 ms before and 0.179 ms after. This measures only Cairo popup painting,
not input latency, boot time or guest performance. No frame-time file or service
queries were added.

Guest-input discovery: the existing USB tablet stopped receiving injected
movement after session restart although GDK still listed it as Mouse. Selecting
the existing QEMU `vmmouse` absolute adapter restored real movement/clicking. A
temporary USB autosuspend experiment did not fix it and was reverted to `auto`;
no permanent power policy or input-driver workaround was installed. This is a
VM-input recovery, not a claimed USB-driver fix. The active adapter and restored
policy are recorded in `qemu-input-after.json` and `input-policy-restored.log`.
Physical checks and screenshots above used that recovered absolute adapter.

Recovery checkpoint `before-system-menu-20261218` and working checkpoint
`system-menu-validated-20261218` are verified. Pointer opening and the corrected
menu still work after saving the latter. The gray Windows Setup components are
unchanged. Desktop context-menu replay remains a separate held candidate.


The promoted input regression was strengthened to require menu dismissal after
Maximize/Restore, then rerun at both sizes:22/22 pass with no failures. Final
receipts: `private/system-menu-20261218/input-final-800x600/validation.json` and
`input-final-1280x720/validation.json`. No runtime changes followed the guest gate.
