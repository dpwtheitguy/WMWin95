# Desktop command overflow and failure recovery

Private source QA corrected two reproduced defects in DesktopCommands; no shared source or VM was changed. Baseline is immutable `private/desktop-context-parity-20261217/src`. Candidate and bounded patch are in `private/desktop-command-qa-20261218/`.

## Reproduced defects

1. At800×600, Line Up built only70 candidate grid cells. With100 filesystem icons plus the two system icons, `min()` exhausted the available cells and raised ValueError. The new implementation allocates sufficient saved grid cells once, including overflow columns, and preserves102 distinct grid positions without an exception.
2. Enabling Auto Arrange committed the preference and checkbox before writing the new positions. A positions-write OSError left Auto Arrange enabled despite the failed operation. The new implementation computes positions without publishing them, stages the setting first, backs up the old positions inode, and publishes memory/checkbox only after both writes succeed.

Six initial fixtures reproduced one error and one failure; the other four already passed. Receipt `before.log` preserves those outcomes.

## Failure behavior

- Preference JSON staging failure changes neither applied file nor checkbox.
- Positions-write failure preserves both files, memory and checkbox; newly created partial helper staging is cleaned.
- Settings replacement failure after positions commit restores the prior positions file, including restoring initial file absence.
- Backup creation failure is fail-closed before applied changes.
- If both settings commit and positions rollback fail, the last good positions backup is retained and its recovery path is reported. This is explicitly a partial failure, not a claim of successful rollback.
- Success persists matching positions and preference before publishing the new checked state. Disabling Auto Arrange does not rewrite positions.

This is not a filesystem-wide atomic transaction or a crash-recovery journal. Backup hard links require filesystem/permission support; unsupported backup creation fails before changes. No new Python package, service or architecture dependency is introduced.

## Verification and scope

**18 tests pass:**10 targeted overflow/recovery fixtures and8 unchanged prior command tests. Receipt `all-tests.log`; new tests are `test_failures.py`. Effects include actual disposable files, byte-for-byte prior-state checks, settings replacement after positions commit, partial staging cleanup and preserved recovery data.

`scope.json` confirms that only **arrange** and **activate** changed in the module's AST. `open_menu` is byte-identical, preserving the other agent's ownership. Candidate module SHA256: `d2e44591943120e705e864b2fd27b4e5157b0252a207a0708cc8ea98b1fd7a23`. Apply only `command-fixes.patch` or those two method bodies to a later integration copy.

## Explicit overflow limitation

The102 positions are distinct **saved coordinates**, not proof of102 visually distinct or reachable icons. Existing DesktopIcons.position clamps offscreen positions to the viewport, so overflow columns can still overlap when rendered. Fixing desktop overflow presentation/reachability requires a separate measured native policy and renderer/input work; it is outside this two-method change. No native offscreen ordering or complete Auto Arrange visual fidelity is claimed. The separate desktop popup input release hold also remains unchanged.
