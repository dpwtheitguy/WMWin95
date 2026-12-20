# WordPad theme menu metrics — 20 December 2026

Status: fresh menu bands accepted only for the named Plus conditions;live/full
app/theme parity remains incomplete. Regular V38 is unchanged.

## Corrections

The six-pixel menu margin is replaced with the measured font character cell:
(width of uppercase+lowercase ASCII alphabet//26+1)//2. The same margin controls
heading width and text origin. The underline uses ascent+1 instead of a fixed
row12. GTK keeps the original sole AccelLabel,mnemonic target and MenuItem.
Font-cell preparation occurs in the appearance update callback,not warm draw.
Painter.menu_text's new explicit underline argument leaves its other consumers'
legacy behavior unchanged until independently migrated.

Private evidence root:
`/home/dwilson/Documents/Windows95/private/wordpad-current-20261220`.
The reused Plus OSR2.5 native13-preset packet is externally sealed,with exact VM
restoration and source/build/binary identities. Separate classic/IE4 native
inputs remain in the prior typography gate;no Plus evidence is inherited by
RTM,retailSP1,OSR1 or unsupported profile/font combinations.

## Exact gates and guest input

`menu1-final-band-gate/result.json`:13 complete fresh normal menu bands and78
item rectangles match exactly,157472 pixels,no masks. The public source-bound
checker is dev/check_wordpad_menu_bands.py;it validates native pins,source
inventory,full asset inventory/provenance and matching capture conditions.
The frozen pre-change source fails11 of13 bands,including the measured item
width/underline defects. An intermediate margin-only renderer still failed
underline pixels;those failures remain preserved.

`menu1-prior-typography/result.json` retains90 exact prior region comparisons,
727848 pixels across prepared native configurations.59 targeted tests pass,
including font-dependent width,ascent underline,legacy baseline and a warm-draw
guard that rejects alphabet measurement during painting. These are tests and
region comparisons,not counts of distinct implemented app features.

Two source/asset-bound non-admin owned-display jobs repeat13 controller-driven
Apply/retention flows each at800×600 and1280×720. Every one of312 actual GTK
heading rectangles matches the independent native geometry. Each preset also
passes real XTest File click→Edit hover→Escape and Alt+E→Escape:26 menu flows.
Two prior Close-edge checks still pass.104 images preserve52 plain windows and
52 open File/Edit states. Open-popup images are input evidence,not native popup
artwork acceptance;command inventory and accelerator spacing remain unfinished.
The reusable payload is dev/wordpad_menu_matrix_ui_case.py,with the existing
owned supervisor plus WIN95LX_PRESET_NAMES and WIN95LX_MENU_RECTS inputs.

215-file candidate-menu1 changes only menu_typography.py and widgets.py from
candidate-caption1. Complete source/assets inventories pass before and after
both guest runs. No runtime package,service,asset extraction or timer is added.
Two negative tests reject stale cached assets and native binary pins before
creating comparison output. These checks do not replace final physical input,
performance,DPI,Apply/Cancel or persistence acceptance.

## Whole-window and live-color failures remain

`menu1-comparison/summary.json`:16 of52 full600×411 comparisons are exact;36
fail,690734 differing pixels of12823200. This improves the prior8 exact and
714296 differences but does not accept the app. Half match native800 viewports;
the other26 test the fixed window in Linux1280 against native800. Native8bit and
Linux24bit/logical256 conditions remain distinct.

Fresh Mystery,Nature,Science and60s now join stock/Dangerous as exact complete
windows at both sizes. Caption icons,Travel's missing glyph size,caret phases
and existing-window surfaces remain incomplete.

`menu1-guest-band-gate.json` deliberately preserves a failed broader assertion:
all26 fresh guest menu bands match,but14 of26 existing-window bands fail.
Thus38 of52 actual guest bands are exact,with163944 differences in629888 pixels.
The fresh primitive pass is not a blanket live-window pass.

Sampled native existing Menu backgrounds already use the correct current theme
color;the corresponding implementation samples match color_256 fallback results.
For example,native(191,167,159) becomes(204,153,153). Seven samples and the exact
quantizer outputs are preserved in menu1-palette-observations.json. This refutes
assuming all such differences are native birth-color retention. The raw frame
color count,coverage ownership and conversion trigger still require tracing.
Next,qualify system-role pixels through the palette filter with bounded
painter-order masks;do not blanket-exempt widget rectangles or match pixels by
RGB. Preserve all exact fresh/menu and prior typography gates. Whole Themes,
Control Panel and functional-level parity remain open;no visible VM promotion.
