# Run, Regional Settings and popup ownership — 18 December 2026

Delivered guest release `6981203218213665` contains 161 source files. Independent
export matches the complete frozen candidate without missing, additional or changed
files. Evidence: `private/cpl-run-regional-delivery-20261218/candidate-v3/`.

## Accepted bounded changes

Run is a normal surface rather than a permanently topmost window. Shared reserved
shortcuts preserve pending applet edits. Regional Settings supports the tested
keyboard navigation, editable fields and popup dismissal. The inherited Regional
locale/format restrictions still apply; this is not whole-applet acceptance.

The actual guest exposed two defects before release acceptance: a boxed
`Gdk.Rectangle` constructor silently ignored menu anchor coordinates, and closing
an accessory could raise the fullscreen desktop over an existing sheet. Explicit
rectangle field assignment fixes the popup origin. Logical caption ownership
keeps the owner blue while its system menu has input. Closing an accessory uses
actual X11 focus and does not raise the desktop or steal another process's focus.
An experimental attached-menu candidate failed two Run cases and was withdrawn.

## Evidence

- `run-gates/results.json`: 24 physical Run suite runs pass across 800×600 and
  1280×720; loaded source remains unchanged.
- `menu-origin-{800x600,1280x720}.json`: owner (30,40), popup (33,61), size116×40;
  Escape closes the popup and restores actual owner focus. Caption pixels match
  each prepared classic, IE4 and Plus reference separately (six comparisons).
- `run-menu-frame-{800,1280}.json`: twelve full347×163 Move/Close Run states
  match native pixels exactly. `menu-cursor.json` confirms the arrow cursor.
- `check_close_final-*.json` and `check_adversarial-*.json`: both sizes pass,
  including foreign-process focus and stale GTK-active state.
- Regional navigation's separate sealed evidence at
  `private/regional-navigation-20261218/` includes 37 unit methods, twelve
  physical suites and nine native-comparison suites:606 full404×448 states
  match, including132 popup states. These counts do not establish other applets.
- Actual guest `guest-menu-fixed.png`, `guest-close-focus-fixed.png` and
  `guest-regional-mnemonic-popup-typing.png` show integrated behavior. The final
  pending Regional edit was cancelled; original preference SHA256 remains
  `c274a1944cb68495358b9e1b582f4890b957293a3df17ae16a8f843e841dfbda`.
- `guest-source-verification.json`:161 hashes match. Recovery checkpoint
  `before-run-regional-160-20261218` and working checkpoint
  `run-regional-focus-validated-20261218` were verified, not merely requested.
- New constructor regression guard has four unit methods and checks the source
  under `check-cpl-parity`. It is a geometry hazard check, not visual acceptance.

No new runtime dependencies or original assets were introduced. Recorded Run
suite durations are test-run timings, not a before/after performance improvement.

## Still incomplete

Prepared native configurations are OSR2.5 classic, IE4 Desktop Update and IE4+
Plus95. RTM, retailSP1 and OSR1 remain not tested. Whole-product, whole-Control-
Panel and all-resolution parity are not accepted. Standard property-sheet
membership/selection in the taskbar differs and is undergoing independent native
measurement. Full Run Browse/history/error/help/Move workflows, other Regional
edge cases and arbitrary external-window management require further work. Existing
Calculator, Fonts and Explorer limitations are unaffected.
