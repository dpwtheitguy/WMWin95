# Fixed: 256-color GTK text-field background conversion

Accepted scope: the reproduced Event Viewer search and plain read-only
General/Details background gaps, including the Event Properties consumer. This
is not acceptance of every GTK widget, all native glyphs, or whole-app parity.
Main/browser-owned VM is unchanged; this is a validated isolated candidate.

## Defect and correction

Dangerous Creatures resolves Window to184,184,184. GTK CSS received that value,
but an over256-color accessory frame converted unqualified background pixels to
188,188,188. A computed CSS match therefore did not establish framebuffer color.
The same final regression fails on sealed pre-change source and passes on the
candidate. `gtk_palette_ui_case.py` retains the failing pixel assertion.

The shared `apps.gtk_background` adapter now repaints explicitly owned, empty
background gaps with the existing semantic Painter. Its actual fill operations
receive bounded LiveRegion coverage. It excludes ink/layout/caret rectangles,
selected TextView lines and visible child allocations. Ordinary icons/progress,
hidden input, rich/tagged text, embedded pictures/anchors and replaced buffers
keep a conservative fallback where ownership is unknown. It never exempts a
whole widget, matches source RGB to infer semantics, or disables conversion.

The operation's Window brush is checked before geometry work. Invariant VGA
brushes need no correction even if another role makes the realization dynamic.
This avoids unnecessary stock painting and preserves the stock framebuffer.
Buffer-content inspection runs on changes, not warm painting; view destruction
disconnects the buffer hook. No timer, thread, runtime package or asset was added.

## Passed

- 511 host unit/regressions passed;0 failures/errors;1 optional GTK/Pycairo module
  skipped on the host. Palette suite includes rectangle ownership, actual Cairo
  conversion, ordinary identical-RGB holes, translation, bounded damage, next-frame
  revocation, unknown brushes, Python fallback, stock/VGA fast paths, idempotent
  binding, buffer cleanup and no warm buffer-content read.
- 62 targeted unit/model tests passed in the GTK-capable guest, including the UI
  module skipped on the host. These overlap host tests, not an additional unique
  total.
- 455 final GUI assertions:227 at800×600 and228 at1280×720, stock/all13 shipped
  presets/custom independent colors. Actual root pixels, existing/pending query
  retention, fresh windows, Properties keyboard close/focus/listener cleanup,
  filtering, sorting, export, failure recovery and close-during-read pass.
- Ordinary Entry icons and TextView pictures containing an RGB twin still
  quantize; adding/removing those images clears/restores background qualification.
  Selection and restored plain contents remain intact.
- Two stock740×440 Linux crops (`open`,`selected`) are byte/pixel-identical to
  sealed older source:0 changed pixels of325600 in each crop. Native-Windows
  pixel equality is not implied.
- New GTK/color guards and theme-consumer registration pass. Full authored audit
  still contains783 legacy production review sites; this fix adds0 new sites.

## Performance

Actual accelerated engine:ABI1,
`src/win95lx/assets/libpalette.so`, SHA256
`78b964e8af37e5882da2bf734b22fab02fa762a8df222c0361e511b37418d8d4`.
The owned guest runs at96DPI, en_US.UTF-8, X11 depth24, rendering preference256.
Source/art and actor identities are frozen and independently recorded.

The counterbalanced repaint fixture forces665 source colors. Both test paths
use the normal conversion; only the new gap painter is disabled in the baseline.
It uses36 requested frames per phase, three alternating rounds, at740×440 and
1100×600 window sizes. Added median full-frame CPU cost was0.27–0.53ms. Enabled
median frame CPU was3.33–6.31ms; worst observed enabled frame was9.96ms. Mean gap
operation cost was0.12–0.14ms, with maximum observed coverage allocation23232 or
50592bytes per operation. There is real measured overhead; no zero-cost claim.
Stock/VGA Window brushes bypass the extra painting/mask allocation entirely.

Loading10000 synthetic events took0.796s/0.997s at the two viewports; worst UI
heartbeat gaps24.5ms/31.2ms. These are isolated CPU/fixture measurements, not a
hardware startup or4K acceptance claim.

## Discovery and retained limitations

An initial ordinary-picture assertion mistakenly expected conversion in a frame
with only172 colors. Raw/converted tracing showed conversion was correctly
skipped, with no icon coverage tag. The final gradient fixture forces over256
colors before comparing the ordinary twin. Initial script callback shadowing was
also corrected; failed diagnostic runs are preserved, not counted as passes.

An early candidate did unnecessary background/layout work for stock Window
brushes because InfoWindow made the global realization dynamic. The final
per-operation VGA fast path removes that work and restores exact stock crops.

Only explicitly painted gaps are newly qualified. Text glyphs, native font and
geometry parity, unsupported rich/custom draw paths, arbitrary later overlays
and other GTK consumers remain outside this acceptance. The previously reported
scrollbar stipple mismatch is separate and remains open. RTM/OSR1 acceptance is
not inherited from the prepared OSR2.5 configurations. Event Viewer uses its
separate period reference; no original Win95 Event Viewer is fabricated.

## Evidence

Private root:`private/gtk-palette-20261227/`.

- `all-final-v4/result.json`:host tests/hashes/timings.
- `../clock-vm-20261220/gtk-palette-guest-units-final.log`:62 guest tests.
- `evidence/gtk-palette-20261227-red-baseline`:same failing regression on older
  Linux source, including its188-versus184 root-pixel failure.
- `evidence/gtk-palette-20261227-final-v4`:final two-size GUI reports, source/art
  identities, full/fresh/Properties captures, raw/converted diagnostics and actual
  engine/depth/DPI/locale records.
- `evidence/stock-diff-final-v4.json`:two exact stock comparisons.
- `evidence/gtk-palette-20261227-perf-final-v4`:raw counterbalanced frames,
  operation timings/memory and665-color preflight.
- `evidence/gtk-palette-20261227-identities-final`:source/art/actor inventories.

Runtime frozen at `/opt/win95lx/qa/gtk-palette-20261227-v4`. Each UI case uses an
owned non-admin Xvfb, private0700 runtime/HOME and private DBus under a bounded
service in the guarded KVM guest. No normal-desktop authorization, physical
hardware or main-VM deployment is claimed.
