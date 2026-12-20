# Live menu palette-boundary correction — 20 December 2026

Status: scoped live-menu fix;whole app/themes and Control Panel parity remain
incomplete. No regular test-VM activation or user session changes.

## Diagnosed cause,not presumed native caching

Private evidence root:
`/home/dwilson/Documents/Windows95/private/wordpad-current-20261220`.
The read-only palette-diag1 actor wraps the real color_surface converter without
changing its result.59 distinct observations include7 changing samples,all in
existing windows with261–264 raw colors. Before conversion their Menu RGB matches
native;after conversion it matches fallback cube/gray rounding. For Leonardo,
(191,167,159) becomes(204,153,153). Native pixels already use the correct current
color. This establishes a final-conversion/coverage defect in these samples,
not intentional native retention. The actor/source/asset identities,successful
terminal,raw color counts and samples are preserved under palette-diag1-evidence.
The temporary observation wrapper is restored on exit;it is not product code.

## Reusable correction

LiveRegion/LiveContext now accept an integer device origin. Painter coverage can
therefore occupy a child-sized plane while restoring into the parent composite.
The accessory exposes a per-frame region collector and clears its registration
on destroy. WordPad headings register bounded masks only for the measured1:1
integer-coordinate path;the trailing menu background and edge are explicitly
painted through the same semantic Painter. Known roles qualify operations;
ordinary later drawing clears eligibility within that region. No RGB matching,
palette disabling or blanket widget exception is introduced. Other overlapping
producer layers still require coordinated painter-order ownership.

The new threshold regression contains more than256 colors plus two identical
RGB pixels. A role pixel remains(191,167,159);an ordinary picture pixel converts
to(204,153,153). Other tests cover translated bounded masks,clip holes,later
translation,noninteger origin rejection and the existing conversion boundary.
77 targeted tests pass. The source-bound candidate-palette1 has215 files and
changes only live_regions.py,accessories.py and menu_typography.py from menu1;
complete source and unchanged asset inventories validate in both guest runs.
No new runtime package,service,asset extraction or timer is added.

## Actual guest and native comparisons

Both non-admin owned-display jobs pass13 preset retention flows and13 real
File→Edit-hover/Escape/Alt+E menu flows,plus the prior Close-edge check,at800 and
1280. Source/art manifests and actor identities are preserved. The user V38 and
native reference VM states are unchanged.

Canonical whole-window comparison reports prove zero differences on every row
spanning all52 menu bands,including adjacent frame edges:
palette1-canonical-band-proof.json. The52 bands contain629888pixels. Previously
14 live bands failed163944pixels. The independent fresh13-band renderer gate
remains exact. Native800/8bit/96dpi/en-US and Linux24bit/logical256 remain distinct;
26 larger checks are fixed-window compatibility against native800,not native1280
or physical-monitor acceptance.

palette1-comparison still passes16/52 complete windows and fails36,with526790
remaining differences in12823200pixels. This is exactly163944 fewer differences
than menu1. OpaqueRGB Cairo diagnostics find no before/after changes outside the
native menu bounds and at most21 colors in the sampled final windows;canonical
pixel acceptance uses the independent existing whole-window checker. Toolbar,
status/ruler and other coverage/asset/glyph/caret gaps remain open.

## Measured callback cost

The actual GTK menubar draw callbacks were sampled in an owned1280×720 display,
five50-draw batches per case,with frozen before/after sources and unchanged art.
The3740×2060 window extends outside that screen;it is a large-width callback
probe,not a4K display-mode test. Raw menubar ARGB hashes agree before/after.

|Window / menu width|Before median CPU ms/draw|After|New mask bytes|
|---|---:|---:|---:|
|600×411 /592|0.309|0.483|16520|
|3740×2060 /3732|0.297|0.524|79320|

The added measured cost is0.174–0.227ms/draw;it is not zero. CPU time excludes
scheduling waits but other VM work can affect cache/load. These are median batch
averages for menubar painting,not individual-tail,input/screen-present,whole
palette conversion,startup,boot or physical-display timing. No general speedup
or no-regression performance claim is made. The first orchestration attempt had
a missing host generator import and never launched a GUI;its failed receipt is
preserved separately from the two successful jobs.

The theme skill now requires pre/post-conversion traces,a greater-than256-color
RGB-twin regression,bounded operation masks,and explicit cost checks. Coverage
metadata remains35/35,not full-app acceptance. Next,extend qualified painting
carefully to remaining toolbar/status/ruler consumers,then finish scaled icons,
Travel glyphs,popup artwork and broader applet/profile/physical-input gates.
