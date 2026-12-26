# GTK scrollbar theme fixes

## Passed

*51 targeted unit/regression methods*, zero failures/errors/skips. Includes
shared track rendering, contrasting roles, CSS role generation and bounded
cache, ordinary-paint revocation of qualification, arrow orientation/disabled
ink/pressed offset, combo viewport behavior and theme-consumer registration.

*150 actual guest pixel samples*:25 thumb centers and50 stepper-face samples
at each800×600 and1280×720. Default, Sports, contrasting custom, live/fresh
windows and return-to-stock are covered. Consumers include Notepad, WordPad,
both file-dialog paths, actual framed System Information and a standalone
shared-style fixture. Both System Information panes now use the shared helper.
The original seven Sports thumb failures are corrected. These are named color
samples, not150 complete scrollbar comparisons.

*10 actual XTest/state checks*: stepper press/release, thumb dragging, wheel,
empty/no-range state and repopulation after resize at each resolution. The
pressed color capture is taken while the pointer button remains held. Tests
run as the non-admin guest on an owned isolated X display; the user's visible
VM and preferences were undisturbed.

Complete frozen source comparison permits exactly five changed runtime paths;
all five local files match their tested guest hashes. The source tree has219
members including the existing accelerated palette module. Assets remain
unchanged and are inventoried before/after by the isolated runner. Registry
guard passes37/37 GUI modules; that guard is metadata coverage only.

## Failed

Final targeted guest matrix: **0 failed pixel samples;0 failed input/state
checks.** Final targeted unit suite: **0 failed tests.**

The first fix attempt failed three thumb samples: live Notepad vertical and
horizontal, and native FileDialog. CSS inheritance was correct but the final
256-color converter changed176,224,160 to153,204,153. The next pass corrected
thumb painting; further inspection caught the same conversion on stepper faces.
The final candidate paints these known role operations into bounded qualified
regions, with no whole-widget or RGB-based exemption. Rejected runs remain
preserved; they are not final acceptance evidence.

## Implementation and limits

`scrollbar_colors.py` prepares shared CSS from display roles, with an in-memory
2×2 stipple cached for at most16 color pairs. No file or asset preparation occurs
inside paint. GTK continues to own allocation, range, adjustments and input.
For dynamic themes in palette-filtered windows, thumb and stepper painting uses
explicit role operations; arrows reuse the shared integer native raster instead
of GTK's antialiased glyph. The role planes are confined to those parts.
Common dialogs now provide the existing compositor's region collector.

Native white-track exceptions are preserved. Their complete nondefault color
semantics, all pressed/disabled edge rasters, full-control geometry, scale2,
physical VM tablet input and every theme/profile remain **not tested by this
change**. Saved native role-vector captures contain no-overflow ranges and do
not establish populated-scrollbar thumb acceptance. No RTM/OSR1 acceptance is
inherited. Overall pixel-perfect scrollbar parity remains unaccepted.

This candidate is validated in isolated QA. The user's running development
session has not been restarted or updated by this change.

## Evidence

Private root:
`/home/dwilson/Documents/Windows95/private/scrollbar-fix-20261226/`.

* `summary-v3.json`, `unit-tests.json`, `unit-tests.log`, `consumer-audit.json`.
* `source-check.json`, `v3-scope.json`, `v3-source-manifest.json`.
* `evidence-v3/win95lx-audio-scrollbar-fix-20261226-v3-{800,1280}/capture/`:
  full guest screenshots, actual per-sample RGB/bounds, input effects and
  immutable input receipts. Supervisor/service receipts identify owned displays.
* Earlier `evidence-v2/` and guest v1 run remain diagnostic/rejected evidence.
* Original failures:
  `private/clock-vm-20261220/scrollbar-color-audit1-result.json`.

No new runtime dependencies or private assets were introduced.
