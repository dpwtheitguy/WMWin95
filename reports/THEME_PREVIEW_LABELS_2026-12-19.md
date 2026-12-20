# Themes preview static labels and live repaint — V35

V35 `524ee2c82d4da682` is active in the test VM. Nine static labels across Pointers, Sounds and Visuals now resolve WindowText instead of ButtonText. An already-open preview listens for appearance changes and queues repaint without rebuilding resource models or replacing pending input. Disposal removes its listener and guards late callbacks. Whole Themes remains incomplete.

## Validation and evidence

47 focused unit tests pass. The previous V34 implementation fails the new label-role regression (`private/theme-preview-labels-20261219/negative-static-labels.txt`). Actual UID1001 guest checks pass216 row/input cases,108 label-page checks,12 focus checks and26 preset edge checks at800×600 and1280×720. The matrix includes all13 shipped color presets plus native contrast. Existing-window color changes and rollback pass on all three pages at both sizes, preserving edits, selection and focus; teardown returns listener count to baseline and a captured late callback cannot redraw.

The unmasked exact checker passes90 regions/288,000 pixels with zero differences (`private/theme-preview-labels-20261219/labels-gate4/report.json`).16 unchanged list regions/615,680 pixels also remain exact (`list-regression.json`). Larger captures establish fixed-raster compatibility against native800, not original1280-resolution acceptance. Native reference is the prepared Plus95/OSR2.5 IE4 configuration at800×600×8,96dpi; classic and IE4 without Plus lack this sheet, and RTM/OSR1 remain not_tested. No evidence inheritance.

Fresh color-only candidate passed glyph checks but failed existing-window repaint; it was held and the listener added before release. Full-region comparisons also exposed a dark stale GTK tooltip overlapping blank label space. That defect remains open; matching the native pointer-away setup removes the overlap without masks or disabling tooltips.

An early native-live2 capture differed by199 pixels on the top edit edge after a live pointer-page color change. Both independent repeated restored-state sessions (native-live3 and native-live4) match the candidate in all27 label regions each; edges stay identical after2seconds and explicit RedrawWindow. Executed probe binaries, media and zero-pixel restoration are verified in `native-repeat-verification.json`. The earlier anomalous capture and failed reports remain preserved. Its exact cause is unproven; it was not overwritten or emulated as canonical behavior. A comparison accidentally launched before config preparation finished also read the old pins and failed identically; sequential labels-gate4 uses the updated pinned inputs.

## Delivery

Frozen source198 files, manifest `9f9d2a84a18a9250faa9decd5c7fd8bea91ece43f2bbf3e76eb434866a14262d`; assets3047 unchanged, manifest `41e24cfedea019df6268a5846ff19ce48fba764d40d2452ec535f7258162f575`. Full host/guest bundle validation passes inherited internal provenance too. Source delta is only apps/theme_previews.py. No runtime packages, services or new private asset inputs.

Authenticated normal desktop PID274323 runs UID1001 from the release. Run → control themes.cpl, Alt+P and USB Visuals/Network selection work. Three normal desktop label regions and the full list match original pixels; `live-regions.json`.31 saved configuration entries remain unchanged. Snapshots `theme-v35-before-20261219` and `theme-v35-visible-20261219` are verified and running. Private delivery archive SHA256 `a9d3727962026631e4fcd46657b9c5bec5b1ba516132e71706088d95762dd375`; guest evidence archive `evidence2.tar` SHA256 `3db91477e6f0b7ffe6c016749c615b10b73449fcb686c4b7e29c829f3f4f5b85`.

Public reproducible checker: dev/check_theme_preview_labels.py with config/theme-preview-label-reference.json; requires matching frozen source/assets and private evidence paths. It validates input identities and pixels, not whole-app acceptance. Renderer notification only queues a draw; no new asset/font preparation or I/O. No measured speedup or whole-app performance claim is made in this delivery.

## Remaining work

Current icon filenames/resource provenance, valid native pointer assignment semantics, modern/stale tooltip behavior, body theme inheritance, app consumer colors/fonts/metrics, and functional-level switching remain incomplete. Saver animation preview remains separately deferred. This increment does not accept whole-window or whole-applet parity.


Follow-up correction: the suspected main-sheet clipping was disproved by decoded full-window comparison: reopened,moved,isolated guest and offscreen frames match266,541pixels exactly. See THEME_DEFAULT_ICONS_2026-12-19.md. No clipping workaround was introduced.
