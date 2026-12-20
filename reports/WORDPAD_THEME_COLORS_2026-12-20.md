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
