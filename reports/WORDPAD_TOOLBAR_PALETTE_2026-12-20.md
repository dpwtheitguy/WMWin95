# WordPad toolbar palette coverage — 20 December 2026

Status: scoped correction validated; **whole WordPad and release remain incomplete**.
No user desktop or native reference VM was modified. Existing sealed native
captures were reused after checking every external pin.

## Defect and implementation

The previous live-menu fix left known toolbar/status/ruler paint operations
outside the accessory's final palette collector. Existing windows could exceed
256 raw colors; final conversion then rounded their already-realized role colors.
The preserved palette1 packet demonstrates the failure, including ordinary
picture pixels with the same RGB that correctly must still be converted.

`shell.widgets.widget_painter` now shares the bounded, integer-device-origin
collector previously local to menu headings. WordPad toolbar bands, buttons,
editable combo fields, status and prepared ruler art use it. PreparedFrames
register their existing independently qualified masks; the flag for indexed art
does not qualify arbitrary image pixels. It also collects cached device artwork
when a live sequence returns to a nondynamic stock state. Unsupported transforms
and owners retain the previous path. Menu behavior/geometry is unchanged.

An intermediate controls1 run exposed the remaining CSS background gaps.
`draw_toolbar_background` explicitly paints the already measured Face/Hilight/
Shadow roles outside each disjoint GtkBox child allocation. Excluding children
prevents a parent coverage plane from exempting unrelated child artwork. Warm
painting performs no asset loading/preparation; the ruler warm-draw regression
continues to reject file reads/stats. Editor-border coverage is still pending;
this change deliberately does not allocate an editor-sized coverage plane.

## Source and reference conditions

Private packet root: `private/wordpad-current-20261220/`.
Frozen controls2 source has215 members, including the previously qualified ABI1
palette engine. `candidate-controls1/scope.json` allows exactly three module
changes from palette1; `candidate-controls2/scope.json` allows exactly two from
controls1. Current four changed production modules match the frozen bytes.
Source inventory pin is
`9f56b1a5789b90933441e617e5d0161608db4c63a8b398e55744ce2c4de7c1bc`.
Complete unchanged QA assets retain3107 files/3106 provenance records and pin
`b0e1d6dd532a1f95fd68014802874d60e54b73a5c538ae728e7a0fb43fd42f60`.
Before/after full inventories are checked by the owned supervisor.

Native: `native-presets3/plus-presets3`, sealed by `native-preset-seal.json`.
OS4.0.1111, OSR2.5 IE4+Plus configuration,800×600/8bpp/96dpi/en-US;
actual component versions and requested/read-back colors/fonts/metrics remain
in each native metadata file. Prior exact framebuffer/media restoration receipts
are checked. All13 presets use Colors+Fonts+Metrics, existing and fresh windows.
Linux owns isolated nonadmin Xvfb displays at800×600 and1280×720,24bit root with
the recorded logical palette. Windows are600×411 at80,65. Native1280 mode,
classic/IE4-only, RTM/SP1/OSR1 and physical viewer/DPI acceptance are not inherited.
The frozen WordPad candidate does not include the separately integrated new
diagnostic commands; this packet is not combined-core or installed-package proof.

## Verification and genuine discovery

* 81 targeted tests pass, with zero failures/errors/skips. Logs and test identities:
`controls-units2/`. Four added cases exercise child-device bounds, unsupported
transforms/missing collector, nondynamic indexed sprite masks, and ordinary child
art excluded from a parent toolbar mask. Existing >256-color RGB-twin, later
ordinary overlay,16-color conversion, palette/clip/frame-damage and WordPad
typography/lifetime/command tests remain passing.
* Both final guest matrices pass13 preset flows,312 total actual menu-item
rectangle readbacks,26 XTest File→Edit-hover/Escape/Alt+E flows and two real Close
edge checks. These preserve text/edit selection and cover existing/fresh windows;
they do not claim every disabled WordPad command works. Packet:
`controls2-evidence/`, with104 captures and complete source/assets receipts.
* The canonical fullwindow checker compares decoded RGBA with no tolerance or
masks:52 comparisons,16 exact and36 still failing. Baseline palette1 had526790
differing pixels; controls1 had305868; final controls2 has36088 out of12823200.
Exactly490702 differences were removed; no comparison worsened. The still-exact
16 windows remain exact. See `controls2-comparison/summary.json` and each original/
candidate side-by-side/difference PNG. The checker returns1 because failures
remain, as intended.
* `controls2-canonical-band-proof.json` derives named full600px row bands from the
same canonical reports/native HWND metadata:52/52 menu bands,52/52 first23px
ruler-art bands and52/52 native17px status-HWND bands are exact. Toolbar60px
bands are36/52 exact, with2404 differences remaining across16 checks. This is
not acceptance of the complete29px native ruler control/editor edge. The prior
13-fresh-menu primitive gate also passes unchanged (`controls1-fresh-band-gate`).

The intermediate packet is preserved rather than replacing the baseline. Its
remaining solid gap colors identified the second real defect. Final side-by-side
inspection includes Leonardo existing/native, where toolbar gaps now follow the
theme and the visible mismatch is concentrated elsewhere.

## Performance

Sequential owned guest probes use the same Leonardo state, pinned source/assets,
five warm batches of20 redraws of both toolbars, ruler and status, after five
warm-up draws. Raw ARGB hashes of all four controls match baseline at both sizes.

| Window/control width | Baseline CPU ms/group | Final CPU ms/group | Final mask bytes |
| --- | ---: | ---: | ---: |
|600×411 /592px|0.5414|1.2216|76248|
|3740×2060 /3732px|0.5970|1.3284|393388|

Added cost is0.6802–0.7314ms per four-control redraw group, not zero. These are
medians of batch CPU averages, not click latency, tails, startup, wholewindow
conversion or screen-present time. The root is1280×720; the large window extends
offscreen and is a width/resource stress probe, **not4K display-mode acceptance**.
Packets: `controls-perf1-evidence/` baseline and `controls-perf1-after2-evidence/`
final; source/input pins verified. No new package/service/private asset input.

## Remaining work / release hold

Caption icon18/20px raster/placement, Travel caption glyph, pre-menu frame row,
editor top/sides/bottom, residual cached toolbar-art pixels, popup inventory/art,
font-family and unimplemented WordPad commands remain. Theme/profile/fractional
input, full physical guest testing, combined release packaging and performance
gates also remain. Continue with bounded editor/frame operations and the residual
toolbar pixels; preserve exact menu/ruler/status gates. Whole-app promotion is
held and visible V38 remains unchanged.
