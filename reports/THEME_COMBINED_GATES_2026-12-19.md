# Themes combined candidate gates — 19 December 2026

Themes remains incomplete. The user test VM remains on release509d60525fa74342; this is an isolated candidate validation, not a deployment or complete applet acceptance.

The187-source candidate combines the separately reviewed palette, typed errors, session history, wallpaper intent/baking and font-reader successors. Source manifest SHA256748231a0b5269a06f328d20ee05a9a9d19d768d421490c8280b4cc09ae57e7ff;2991-asset manifest SHA2564d245dc41f42bd96fe43b9edc3edd15795114825d3364966369ac3b2e641c21f. Assembly and conflicts are retained under `private/theme-combined-all-v12-20261219/assembly.json`. Source and original assets are preserved separately from outputs.

## Post-merge results

- Font proof:49 generic records,4655 ASCII glyphs,588 independently composed original whole-label masks and extents;588 exact, zero differing pixels. The Lucida Sans bold-italic correction uses measured per-character advances, not whole-label screenshot substitution. Its actual preset role is The60’s USA small caption; no existing normal window consumes that role. Results: `private/theme-combined-all-v12-20261219/fonts-proof/result.json`.
- Reader compatibility: four pinned46/49/53-record catalogs and seven malformed/bounded-input cases pass. The new53-record catalog qualifies49 live font records; older catalogs retain their documented fallback.59 existing font/appearance/preview tests also pass. Results: `reader-proof/results.json`, `font-regression/report.json` in the same packet.
- Thirteen actual preset Colors-only Apply sequences pass at800×600 and1280×720, with temporary homes, real pointer input, fatal callback errors and complete source/assets guards. These verify sampled live surfaces and provider effects, not entire native windows. Results: `private/theme-system-colors-20261219/merged-all-twelve{,-1280}/`.
- Eleven actual chooser/history states pass at both sizes, including two Fonts-only Applies, transient Previous, retained last-applied filter, Cancel and reopen.22 native preview specimen comparisons are exact. Initial and two reopened Current full windows are exact at both sizes. Other full windows differ348 or624 pixels exclusively in saver controls absent from this isolated backend fixture; they are not full-window acceptance. Per-image hashes/counts: `history800/postmerge-comparison.json` and `history1280-correct-report/postmerge-comparison.json`.

The original history driver’s report strings incorrectly claimed thirteen chooser entries and no Apply despite executing eleven states and two Applies. Its output remains preserved; the successor driver corrects reporting without changing actions/assertions. The800-size raw report must be read alongside this correction and its structured matrix.

## Open gates and discovered test assumptions

The first post-merge error run failed an obsolete assertion equating raw saved color intent with effective native palette output. It is preserved in `errors800.log`; no product exception is dismissed as a passing test. A successor must independently assert both representations, late rollback/retry and Current-on-reopen policy. The new history preflight also rejects an existing directory before effects, requiring separate preflight and late-collision tests.

Generic stretched-wallpaper pixel parity remains held: native Plus uses an original sibling PAL and an indexed diffusion pipeline that differs from resizing an already indexed screenshot. Runtime release must not substitute resolution-specific reference pictures. Default and themed Start menu geometry, taskbar font ownership, arbitrary Current palettes, actual guest sound/saver effects, full setup staging and cold-session persistence remain separate open gates.

Prepared references are OSR2.5 configurations. No RTM, SP1 or OSR1 acceptance is inferred. No new host settings, runtime packages, original assets or VM images are committed by this report.
