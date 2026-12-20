# WordPad theme correction checkpoint — 20 December 2026

**Incomplete, isolated candidate; visible V38 remains unchanged.** Source201 and complete3095-file prepared assets were exercised through the ordinary Shell accessory launcher in an owned non-admin guest display. Original assets and VM evidence remain private.

The candidate applies separate Window, WindowText, ButtonFace, ButtonText and selection roles; prepares source-bound toolbar/ruler surfaces outside painting; reuses the control font and removes disk reads/PNG decoding from warm ruler drawing. Indexed caret inversion follows independently captured native device-index behavior. Asset preparation records exact source identities and installer dependencies.

## Evidence and checks

Evidence root: `/home/dwilson/Documents/Windows95/private/wordpad-theme-colors-20261219`.

- Existing-window artwork:261 comparisons,259110 pixels,zero differences across29 controls and three OSR2.5 reference configurations. This accepts recorded prepared regions only, not GTK composition or full-window parity.
- Fresh-window discovery gate:207 comparisons,245286 pixels,1566 differences. Ruler markers and editor-top artwork cache birth colors differently. This failed gate holds publication. Subsequent born-green/live-red/born-red native probes completed on all three references; framebuffer restoration is exact and media unchanged. Cached device-index semantics still need qualification.
- Normal-launch Dangerous Creatures full600×411 comparison:7490 differing pixels in settled/reopened states versus213186 in visible V38. Caption/menu/status fonts, borders and fresh-window states remain unresolved. No masks, no pixel-perfect claim.
- Guest candidate archive SHA256: b04ce39d96d5ff7982149ecd8193fc2e5763975cfe0a93ab0b2c9ea98b4724ff.
- Candidate evidence archive SHA256: cf667b45ecbc357ff9566a8973d90f725bd31c0fc146c4dc95b447c5b67b82e0.
- Matched baseline evidence archive SHA256: ab421b4c6c4b342ed37267d95a70c9c8b69b8b5cd426cd9f24ac47f39626aa9f.
- Targeted rerun:7 WordPad tests,17 property-frame/producer tests and2 role-stage cache tests pass. Initial WordPad discovery lacked PYTHONPATH and failed import; rerun with PYTHONPATH=src passes. Do not count that invocation as a code defect.

## Performance scope

Same guest actor: median of five100-draw ruler batches improved from49.83µs to2.70µs per callback. Single first-draw samples were83.50ms baseline and73.54ms candidate; construction69.47ms and39.63ms. These are controlled callback/launch samples, not overall desktop, cold-boot, idle-CPU or statistically established startup acceptance.

## Remaining work

Qualify native birth-color/device-palette behavior, correct the failed fresh-art gate, then caption/menu/status font and border ownership. Run all13 presets plus stock/custom roles at800×600 and1280×720 through actual input, editing-state preservation, Apply/Cancel, persistence and teardown. Larger/fractional scaling, truecolor and general applet inheritance are not accepted by this checkpoint. RTM/OSR1 evidence remains not_tested; prepared references are OSR2.5 configurations only.

## Follow-up: native bitmap lifetime defect corrected

The original ruler caches a marker bitmap at window creation. A causal green→red ButtonText test preserves the existing marker; reopening changes it. A custom Dangerous palette→default transition resolves cached ButtonFace index9 to physical(167,200,240), rather than retaining RGB112. This confirms device-index retention rather than an RGB-only snapshot in these8-bit configurations.

`control_panel/wordpad_art.py` now retains birth indices and applies the independently measured XOR birth-ButtonText operation to the60 ruler coordinates. It prepares whole surfaces outside paint callbacks and retains complete dynamic coverage on cache hits. The ordinary role renderer remains shared; only explicit WordPad catalogue lifetime entries opt in. Unknown middle indices, dither, truecolor and cross-mode lifetime paths are explicitly unqualified, not accepted by analogy.

The updated producer validates independent fresh vectors plus causal ink and palette sequences before publishing. Three configurations agree on every operation coordinate. Updated runtime prepared-art gate passes **882 comparisons/994968 pixels/zero differences**, split into261 existing-window and207 each fresh, ink and palette cases. The previous1566-pixel fresh failure is corrected for these recorded regions/states. This does not accept full-window fonts/metrics or arbitrary palettes.

All completed native probes restored framebuffer/media exactly. The first palette capture invoked the obsolete executable name and timed out; the launch string was corrected and the failed packet retained. A later Plus capture process ended143; its saved checkpoint was recovered separately with zero framebuffer differences and unchanged media, then a fresh Plus capture completed. Neither failed run counts as passing evidence.

Complete reconciled assets:3099 files/3098 records, manifestSHA256 `d7c47e0e2f98eb20ad1364fb29fad95bbacde004b0394c04e05fc25d645c0107`. Two setup reproductions agree,183 native input pins verified, full bundle/provenance validation passes locally and in guest. Installer inputs include the new lifetime references; no new runtime package/service or applet-click installation.

Candidate5:202 source files; archiveSHA256 `2becd978729fe9f444338e075138ca583d29617b1e18b0dce22c9b29d2ca56dc`. Ordinary Shell launch in isolated guest UID1001 completes with child0. XTest editor click/ASCII typing/Ctrl+A/C verifies actual text and clipboard. A second theme preserves23-character text,selection[0,23],23 undo entries,pending formatting and editor focus. This is live edit preservation, not undo execution, Save/Cancel or session-persistence acceptance. Guest evidenceSHA256 `42ae886aa65e1f2a1e51e4f7dfb88a160f8cd688508d86d2e8599b1960eed8f2`; local packet `evidence5/capture/editing-input.json`.

Candidate3/4 preflight failed because source permission metadata differed from the packaged inventory; no GUI acceptance was recorded. Candidate5 verifies archive bytes/modes against its frozen manifest before transfer, then repeats the complete source/assets verification in the guest. Failed staging roots remain isolated and preserved. The visible session remainsV38.

Targeted WordPad suite now19 passes, including six source-preparation failure guards and six lifetime/cache contracts. Six audit tests pass. Previously recorded17 property-frame/producer and2 role-cache tests apply to unchanged shared files; they are not new tests. Latest candidate warm ruler median3.67µs per callback; single construction45.83ms/first top-level draw72.30ms. Keep the controlled baseline49.83µs/69.47ms/83.50ms scope; no overall performance or boot-speed conclusion.

Full settled already-open Dangerous window still differs7490/246600 pixels, no masks (`compare5.json`, `comparison5/comparison.png`). Fresh full-window matching font/metric evidence, caption/menu/status fonts/borders,800/1280 all-preset and modern scaling/input/lifecycle gates remain next. No applet completion or public VM promotion.
