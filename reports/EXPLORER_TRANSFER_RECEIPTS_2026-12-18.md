# Explorer transfer receipts — development foundation

This adds an opt-in backend API, not working Explorer Undo. No GUI caller uses it
and the running guest remains releasea7ae65ddafb243c4. The existing transfer()
implementation and its tuple/list return remain unchanged. Native screenshots
are not applicable to this unused backend API; actual Undo UI and guest acceptance
are explicitly not_tested.

FileClipboard.transfer_detailed returns a frozen result with one receipt per
requested source: actual resolved source and final destination, copy/move verb,
entry kind, before/after lstat/readlink observations, error chain/errno and
committed/failed/noop/indeterminate status. Same-folder collision names come from
the actual successful allocator attempt, rather than reconstruction afterward.

The detail matters for future Undo: copying `a` beside an occupied `Copy of a`
may create `Copy (2) of a`. The journal must know that actual path. A copy whose
cleanup fails may leave a partial destination. A move may have completed before
a wrapper reports failure. Those cases must be reconciled as indeterminate,
never silently retried as another copy or treated as safe inverse operations.

27 new tests pass on temporary Linux filesystems, including true byte/path checks,
file/directory/symlink transfers, generated names, exclusive collisions, mixed
partial batches, no-op cut, FIFO refusal, changed source, unknown readback,
cleanup failure, lost move acknowledgement and allocation failure.24 existing
Explorer operation/small-win/EditContext tests also pass. Root independently
repeated all51 against the adopted source. The private baseline lacks the new
API (26 missing-capability errors, one legacy compatibility pass); those are
feature-absence tests, not26 newly discovered product defects.

Scope is exactly explorer/file_operations.py against the frozen164-file Edit
candidate. Existing transfer() AST equality and private candidate import paths
were checked. No packages, services, assets or permissions were added.
Private evidence: `private/explorer-transfer-receipts-20261218/REPORT.md`,
`manifest.json`, `final-scope.json`, `before-final.log`, `after-final.log`,
`legacy-regression.json` and `legacy-regression.log` in that directory.

## Limits and next steps

Committed means that the helper returned and entry-level metadata matches the
basic result. It does not prove content, descendant-tree identity, fsync/crash
durability, atomicity, unchanged parent bindings or permission to delete anything.
Indeterminate cut sources remain in the returned clipboard even if the move
already happened; consumers must reconcile before retrying. Cross-volume moves
retain the existing rename failure behavior. No inverse, journal, recovery replay,
Undo label, keyboard command or enabled flag is introduced.

Next: measure native Undo labels, scope/lifetime and multi-window history using
owned disposable reference folders plus verified restoration; implement shared
mutation-journal and safe inverse primitives with changed-file/occupied-path,
partial batch, cancellation and recovery tests. Then connect UI, perform exact
native visual checks and actual guest workflows. The separate private capture
plan is `private/explorer-undo-plan-20261218/PLAN.md`.
