# Filesystem Explorer Edit delivery — 18 December 2026

Bounded delivery, not complete Explorer parity. Development release `a7ae65ddafb243c4`
contains the frozen164-file payload from `private/explorer-edit-geometry-20261218/candidate-v3/src`.
The installed archive was read back over SSH: every content hash matches and
every installed file mode is0644. Seven component-library files in the raw
private candidate have0664 modes; deployment intentionally normalized these.
The new combined transport baseline is derived from this installed readback,
not an assertion of raw-private-mode equality.
Only shell/app.py and the new shell/explorer_edit_menu.py differ from parent9bd3ece629d6dacf;
all2815 private asset entries, bytes and modes remain identical.

The measured filesystem popup is156×143, replacing154×142. Label and shortcut
origins, two separator bevels, frame corners and disabled selection colors now
match the native fixture. Keyboard navigation includes disabled command rows.
Disabled mouse activation stays open; disabled Enter/mnemonic dismisses without
an operation. Enabled C/T/P/S/A/I dispatch once; unknown letters do not type into
the folder beneath. Drawing and command availability remain separate modules.

## Evidence and discovery

Native39-state manifest, component versions, exact source provenance and restorations:
[FILESYSTEM_EDIT_NATIVE_2026-12-18.md](FILESYSTEM_EDIT_NATIVE_2026-12-18.md).
All references are prepared OSR2.5 configurations,96dpi,8bpp,en-US,MS Sans Serif.
RTM, retailSP1, OSR1 and other releases remain not_tested.

* Four new geometry/availability/mnemonic unit tests plus10 existing EditContext
  tests pass. Existing model code is unchanged.
* Public `dev/check_explorer_edit_menu.py` passes71 physical checks at each
  800×600 and1280×720. Root independently repeated both on the frozen source.
  Each run records27 native popup comparisons: IE4 andPlus each9 exact states,
  Classic6 exact keyboard states but3 pointer discrepancies65/229/229 pixels.
  All Classic origins differ: native+32,+41 versus current+47,+45. No whole-window
  Classic acceptance. Twenty local edge-hit cases have no independent native
  physical bevel trace and do not establish native tolerances.
* Actual QEMU guest: six keyboard states match all3 native popup rasters
  (18 comparisons). IE4/Plus origins+47,+45 are exact. Original mouse frames
  differed30/57/57 pixels from IE4/Plus. Investigation found the saved guest
  scheme is3D Pointers, whereas those references use the basic arrow. Actual
  XFixes pixels exactly match the3D asset and five pre-Edit parent screenshots.
  Compositing that live cursor over the independently captured popup predicts
  every guest pixel (0 differences). These mismatched-condition frames remain.
* A separate reversible basic-arrow fixture matched all3 pointer states against
  IE4 andPlus exactly (6 full156×143 comparisons). Classic retains65/229/229
  differences. The original mouse file bytes, owner, mode, inode and mtime were
  restored; all14 preference hashes match the original after restart. No user
  preference change is part of this delivery.
* Actual guest C→P produces a separate inode with identical bytes. S writes a
  persistent `.desktop` Link whose URL resolves to the original source. T→P
  removes the source and retains exact destination bytes. Disabled commands
  leave the fixture unchanged. Each stage checks the actual installed source,
  current shell process/PYTHONPATH and filesystem identities. Unique fixture
  absent before and after; user documents were not used.
* Two Run selection-direction checks and Cancel pass on the frozen source.
  The first invocation lacked host gi_cairo; the established python-ui wrapper
  passed without a runtime change. This is not a complete Run suite claim.

Private receipts: `private/explorer-edit-physical-20261218/README-v3.md`,
`private/explorer-edit-geometry-20261218/root-final-{800,1280}.json`,
`private/explorer-edit-guest-20261218/guest-visual-all-r1.json`,
`agent-basic-pointer-r1.json`, `server-pointer-diagnosis.json`,
`guest-src-verified.json`, per-operation JSON, `pre.json`, `post.json`,
`set-basic.json`, `restore-mouse.json` and `aligned-post.json` in that guest folder.
Raw captures and failed attempts are retained privately.

The first deployment stopped before activation because its comparison selected
an inherited parent manifest in staging. The corrected fresh staging compares
the uploaded candidate manifest. The failed staging is retained; it was never
activated. Parent release and verified `keyboard-edit-validated-20261218`
checkpoint remain available. New `explorer-edit-validated-20261218` working checkpoint was saved and
verified in QEMU after restoring the original settings. Independent final
readback is `private/explorer-edit-guest-20261218/agent-final-verification.json`.

## Remaining work

Native Select All on hidden/system files presents a warning before selection;
that workflow is still missing. The IE4 address-edit focus context has a separate
156×152 menu and is not implemented by this filesystem painter. Undo needs an
actual shared operation journal; a disabled item is not Undo implementation.
Accelerated repeated-double-click reopening remains unqualified: the initial
fixture missed reopening, and later650ms-separated pairs passed. Cross-application
clipboard, native outer-bevel traces, Classic chrome/cursor, nondefault fonts,
DPI, themes, release profiles and whole-folder visuals remain open.
No applet or Explorer completeness claim, and no calibrated hardware performance
claim. This fixed seven-command painter adds no polling, package or service.
Original assets and captures remain private; the new reference config stores
only paths, conditions and hashes.
