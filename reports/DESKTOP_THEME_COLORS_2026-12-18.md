# Desktop Themes: live color delivery, 18 December 2026

Delivered test VM release `eb43dd94bcc55aa2`, source manifest
`d6011e7a89cb430eab4bc9d7ecc8d7038a1fc5f39c70d95ab4b40f2c5e72c1fa`.
This is a functional Colors subset, not acceptance of the complete applet.

The selected theme now supplies explicit system color roles to desktop,
Explorer caption/border/pane/selection rendering, shared menus, Start button and
taskbar. Original icon artwork remains unchanged. A paired-reference alpha mask
preserves the original Start flag against different button-face colors. Corrected
inactive-caption text from white to the measured default gray. Color preference
writes now use unique temporary files and close descriptors on failed setup.

## Evidence

Private evidence is retained outside public Git:

- `private/theme-colors-ui-20261218/REPORT.md`: physical Apply Colors-only,
  pending Cancel, reopen, Save As, Delete No/Yes at 800x600 and1280x720,
  final delivery assets and loaded-source checks. Other seven component providers
  remain unchanged by Colors-only application.
- `private/appearance-semantic-color-20261218/combined/`:36 live color/control
  comparisons per resolution, rollback fault injection, persistence and listeners.
- `private/appearance-semantic-color-20261218/verified.json`: native OSR2.5
  classic, IE4 Desktop Update and Plus color-control comparisons. Custom-color
  gate27/27 exact; existing default Edit physical suite24/27 exact with three
  classic mouse-state differences retained. Do not conflate those gates.
- `private/theme-provider-v3-165-20261218/`:174 existing model tests plus seven
  controller/write-failure tests; some backend providers are explicit test doubles.
- `private/desktop-theme-colors-20261218/functional-levels-acceptance.json`:
 72 physical drag checks,12 core unit checks and18 CPL suites.
- `private/desktop-theme-colors-20261218/guest-nature-proof.json`: actual visible
  guest Nature Colors-only Apply matches original theme definition and metadata.
- Same directory `guest-explorer-nature.png`, `guest-delete-confirm.png`,
  `guest-final-restored.png`, `guest-cleanup.json`,
  `guest/source-verified.json`, `guest/assets-verified.json`: real guest input, restored baseline14 preference
  files, removed QA theme, and165 installed source hashes/modes and2817 asset bytes verified.
- Working VM checkpoint `desktop-theme-colors-validated-20261218` verified.

No new runtime package or service is required. Two private mask/provenance assets
are added; existing2815 guest assets were preserved. Reusable asset preparation now reproduces both deployed outputs exactly; six
staging/cache/rejection tests pass. The isolated commit tree passed187 selected Theme and asset tests, with all
Win95LX imports checked against that tree. The commit tree includes an existing
FileClipboard foundation difference from the guest, recorded separately below.
The other guest/index difference is the generated private libpalette.so,
which is built rather than committed. See private index-source-delta.json.
No full installer pipeline run is claimed.

## Remaining work

Artwork-backed applet bodies and some toolbar/address/Web View/dialog regions
still use fixed colors. Fonts, metrics and complete theme preview/desktop binding
are not accepted here. Canvas active-caption ownership while a GTK applet owns
focus is a known discrepancy. Whole-window pixel identity, native DPI behavior,
performance improvements, and all other component effects are not claimed.
RTM, retail SP1 and OSR1 remain not tested; prepared OSR2.5 configurations do not
establish those releases. Continue bindings and independent appearance-page work.
