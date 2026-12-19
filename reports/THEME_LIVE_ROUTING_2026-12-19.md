# Themes live font routing and defect discovery — 19 December 2026

Themes remains incomplete and the user VM is unchanged. The common native-font reader, optional FontLibrary integration and ten portable regression tests are now in public source. Caption and desktop-label routing remain in a separately tested private candidate; this report does not promote the full applet.

## Changes and evidence

The optional font adapter accepts only the exact measured46/49/53-record catalogs, verifies individual glyph binaries, bounds reads before parsing/hashing and retains at most128 cached fallback owners. Unmeasured records and non-ASCII use the existing font renderer. An unqualified Lucida Sans bold italic record stays on that fallback.

Independent review found three genuine defects in the initial private adapter: malformed top-level catalog data could escape startup recovery, relabeled metadata could falsely qualify an unrelated font size, and the owner-retaining cache was unbounded. The fixes preserve the original failures as evidence. Ten portable synthetic-font tests exercise these contracts; synthetic data is explicitly not historical fidelity evidence. Seventeen existing appearance tests pass. The independently reviewed private core additionally passed15 focused and49 legacy tests under fresh bytecode and full source/assets guards.

Live drawing had separate defects: Explorer captions ignored the selected caption font; desktop labels ignored icon fonts and used a fixed13px line height. The private successor routes those fonts and uses the realized label cell height. Native measurements also established shared-union line centering and ellipsis placement. An intermediate correction regressed four old long-label cases; that candidate was held. Consuming the full remaining text for ellipsis corrected it without a special offset.

- Private source180 v7: `private/theme-live-routing-v7-20261219/source-manifest.json`, SHA256 `c86c9a3e16bde5c75943e5ad418b0048d438e6d268c68c51ddf557a5f2a2bd9d`.
- Assets2990 remain SHA256 `459e6f85cc44660d995ffc88215b7eb61dd951ca15068511ec4d07f27d4e09b6`.
- Independent native label checks:26 measured classic/IE4 label states plus six old IE4/Plus long-label areas all match,32/32. This accepts the actual shared label renderer in those states; legacy folder consumers still require migration.
- Actual GDK caption slices: default, Nature and Arial font ink matches at800×600 and1280×720,6/6 full427×18 RGB regions against independently composed original glyphs. The original v2 runtime failed Nature557 and Arial314 pixels; default already matched. The baseline output directory name contains v5, but recorded loaded modules identify the actual v2 source. Full themed nonclient/window metrics remain separate.
- Sealed independent results: `private/theme-live-icon-geometry-20261219/{caption-proof.json,v7-independent/summary.json}`. V7 summary SHA256 `2d01106cb8a16787684392828e11eba9e0bb22c98ed22c2597486249bec7dc30`.
- Existing46-record catalog is byte-equal to the first46 measured49 records and all corresponding binaries; `legacy46-proof.json` preserves this compatibility check. Unknown catalogs fail qualification instead of asserting their own provenance.

## Installer and acceptance limits

No new runtime package, architecture or service is required. The atlas is an optional private setup input, recorded in the dependency inventory. Full asset-factory integration remains pending; applet clicks never install it. Licensed input data stays private.

Whole themed desktop/Explorer layout, legacy folder labels, other caption/menu heights, actual Apply component ownership, persistence, restart and non-ASCII GDI equivalence are not accepted here. In particular, native Metrics-only Apply changes nonclient metrics while retaining icon spacing; applying every stored metric indiscriminately would be incorrect. That policy is under separate native testing. Prepared classic, IE4 and Plus references remain OSR2.5 configurations; this work does not establish RTM, SP1 or OSR1 acceptance.

## Follow-up: deeply nested unknown catalog

A20,000-level JSON array (40,001bytes, below the bounded-read limit) reproduced a RecursionError through the new FontLibrary startup path. The earlier3,000-level test did not cover this depth. Unknown catalog bytes are now rejected by their qualified hash before JSON parsing; a defensive trusted-input parser error is also translated into a contained ValueError. The new portable regression asserts the JSON parser is never called for the unknown nested payload. All11 portable tests pass, and the real load_session probe now returns a font-library error without aborting startup. This updates the malformed-input gate; previous narrow tests were not proof of arbitrary-depth containment.

Private v8 source180 SHA256 `b8773018effccb6f3801806b9036cba4c3d1901eca3317c69df0ab6792dc1c3d` combines this correction with the v7 routing changes. It does not inherit whole-app or user-VM acceptance.

## Fresh-session scrollbar metrics

Independent classic and IE4 NONCLIENTMETRICS exports both report scroll width/height16. Fresh defaults now use16; an existing saved13px preference and the original Windows Default theme's13px payload remain untouched. A startup/save/reload/remove-preference regression proves the distinction. The appearance suite passes18 tests. Its initial parser fixture assertion incorrectly equated a deliberately encoded13px payload with fresh defaults; the expected parsed payload is now explicit, without changing parsing behavior. Native input hashes and decoded fields are in `private/theme-combined-apply-v9-20261219/default-metrics-proof.json`.

Private combined V10 source181 `fa87ff9753d0584fcc2a7f78d18472707582c1c47540a5dd1c1c2149e81b30a0` passes both-size45-state preview matrices and existing #210 modal/input comparisons. Its full live color conversion, transient chooser history and user-VM delivery remain separate pending gates.
