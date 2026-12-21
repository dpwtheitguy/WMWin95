# WordPad themed toolbar inner edge — 20 December 2026

Scoped rendering correction validated; Desktop Themes, full WordPad and release
parity remain incomplete. The visible V38 test VM is unchanged.

## Defect and correction

The shared ordinary command-button bevel uses ButtonLight on its raised inner
edge. The native WordPad toolbar uses ButtonFace there. Most shipped presets
make those colors equal; Sports exposes the mistake. Its toolbar showed 494
stock-gray pixels instead of the themed green in each tested full window.

`control_panel.wordpad_colors.draw_toolbar_button_border` reuses the shared bevel
and corrects only the measured raised inner edge. The pressed shared bevel is
unchanged. `apps.wordpad.toolbar_button` uses this helper for drawn enabled
buttons; native prepared disabled/active artwork keeps its existing path.
No general command-button, Explorer toolbar, geometry or event handler changed.

The early gate independently checked the normal New button's 38-pixel inner
edge, existing/fresh, in classic and IE4 references with raw Sports
colors/fonts/metrics, plus the sealed Plus Sports preset. Six regions match
ButtonFace and distinguish ButtonLight. This does not install Plus on classic or
accept a Themes Apply workflow there. See `sports-early-gate1.json`.

## Guest and visual evidence

Private root: `private/wordpad-current-20261220/`.

Frozen `candidate-sports1` has 218 source members, including the unchanged ABI1
library. Its exact delta from candidate-edge3 is only `apps/wordpad.py` and
`control_panel/wordpad_colors.py`. All tracked runtime bytes match the current
worktree; trusted source modes are preserved. Source inventory pin:
`0e51eecbdde0b3670322e95c42bc11151b8e9be559cadd26c8d96eda98495437`.
Complete unchanged assets retain 3,110 files / 3,109 provenance records, externally
pinned and revalidated on the guest; asset inventory:
`712f4d77d01f8d28b094a732a7bcaa83efe4c608e148f08df2004907898d6d48`.

Owned nonadmin Xvfb jobs at 800×600 and 1280×720 repeat all 13 presets, existing
and fresh windows, retention and menu checks. Source/assets are checked before
and after. Evidence is exported under `sports1-evidence/` with its archive digest
checked. These are 24-bit Linux roots with the logical palette; matching native
screens are OSR2.5 IE4+Plus, 800×600/8bpp/96dpi/en-US. All windows are 600×411 at
80,65; actual component versions, colors, fonts, metrics and focus/selection are
retained. The larger guest comparison is fixed-window compatibility against the
native 800-mode reference, not native 1280 or physical-display acceptance.

| Canonical whole-window gate | Before | After |
|---|---:|---:|
| Exact windows / 52 | 16 | 20 |
| Failing windows / 52 | 36 | 32 |
| Differing pixels | 9,068 | 7,092 |
| Sports exact windows / 4 | 0 | 4 |

The full no-mask matrix still exits1 because 32 windows fail. All four Sports
windows now match exactly. Binary difference-map regression proves 1,976 pixels
corrected and **zero newly wrong pixels across all 52 windows**. Other theme
failures remain unchanged. Captions, Travel text/fringes and other remaining
artwork still need work. No other release/profile acceptance is inherited.

Artifacts: `sports1-comparison/summary.json`,
`sports1-regression-proof.json`, `sports1-units/receipt.json`,
`sports1-asset-bundle-check.log`, `sports1-consumer-audit.json`.
Native-versus-fixed full window, left/right:
`sports1-comparison/09-fresh-800/comparison.png`.

## Tests and performance

87 targeted caption/WordPad/palette/damage tests pass with no failures, errors or
skips. Two new regressions distinguish Face from Light on all 38 inner-edge
pixels and compare every pressed-border pixel with the existing shared sunken
bevel. A first ad-hoc discovery command omitted the source import path and failed
to import test_wordpad; the canonical targeted run explicitly supplied the source
path and passed all tests. This was a test invocation error, not an app defect.

The guest matrix also passes the existing 312 menu rectangles, 26 physical XTest
menu flows and two Close-edge checks across the two guest sizes. Dedicated toolbar
pointer/key checks are recorded separately; they do not establish new native
pressed-state pixel acceptance. Ordinary file persistence/full WordPad workflows
remain outside this correction's acceptance.

Alternating host warm 23×22 draw batches measured median bare CPU 0.0113→0.0132ms
and coverage-enabled CPU 0.0298→0.0346ms per button. The extra measured work is about
0.0048ms per covered button. This is not zero cost, guest frame/input latency, or
hardware performance acceptance. No new coverage-sized allocation, preparation,
asset/font loading or file I/O is added to the warm drawing path.

No runtime dependency, service, architecture or private asset input was added.
Package upgrade, visible deployment, full applet and remaining physical/visual
acceptance remain held.


## Dedicated toolbar input follow-up

Corrected owned actors pass four actual XTest scenarios at each guest size:
held New press with drag-out cancellation, New click on an unmodified document,
Ctrl+N dispatch, and disabled Print retaining content without an active grab.
Eight scenarios and eight root screenshots are retained under
`sports1-input-evidence/`; the exact executed actor matches its host source.
Source/assets match the same frozen candidate. See `sports1-input-summary.json`.
This is pointer/key/effect evidence, not new native held-button pixel acceptance.

The first actor set GTK's modified flag without establishing WordPad's saved
snapshot, so New correctly opened a save prompt. Those two owned jobs were
verified active and explicitly stopped; their artifacts and actor source remain
under `rejected/`. Although systemd-run returned0 after the stop, neither packet
has the required application result. They are not accepted. The corrected actor
sets and asserts the document baseline during fixture setup; actual acceptance
uses pointer/key actions and read-back effects. No product dirty-state behavior
was changed to accommodate the fixture.
