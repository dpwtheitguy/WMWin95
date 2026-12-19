# Reviewed Themes source promotion (isolated branch)

Prepared on `codex/themes-reviewed-20261219` from main `0ecf29ebcd99c59410c9c79f54f4c181f5e2878e`. This is source/QA promotion only, not installer or private-asset publication. Root reviews/commits/merges explicitly; this branch preparation does not merge or push.

The reviewed V20 implementation supplies22 changed tracked source modules and24 new Python modules. Public HEAD's newer `explorer/file_operations.py` is retained byte-for-byte: the older guest baseline omitted the observed-transfer-receipt API. See `private/theme-promotion-audit-20261219` for the negative26errors/positive51-case gate and all-path classification. `src` has191 files; the tested built runtime has192 because `assets/libpalette.so` is generated and excluded from Git. Existing `palette.c` and `make native` reproduce the optional accelerator; build at setup, never from an applet click. Python fallback remains available.

## Required private assets

Use the exact2993-file reviewed bundle (`private/theme-consumer-integration-v20-20261219/assets` and paired `assets-manifest.json`), or a separately qualified isolated factory reproduction. Source alone does not create the advanced font/palette/preview/dialog artifacts. This promotion does **not** promote unrelated dirty staging graphs, raw original assets, Microsoft binaries, or a public installer recipe. Preserve private provenance and capability/profile limits; matching source/package presence is not whole-applet acceptance.

## Reusable regression entry points

- `dev/check_theme_customizations.py`: real eight-provider GUI matrix. Requires real Wine screensaver backend/catalog; absence returns77 with0 accepted cases, never a simulated eighth success. Uses canonical `dev/owned_x11.py` and `tools/candidate_scope.py`; adjacent `dev/theme_selected_effects.py` checks selected effects explicitly. Original-program rendering remains a separate per-program Wine gate.
- `dev/check_theme_effect_mutations.py`: seven-component owned-X11 no-op/producer-state mutations, positive contrasts and genuine unchanged-target cases. Saver ownership/idle environment is explicitly stubbed; this is not a screensaver or native/hardware acceptance test.

Both take explicit source/assets plus optional `--source-manifest` and `--asset-manifest`, use fresh bytecode prefixes, validate complete input inventories and actual module paths, and treat callback failures as fatal. Use fresh output directories. Example from a source checkout:

```
python3 -B dev/check_theme_customizations.py \
  --source /absolute/reviewed/src --assets /absolute/private/assets \
  --source-manifest /absolute/reviewed/source-manifest.json \
  --asset-manifest /absolute/private/assets-manifest.json \
  --expected-uid 1001 --size 800x600 --output /absolute/private/new-output
```

Normal nonadmin execution is required for the real-eight matrix. Xvfb/XTest/XFixes and PythonGI/Cairo belong to the developer QA setup; no installation is performed by these entrypoints. The seven-component mutation script is for owned developer displays only. Do not use either as a native reference input script.

## Branch validation

All source/new QA Python compiles in memory. Byte inventory matches V20 except HEAD file-operations preservation and generated binary exclusion.51 receipt/legacy filesystem tests and60 shared font/layout/button/focus/taskbar/frozen-drag contracts pass against this worktree (loaded module paths recorded). Actual owned800Xvfb seven-component mutation suite passes7 no-op detections,7 positive contrasts,7 genuine unchanged-target cases and producer-only icon detection; source/assets hashes unchanged. The real-eight CLI's actual host absence gate returns77 with seven providers and0 accepted cases. Positive real-eight guest execution is independently Root-owned; no native VM/guest control was performed during worktree preparation.

Detailed private receipts: `private/theme-source-worktree-20261219`. This source commit does not erase remaining native cursor restoration, unqualified generic wallpaper deviceRGB, program-specific saver rendering, or broader applet/profile completeness holds.
