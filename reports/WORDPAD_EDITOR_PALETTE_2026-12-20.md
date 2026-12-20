# WordPad editor and caption-gap palette — 20 December 2026

Status: scoped correction verified; **WordPad, Themes and Control Panel parity
remain incomplete. No visible VM release.**

## Actual defect and correction

The previous toolbar candidate left final-conversion errors in a legitimate
one-pixel caption/menu gap, editor border columns, bottom edge and prepared
two-row editor-top image. Native/current coordinates matched; removing space
would have been wrong. Seven affected existing-window themes showed rounded
role colors after the raw frame crossed256 colors.

`widget_painter(...,bounds=(x,y,w,h))` now supports checked local strip bounds
with translated device origins. Bounds restrict coverage eligibility, not the
native Cairo clip. Ordinary image pixels remain subject to conversion.
WordPad uses separate narrow top, side and bottom planes. Prepared top-art
fringes below the PNG retain their existing qualified masks. No editor-sized
coverage plane is introduced. The WordPad-only caption spacer opt-in paints
Face through a bounded plane, independently of outer-frame damage; caret-only
damage skips it. Other accessory spacers retain their previous behavior.

Sports independently distinguishes Face from ButtonLight. Its inner right edge
uses ButtonLight below the measured five-row editor/rich-edit bevel transition;
the preceding rows remain Face. The first correction used row3, introducing two
wrong rows. Exact comparison exposed that error; edge2 is preserved and edge3
corrects it. No theme-name conditional, RGB whitelist or rectangle exemption.

## Source, assets and conditions

Packet root: `private/wordpad-current-20261220/`.
`candidate-edge3/src` has218 members: all217 current tracked runtime members,
byte-for-byte checked, plus the previously qualified ABI1 palette library.
Complete source pin:
`7a3d8a9b0da882627fcb39c23a8569551d7c10a1529e9e32d0e151a78feb7b61`.
The edge1 scope includes the previously integrated Winver/System Information
commands; edge2/edge3 each change only `wordpad_colors.py`. Scope receipts
preserve additions/removals and modes. A rejected initial freeze copied0664
worktree modes instead of the trusted build modes; its rejection is retained.
The replacement declares0644 source-build policy before sealing, rather than
repairing a guest manifest to whatever files exist.

The existing augmented Winver bundle has3110 files/3109 provenance records;
external inventory pin:
`712f4d77d01f8d28b094a732a7bcaa83efe4c608e148f08df2004907898d6d48`.
All3106 previous nonmanifest files are unchanged. Three original Winver outputs
and their qualified provenance-manifest update are the only asset changes
(`edge3-asset-delta.json`). Their prior producer/cache qualification remains in
the System Information packet. No new dependency, service, architecture or
private input is introduced by this editor correction.

Native source is the externally sealed `native-presets3/plus-presets3` packet:
OSR2.5 IE4+Plus, OS4.0.1111,800×600/8bpp/96dpi/en-US; component versions and
actual color/font/metric readbacks are retained per scene. All external pins
and prior zero-framebuffer/media restoration receipts are checked. No original
VM was changed this iteration. Actual candidate displays are owned/nonadmin,
800×600 and1280×720,24bit with the recorded logical palette; windows600×411 at
80,65. Native1280, other release/component profiles and physical/fractional
viewer input are not inherited. Reused classic/IE4/Plus chrome primitive
references remain a separate narrow gate, not new whole-window acceptance.

## Tests and comparisons

* 85 WordPad/caption/clip/palette/frame-damage tests pass with zero skips/errors/
  failures (`edge-units3`). Four additions check strip translation/body exclusion,
  rejected bounds, partial caption-gap versus caret damage, and distinct Face/
  ButtonLight colors. Existing RGB-twin and later ordinary-paint regressions pass.
* 25 diagnostic/asset/audit tests pass, including original Winver asset extraction
  (`edge3-integration-units2`). The first invocation omitted PYTHONPATH and is
  preserved as a harness failure. This is110 targeted tests, not full-suite
  acceptance. The previously reported unrelated full-suite recipe-string failure
  is not claimed fixed or rerun here.
