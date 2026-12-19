# Desktop Themes: all shipped pending previews

Fresh original Plus95 comparison completed for Current Windows settings and all
13 actual shipped presets. The live chooser contains15 entries: Current,
13 presets, Other. No Previous entry was present. Each selection was committed
through the actual dropped chooser and captured after the native JPEG-import
progress had closed. Two original reference checkpoints restored exactly, with
unchanged media and running status. No theme Apply, Save or Delete was performed.

Native conditions: OSR2.5/4.0.1111 C, THEME applet4.40.0.310,800x600,8bpp,
96dpi,LCID1033. Actual native frame591x451 at104,60; SPI workarea800x572.
Implementation comparison uses physical XTest/GDK captures at800x600,24-bit
Xvfb with logical256-color configuration and original fonts. This does not
accept native8bpp realization, full applets or applied desktop effects.

Every preview region is393x333 (130,869 pixels), independently cropped from
unmodified full captures. Both delivered focus166 and held body167 give:

| Preset | Delivered differing pixels | Held differing pixels |
| --- | ---: | ---: |
| Dangerous Creatures |107322|107260|
| Inside your Computer |102282|102282|
| Leonardo da Vinci |106516|106514|
| More Windows |71878|71696|
| Mystery |97361|97156|
| Nature |108900|108844|
| Science |103175|103165|
| Sports |99730|99614|
| The 60's USA |102829|102834|
| The Golden Era |104695|104631|
| Travel |105467|105461|
| Windows95 |99870|99833|
| Windows Default |358|358|

Exact shipped previews:0/13 on both sources. The separate Current specimen is
exact on both. Full-window records retain the delivered frame's two missing
rows and all other differences. The fixture lacks a screen saver provider;
checkbox300 therefore differs for preset states. This limitation is recorded,
not masked into a success result.

Evidence: `private/theme-preview-matrix-20261219/matrix.json` SHA256
`bdf4a1c36a563be9b3396e6305f0ce5975a259444c42d8e07f6be510649a2e1a`;
`gallery.html` links all42 preview images and independent raw screens.
`historical-audit.json` proves all13 SHA-pinned legacy native previews match
these fresh originals exactly, using measured crop119,129. Legacy STATE.TXT's
119,128 was explicitly unmeasured and must not override the pinned profile.

A later historical private renderer has26 archived captures (13 per viewport)
that also match the fresh originals exactly. Earlier metadata reporting2/13 or
12/13 is stale for those later images. However, those historical runs lack
source/asset fingerprints, so none establishes acceptance of today's code.
`private/theme-advanced-audit-20261219/historical.json` records the independent
recount. Recover the bounded existing renderer/dependency closure, rebuild from
pinned assets and rerun the complete matrix before promotion. No baked per-theme
reference screenshot may substitute for working preview rendering. Complete
Apply/desktop/Explorer and customization workflow gates remain separate work.

## Fresh recovered renderer qualification

A separate private source176 successor now reproduces all13 stock previews from
code: source manifest `a9dc8cdc58771db161df0b2baccb435ac45ca0200fd499ecaf681979b5bc41a2`,
asset manifest `238822e025fa633e254d9fe6fb5d99ff933ce916dca8341754abd7baa4eaa0b7`.
All2818 base assets are preserved;89 scoped original/derived asset inputs are added.
The native palette library ABI/bytes remain unchanged. No reference-scene PNG is
used as runtime input. Fifty-two independent stock comparisons (13 x first/repeat
selection x two viewports) and both Current samples are exact. Four bitmap-fault
scenarios recover to native output, and centered preview labels now match.

Evidence: `private/theme-preview-integration-v2-20261219/REPORT.md` and
`private/theme-advanced-audit-20261219/second176/acceptance.json`, SHA256
`6dccd4e53048eb1a68ef07806c4eae476c7c5df64ad0919c15535e3f99f7c2d8`.
178 applicable units and50 unchanged default primitive raster cases also pass.
Warm drawing median1.07/1.10ms; synchronous preparation median164/166ms on the
recorded host. No whole-applet or near-instant cold-load claim follows.

This recovered renderer is NOT deployed or promoted yet. Turning Nature Colors
off still incorrectly leaves the preview unchanged (native changes39,142 pixels).
Component combinations,89-asset installer integration, merging the current R2
focus source, #210 actual Previews workflow, source normalization, actual guest
Apply/restart and desktop/Explorer effects remain required. Existing fixture
#200/#300 state discrepancies are not silently classified as hardware limits.


## Current integrated source qualification

A new execution on source193 `40bb71afc2bfa111088d4bcee2c8dbf33efad890554a0cad822e9bc9da060a82` and3004 assets `cddf8978ae5344ca6d961b16b61a0bfb24724ae6a912eba89b078c0e31537e5d` matches all52 preset first/repeat samples plus4 Current samples at800×600/1280×720. Actual XTest chooser Down/Return, settled GDK captures, clean fatal-callback logs, loaded source paths and complete before/after inventories are recorded in `private/theme-preview-v24-20261219/acceptance.json` (693a6e8fb7ec906a1a61198b24808e46e5d4fc484d02c0408d5948124317d612). The original references are unchanged.

This replaces the historical delivered0/13 as the current pending-preview result for that bound source, while preserving the old failures above. Qualification is the393×333 preview region, native OSR2.5 Plus800×600/8bpp/96dpi versus owned24-bit Xvfb/logical256. It is not native1280 hardware, full-applet, all-palette or applied-desktop acceptance. V25 changes only Run input handling; preview dependencies/assets are unchanged.
