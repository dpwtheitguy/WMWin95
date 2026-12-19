# Themes file-dialog integration — 19 December 2026

Five measured file-dialog source paths and two qualified setup outputs are now combined privately with the advanced Themes candidate. The public user build is unchanged. The merged candidate has189 source files and2993 asset files. The corrected factory manifest from V14 is preserved rather than replaced by the older donor manifest.

At800×600 and1280×720, all27 matched Details states and30 List/filename states compare exactly with their original captured counterparts. Five Details workflow groups pass at each size, including sort/selection, metadata, both scroll axes, cancellation and teardown. This checks the fixed-size original dialog at each Linux viewport; it is not a second original-resolution reference claim. V15 evidence is retained under `private/theme-file-details-20261219/root-v15-*` and `private/theme-dialog-integration-v15-20261219`.

Discovery found an integration defect: the appended asset records left the bundled record count at2990 instead of2992 and lacked an owner input group. The new complete-bundle guard detects that rejected V15 metadata. V16 corrects only the bundled manifest, binds the two outputs to their producer group and verifies35 setup-input hashes. It passes2992 asset records against2993 actual files (the manifest excludes itself). Eleven portable bundle regressions cover this defect, missing/duplicate members, owner bindings, hashes, modes and unsafe paths. Evidence: `private/theme-dialog-integration-v16-20261219/bundle-validation.json`.

The guard proves consistency only. Full setup-factory reproduction, remaining popup/column behavior,14px parent placement, custom palettes and actual guest integration remain unfinished. The complete Themes applet is not accepted. No original assets or reference screenshots are committed.


V16 follow-up also passes12 real file/input workflow groups at each viewport: actual Save As, user-file reopen, preset activation, entry editing/clipboard/259-character limit, stale selection, wildcard refresh, thumb/trough/arrow input, held-button teardown, nested-folder navigation and owned test-file deletion. Eight additional default/Nature Save/Open/Delete windows per size compare exactly. Source and asset inventories are unchanged after these runs; `root-combined-checks.json` records the exact candidate identities. The17 workflow groups per viewport are separate from visual state counts and do not establish30 distinct valid theme-customization scenarios.


Bundle-guard discovery follow-up: the source-inventory helper intentionally excludes Python caches, which must not become an exception for published assets. The guard now rejects cache paths, links and nonregular asset members before checking coverage. Two added test methods fail against the prior guard (three cache/link cases) and pass after correction;13 tests now pass. The actual V16 bundle still passes. See `bundle-cache-negative.json` in the V16 private packet.


## Reproducible private setup follow-up

The dialog factory extension now independently reproduces all2992 content files and modes twice, including both new outputs. The only V16 difference is a newly generated manifest with the true upstream library binding and producer identities: SHA256 `197efae06eed3dcec221663e66b7556bbd64d48894f59a4c18755d4dff013eae`. Warm staging writes nothing; deleting all outputs restores2993 files, ten same-mtime input changes are rejected, and five single-file corruptions repair only their affected member. Root independently reran the sealed packet verification. `config/installer-dependencies.json` records the additional private inputs, producer pins and outputs; no new runtime package, service or architecture requirement is introduced.

Packet: `private/theme-file-factory-20261219/accepted.json`, SHA256 `f8736829de7b0986219e8819272b069f194c83f5bd04b6a4c85bbffb9152dd29`. The private verified seed is still required. Public setup promotion and actual guest integration remain unaccepted; setup reproducibility is not UI acceptance.
