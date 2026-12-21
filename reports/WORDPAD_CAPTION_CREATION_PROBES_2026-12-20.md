# WordPad caption creation probes — 20 December 2026

Runtime WordPad remains unchanged and incomplete. The canonical product matrix
still has 9,068 differing pixels; no new visible build or release is accepted.
This iteration narrows the native conversion investigation and improves input
identity checks. It does not identify or implement the final resize algorithm.

Private root: `private/wordpad-current-20261220/`.

## Independently captured probes

| Packet | Conditions | Verified synthetic regions | Pixels | Differences |
|---|---|---:|---:|---:|
| `native-icon-basis-grid1/classic-basisgrid1` | Classic OSR2.5, 18/20px | 80 | 28,960 | 0 |
| `native-icon-basis-grid1/ie4-basisgrid1` | IE4 OSR2.5, 18/20px | 80 | 28,960 | 0 |
| `native-icon-basis-grid1/plus-basisgrid1` | Plus/IE4 OSR2.5, 18/20px | 80 | 28,960 | 0 |
| `native-icon-basis3-golden/plus-basis3fixed` | Plus, 20px, input traces | 40 | 16,000 | 0 |
| `native-icon-palette-grid1/plus-palettegrid1` | Plus, 18px, palette/count changes | 40 | 12,960 | 0 |
| `native-icon-callorder-grid1/plus-callorder1` | Plus, 18px, repeat/order/address controls | 40 | 12,960 | 0 |

Total: 360 synthetic region comparisons / 128,800 pixels, zero differences in
**measurement reconstruction**. These counts are not unit tests or passing Linux
icons. Each listed packet completed its expected state count, restored zero
framebuffer pixels and identical media, and resumed running. The capture records
actual OS/component versions, 800×600/8bpp/96dpi/en-US, controlled system metrics
and colors, focus/selection, window bounds and source/binary identities. The
synthetic icons are all created at measurement time; existing/fresh labels refer
to the WordPad carrier window and do not establish retained synthetic lifetimes.
RTM/SP1/OSR1 remain not_tested.

The first matrix uses all 16 uniform palette indices plus black/white half-plane
and alternating-stripe patterns, constructed from the original 16px DIB header
and palette with independently specified pixel bits and opaque masks. The raw
8-bit planes plus physical palette/DAC conversion match every displayed pixel;
all masks are checked opaque. This validates the measurements, not a resampler.

Artifacts: `analyze-icon-basis1.py`, `analyze-icon-basis2.py`,
`analyze-icon-callorder1.py`, individual analysis logs/JSON, build/input checks,
framebuffers and complete restoration receipts. Keep each configuration separate.

## Findings and corrected interpretation

Source palette labels must come from the actual BGR bytes. Original entry1 is
**red191**, not blue191; entry4 is blue191. An initial manual interpretation
reversed that distinction. The decoded source and runtime input traces correct
it; there is no basis to claim the native API ignores the source palette.
The original resource/production decoder was not changed.

The uniform probes establish, in these custom palette states:

| Source RGB | Native device index |
|---|---:|
| (191,0,0) | 1 |
| (0,0,191) | 4 |
| (128,128,128) | 8 |
| (192,192,192) | 247 |
| (255,0,0) | 249 |
| (255,255,255) | 255 |

Index8 is the current ButtonShadow palette slot; index247 is the fixed
(160,160,164) entry. Thus ordinary RGB-nearest conversion against the current
physical palette is insufficient for this stretched creation path. Do not replace
this with a guessed global RGB rule, infer a complete prequantization color from
one quantized endpoint, or transfer the result to the qualified 16px path.

The palette-change probe changes an actual color entry while holding source bits
constant. Its outputs respond to the requested red/green/blue/gray changes.
Declaring `biClrUsed=16` versus zero gave identical measured outputs for the
paired cases. This is not proof for every possible DIB or color count.

The repeat probe restores exactly the same original payload between red/green
palette changes, black/gray/white source bits, explicit/zero counts, an unused
palette-entry change and a different backing address. The tested original-color
output stays index1. Native input traces are checked against independently
constructed expected bytes for all 20 calls in each of two states. Recorded
native comparisons found no input mutation. No call-history effect was found in
this sequence; that does not negate the separately observed retained-window
palette lifetime differences.

Nearest, bilinear, mapped-RGB and numeric-index candidates, including extra
alignment and vertical-flip controls, remain rejected. A scalar-gamma hypothesis
can fit the small constant-color set over a broad interval (roughly 1.32–2.0
for both measured palettes), so it does not identify a gamma value or the actual
native algorithm. Do not ship a fitted exponent. Next use independent gray/color
ramps and native nearest-color/translation queries to isolate the quantizer,
then constrain edge sampling and require exact whole-icon/product gates.

## Harness failures retained and corrected

`native-icon-basis-grid2/plus-basisgrid2` received SIGTERM after two states.
The cause is unknown. The guard restored zero framebuffer pixels, identical
media and running state. It is not a complete four-state capture.

Splitting the input-trace experiment exposed an old hardcoded four-state
assertion in the capture harness. The first two-state Leonardo packet reached
native completion and restored exactly but failed that assertion; it remains a
count-rejected packet, not accepted workflow evidence. The corrected harness
checks the declared expected-state count; the Golden and later two-state packets
above completed normally. Native completion scope now says one metric profile.
A private preparation script also failed on nested string formatting before any
VM mutation; its correction and subsequent build receipts remain preserved.

## Input guard and regression checks

`tools/check_embedded_bytes.py` now also checks canonical native before/after hex
against **independent original bytes**. Equal corrupted before/after payloads do
not accept themselves. Empty, mutable, truncated and noncanonical inputs fail.
The helper does not establish API behavior, framebuffer conditions or recovery.

Seven embedded/runtime-payload unit methods, four bounded device-reader methods
and four signal/recovery methods pass: 15 total. Receipt/log and source pins:
`native-call-input-verification1/`. Before/after checks cover original and working
payloads in the traced states; full input arrays and unchanged flags qualify the
repeat experiment separately. Do not derive expectations from the measured hex.

No runtime package, service, architecture or private product asset was added.
No product CPU/input-latency benefit or parity claim follows from these tools.


## Grayscale and palette-query follow-up

`native-icon-gray-grid1` independently captures classic/IE4/Plus at the18px
controlled profile, with 20 constant gray cases in each of two carrier states.
`native-icon-cube-query1` adds native GetNearestPaletteIndex queries for all216
RGB cube points against an explicit palette made from the actual20 system
entries. `native-icon-boundary-grid1` tests independent exact component boundaries
and near-white/mixed-color values. All listed packets complete their declared
state counts and restore exact framebuffer/media/running state. Input arrays and
before/after payloads are independently checked. Reconstructed measurements total
200regions/64,800pixels, zero differences; this is not product acceptance.

The432 native cube queries (two states) match squared-distance palette selection
with first-entry tie handling. This qualifies that query only. Uniform gray and
color cases agree with component truncation to multiples of51 before palette
selection. Native source gray153 maps to247 and blue204 maps to252. A /256-based
variant that almost fits the interpolated WordPad icon contradicts these boundary
controls and remains rejected. Constant input conversion and interpolated pixels
must not be conflated. Endpoint/fixed-point interpolation candidates get close
but none is accepted as the final creation transform. No guessed gamma or
nearly-matching resize entered runtime code.

See the private gray/cube/boundary folders, per-packet analysis JSON/logs,
`nearest-check1.json` and `native-icon-raw-grid1/` discovery files. The independent
Sports toolbar correction is tracked separately; its current product remainder
is7,092pixels rather than this report's earlier9,068 baseline.