* Final edge3 guest runs pass all13 preset flows, editing/selection retention,
  312 actual menu rectangles,26 real XTest menu-switch/keyboard flows and two
  Close-edge tests.104 captures plus complete before/after source/assets receipts
  are preserved under `edge3-evidence/`.
* The prior independent classic/IE4/Plus chrome primitive gate passes90 regions,
  727848 pixels, zero differences (`edge3-prior-primitives/result.json`). That
  preserves its recorded stock/vector/font states;it does not accept the new
  composed editor strips or all presets in those other configurations.
* Canonical decoded-RGBA fullwindow gate:52 comparisons,16 exact,36 failing,
  **9068 differing pixels** out of12823200. Prior controls2 had36088. Comparing
  the actual canonical binary difference maps establishes **27020 corrected
  pixels and zero newly incorrect pixels**, not merely smaller aggregate counts.
  `edge3-comparison/summary.json` and `edge3-canonical-band-proof.json` retain
  full results; checker exit1 honestly preserves the remaining failures.
* Complete600px row bands, including side frame:52/52 caption gaps,52/52 menus,
  52/52 first23px ruler-art bands,52/52 native17px status HWND bands,38/52 editor
  bands and36/52 toolbar60px bands are exact. Editor bands include the top/bottom
  edges but stop before the status upper border. Remaining editor differences
  are retained15px artwork/lifetime cases; no claim of a complete29px ruler
  control or complete WordPad app.

## Combined diagnostic command integration

The edge1 combined218-member source, including shared live-palette changes,
passes the existing36 diagnostic workflows at each resolution as uid1001:
Start→Run bare/.exe/mixed-case forms, inventory/category/find/copy/refresh,
collection failure retaining prior data, report save/overwrite/cancel/actual
bytes, PDF backend/dialog cancellation, theme states and lifecycle/held input.
Packets: `system-info-edge1-evidence/`. Both Winver stock gates independently
pass15 named regions,30 total, against the three native reference configurations
(`system-info-edge1-stock-*`). These are edge1-source facts; edge2/edge3 only
alter the WordPad side painter and do not become new diagnostic GUI captures.
Exact Office95 MSInfo UI, classic Print UI, indexed-profile acceptance and actual
packaged install/upgrade/Run delivery are still open. No user desktop changed.

## Performance and limits

Sequential owned guest editor-frame probes: five warm-up draws, five batches of
20 draws; identical Leonardo state and hidden caret in both sources. This is
an empty editor redraw probe, not a normal-state screenshot acceptance mask.

| Window/editor allocation | Baseline CPU ms/draw | Final CPU ms/draw | Added mask bytes |
| --- | ---: | ---: | ---: |
|600×411 /592×261|0.03934|0.09446|4432|
|3740×2060 /3732×1910|2.02735|2.25554|30184|

Observed added CPU is0.05512/0.22819ms, not zero. Raw ARGB hashes match baseline
at both widths. A caption-gap unit separately proves a592×1 mask and no mask
on interior caret damage. The large window extends beyond the1280×720 root:
resource-width stress only, not4K display-mode acceptance. Intermediate probes
show timing variation and remain preserved; these batch CPU averages do not
establish tails, click latency, startup, wholewindow conversion or overall
performance parity. Packets: `edge-perf1-evidence/` baseline and
`edge-perf1-after3-evidence/` final, with full inventories/input pins.

## Remaining work

Caption18/20px icons, Travel glyph/text geometry, retained marker/fringe pixels,
Sports disabled-toolbar artwork, remaining popup/menu/app functions, font-family,
nonempty/scrollbar/editor workflows, independent release/profile/physical input
and package/upgrade gates remain. Whole WordPad promotion stays held. Continue
with the remaining source-bound artwork and full functionality, preserving these
exact bands and the ordinary-image exclusion/performance checks.
