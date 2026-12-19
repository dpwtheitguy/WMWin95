# Themes preset Apply and Explorer icon follow-through

**Native gate correction:** the address replacement described below was rejected. Original Plus95 changes desktop icons while retaining stock My Computer window icons. The selected-asset test was not a valid native address oracle. See THEME_WINDOW_ICON_OWNERSHIP_2026-12-19.md for the corrected implementation, actual native Apply evidence and remaining profile pixel discrepancy. This historical packet does not accept the address candidate.

Screen saver preview is deferred at the user's request; see SCREENSAVER_PREVIEW_PARKED_2026-12-19.md. Work here targets the Themes applet and its actual desktop/Explorer consumers. Themes remains incomplete.

## Actual guest results

The reusable `dev/theme_presets_ui_case.py` exercises all13 shipped presets through real XTest chooser and Apply input. It uses seven real providers: wallpaper, pointers, sounds, icons, colors, font names/styles and font/window sizes. Screen saver presentation/preparation is excluded. Provider effects, persisted data, selected original assets, real cursor bindings and color swatches are checked with `theme_selected_effects.py`. Audio assignment checks do not establish audible playback. Wallpaper data/cache checks do not establish arbitrary native photo realization.

Final V3 is the exact193-file V27 source plus only `shell/computer_view.py`, not the194-file preview-controller prototype used during initial discovery. At800×600 and1280×720, all13 preset workflows pass:26 resolution runs/13 distinct presets, with130 screenshots. Durable real `systemd-run --wait --pipe` exits are0; measured complete workloads are20.789s/23.543s, including artificial input/pump waits, not applet latency. Source/assets inventories remain unchanged. The visible VM stays V27 `4f240a1e2b87ff2a`; all12 normal-user JSON preference hashes/modes remain unchanged. There is no new runtime dependency or artwork.

Private evidence: `private/theme-presets-20261219/evidence-v3.tar`, SHA256 `64be8d67c78a174c80435763b963f3e584c38e8f9a84334fda3511def8793f1c`. Source manifest SHA256 `4116cf9db2e9294f0b38272372726deea663eb999465eff570c7bd5964e63b50`. Expanded packet: `v3/{800/800,1280/1280,job}`; terminal records are one level above each viewport's results. `summary-v3.json` indexes the scoped result. Actual original licensed art stays private.

## Defect found and candidate correction

The address band continued displaying its baked stock My Computer icon after Themes changed the live small-icon mapping. `computer_view.draw` now consumes that mapping for an explicit computer-icon override. Returning to the default retains the independently sourced native stock address raster, which differs from the desktop's stock small icon. Four actual-renderer unit tests cover replacement, missing override artwork, hidden address band and return to default. Two fail against V27. The current selected suite passes120 tests.

An independent expected cell is built from the selected original small PNG and system Window brush through the palette pipeline; it does not call the address renderer. All26 actual20×17 guest cells match that expected composition exactly. This is selected-asset consumer validation, **not** a Windows-native screenshot equivalence claim. The stronger guest oracle fails against the old renderer on the first preset; the retained failed run is `final/results/old-oracle` with a real nonzero terminal record.

The first unconditional override candidate introduced103 changed stock-cell pixels by substituting the desktop icon into the native address cell. That candidate is rejected and remains preserved in `final/` and staged, inactive release `d4b66d0c8b7cec66`. V3 restricts replacement to explicit theme assignments; the actual default cell returns to0 changed pixels against V27 (`summary-v3.json`). No rejected candidate was activated.

## Remaining work and release hold

The captured Nature desktop exposes a separate genuine gap: Explorer's caption/menu follow the theme while artwork-backed toolbar/address surfaces remain gray. Existing sealed classic/IE4/Plus color-calibration captures can supply coordinate roles and independent profile gates; do not infer roles from a single stock RGB value or recolor icon artwork. Applied fonts/metrics, Current/custom combinations, final persistence/restart and full native per-preset desktop comparisons still need completion.

The custom My Computer address icon's precise native anchor/cell geometry needs an original themed reference comparison before promotion. The candidate is saved, tested and **not activated** pending that native gate. The120 unit passes and26 provider workflows do not accept full Themes, full Explorer or any unavailable Windows release. RTM/retailSP1/OSR1 and other release-specific evidence remain not_tested. Further work prioritizes these applet/desktop gaps; embedded screen saver preview is parked.
