# Themes: native caption icon planes

Themes remains incomplete. Screen saver preview is deferred. This change delivers a reusable, tested icon stretch primitive; it does not activate a new user VM release or complete Explorer's variable-metric client layout.

## Implemented and measured

The original 16-pixel WM_SMALL bitmap remains 16 pixels even when Golden Era requests a 20-pixel small icon. Native GDI samples the color and AND-mask rows differently. The shared primitive preserves those separate planes, performs indexed AND/XOR composition against the complete physical palette, and retains qualified pixels through painting. Preparing a sprite happens outside drawing. Palette, background, source or geometry changes require preparation again.

Actual QMP framebuffer comparisons pass all 20 background cases independently in Classic, IE4 Desktop Update and Plus95 OSR2.5 configurations. The public API probe source rebuilds to the same binary used in those captures. Source icons differ across profiles; they must not be replaced with a universal shifted icon. RTM, retail SP1 and OSR1 remain not tested.

The native hook passes 158/158 regions: 60 framebuffer grid cells, 96 synthetic plane outputs and two complete Golden Era caption bands. A deliberately incorrect mask-row implementation fails 65/158, confirming the gate detects the tempting uniform-resize regression. Original offscreen GetDIBits output incorrectly blackens some nonreserved palette entries; actual framebuffer pixels are the acceptance oracle. An earlier capture helper shadowed its keyboard function; that attempt is rejected and its snapshot/media restoration retained.

Owned GTK/XTest captures pass six complete 504×23 caption bands (active, inactive and reentry at two Linux viewports), with zero differing pixels across 69,552 compared pixels. These are control raster/focus checks, not live Explorer layout or physical pointer acceptance. The reference is 800×600/8-bit/96dpi/en-US; the Linux Xvfb server is 24-bit with the qualified indexed-color pipeline. A larger Linux viewport does not establish native larger-resolution parity.

Selected unit suite: 286 tests (260 theme, 11 icon stretch, 11 caption, four reference guards). Existing caption regression passes 24/24 named regions. Relevant hooks ran; the full check-ui target was not run. Host microbench medians: preparation/resolution 335.95 µs, warm sprite paint 3.37 µs. Neither is end-to-end click latency.

## Evidence and delivery

Private packet: `private/theme-icon-sprite-delivery-20261219/`. Source manifest SHA256 `d55bf29279fd8a3952f54ae6d126b1691fd0ad676eb5603173b0a8527485dfc3`; assets manifest `da499ee835a48806b2c8ebefe8237ede92086f13760053468de4976da9e31c1d`. Final guest evidence archive SHA256 `6d7665307a903448da53b7a34868a132582f0308de6dc5d1540ca83cd54baf52`. Executed helper copies are preserved separately from subsequent validation-only guard additions.

Native inputs: `private/theme-icon-api-profiles-20261219/`, `private/theme-icon-caption-full-20261219/plus-goldenfull1/` and `private/theme-window-icon-render-20261219/`. Full inputs and hashes are pinned in `config/icon-stretch-reference.json`. No original assets or binaries are added to Git. No new runtime package, architecture or service is introduced. Native reference inputs are developer-only, not newly installed product assets.

The visible VM remains V27 (`4f240a1e2b87ff2a`); 12 normal-user preferences and modes remain unchanged. The local win95lx-controls skill now documents plane/palette ownership and framebuffer validation; its validation passed and before/after hashes are in the private packet. That local skill is outside this Git repository.

## Remaining Themes work

Bind the prepared icon to runtime profile-specific stock sources and the full realized palette. Migrate Explorer client/menu/address/status sizing and hitmaps together with caption metrics; do not stretch a saved screenshot. Then test actual Themes Apply/Cancel, persistence, failures and focus using live windows and compare complete windows against each applicable reference. Preserve the existing Save As/Delete/import and 30-scenario evidence, rerunning affected checks after integration. No whole-applet completion is claimed.

## Live client migration: reproduced defect

`dev/check_explorer_client_allocations.py` executes the actual namespace renderer with native font/metric values installed and observes Cairo clipping. Pinned native HWND rectangles independently establish the expected interior. Stock passes exactly; Golden Era fails: expected `[106,193,500,308]`, actual `[106,185,500,320]`. The viewport starts8px too high and is12px too tall. The command deliberately returns1, preserving the held gate. Evidence: `private/theme-explorer-client-allocation-20261219-v2/report.json`. Fonts-only and Metrics-only native isolation is the next measurement; no theme-name offsets are introduced.

### Native component isolation

Two additional original Plus95 runs applied only Fonts and only Metrics, verifying the selected component checkboxes and reopening My Computer. Both finished all four capture states and restored matching framebuffer/media with the VM running. Packets: `private/theme-explorer-font-metric-isolation-20261219/fonts/plus-fonts1/` and `metrics/plus-metrics1/`.

| Selection | Native interior | Executed current renderer | Gate |
| --- | --- | --- | --- |
| Stock | 106,185,500,315 | 106,185,500,315 | Pass |
| Fonts only | 106,185,500,315 | 106,185,500,315 | Pass |
| Metrics only | 106,192,500,309 | 106,185,500,320 | Fail |
| Fonts and Metrics | 106,193,500,308 | 106,185,500,320 | Fail |

The latest held geometry report is `private/theme-explorer-client-allocation-20261219-v4/report.json`: two pass/two fail. It installs the recorded NONCLIENTMETRICS fonts and dimensions before executing the renderer, seals all340 font-library files, and verifies original capture completion and zero-difference restoration receipts. These passes describe clipping bounds only; Fonts-only text raster/layout remains unaccepted. Metrics changes caption height18→23, small icon16→20 and native status bar20→24. The native rebar grows92→94 with Metrics only and92→95 with both, while Fonts only keeps92 despite its menu toolbar changing19→21. Therefore a universal caption delta is insufficient; address/rebar font realization must be measured before connecting the new allocations. The user VM remains unchanged and this failing gate prevents claiming that a caption-only match completes Themes.
