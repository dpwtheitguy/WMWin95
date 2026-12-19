# Display color roles and Themes recovery — 19 December 2026

This change migrates the IE4 five-tab Display Background, Screen Saver and Settings bodies to measured system-color roles. Original fixed artwork is retained. It adds atomic preflight, scoped error focus recovery, native command-button colors for Screen Saver only, and containment of deeply nested custom-theme files. This is incomplete Display/Themes work, with the remaining boundaries below.

## Original evidence and implementation

Prepared references are US-English OSR2.5 configurations at800×600,8bpp,96dpi. Three independently changed native color vectors identify each coordinate's role and a fourth is held out. Nine private data files bind the resulting roles to the exact four existing source bitmaps. Fixed monitor artwork is preserved; cached monitor colors have independent page-entry/CPL-creation ownership. The selected wallpaper border uses its measured8-bit palette-index XOR operation, without an invented TrueColor equivalent. Source preparation belongs to setup; painting reads no files or compressed data.

The complete native IE4 calibration window is404×448. The independent Plus Nature comparison qualifies common content only, excluding the different tab strip. Classic colored bodies, full Plus tab layout, other color-depths/DPI and full native modern-resolution screens are not accepted. Detailed original capture versions, source/executable bounds, failed attempts and zero-pixel checkpoint/media restoration are in `private/display-body-roles-v1-20261219/REPORT.md`.

The default shared command-button and dialog/focus behavior stays unchanged. Screen Saver alone opts into measured ButtonLight/WindowFrame/disabled ButtonShadow roles. The error path caches actual X11 ownership before destruction and restores focus after teardown without raising the desktop or stealing another application's focus. Display validates all required inputs before changing its pending model or keyboard target. Invalid inputs preserve the old state and support retry.

Dynamic resolution grooves use measured ButtonShadow/ButtonDkShadow/ButtonLight/ButtonHilight; labels use WindowText and the measured native text origin. The existing thumb already uses the semantic frame. These fix actual color errors; they do not manufacture a native1280×720 reference. `private/display-resolution-roles-20261219/REPORT.md` retains the negative color/position checks,39 units and56 hosted state comparisons.

A40KB nested custom definition previously raised RecursionError during catalogue enumeration. The store now reports a normal read error, retains the malformed file, continues listing valid/factory definitions and supports repair/retry. Damaged hidden metadata also fails as a controlled read error without resetting tombstones. Five backend tests demonstrate four former recursion failures and unchanged size limits; real chooser/error/Cancel workflows are separate proof below.

## Validation obtained

- Integrated public suite:361 tests,358 passes and3 explicit private-media skips; no failures. These are selected tests, not the entire project total.
- Source-bound host Display runs at800×600/1280×720:20 complete calibration windows exact; four Settings windows differ only inside the recorded resolution-data area. All20 real error/focus cases pass, including third-application focus, held pointer, owner teardown, retry and retention of the desktop keyboard selection. Legacy default dialog flows and baseline rasters remain checked separately.
- Actual non-admin guest: V22's30 distinct eight-provider customizations pass with durable exit0. The malformed-file chooser/error/repair/Cancel sequence passes, preserving all12 user preferences. No parser/provider/error mocks are used.
- Actual non-admin V23 guest Display runs atboth800×600/1280×720:24 captured states each, all caption comparisons0, child exit0 with a durable tested-child exit record. Exact native raw comparisons give all12 full800 windows plus8 full larger-viewport windows at0; the four Settings resolution-data differences remain recorded. Full source/art inventories are unchanged.
- Current193-file V22 source pending-preview audit:52/52 preset first/repeat samples and4/4 Current samples exactly match the sealed native393×333 preview region. No Apply occurred in that audit. It does not establish applied whole-desktop equivalence.

Guest color preparation measured29.79ms cold at800 and25.75ms at1280; repeated preflight maxima0.070/0.033ms. These are preparation timings, not full applet startup/boot benchmarks.

## Setup and delivery boundary

The new setup stage checks all nine private role files and the four source bitmap bindings before publishing. Two independent incremental bundles have3004 files/3003 payloads with identical bytes and modes, preserving2994 prior payloads. All14 altered source inputs are rejected and cache repair is validated. No runtime package/service/architecture is added. See `DISPLAY_ROLE_SETUP_2026-12-19.md` and `config/installer-dependencies.json`.

Evidence roots: `private/theme-consumer-integration-v22-qa-20261219`, `private/display-body-guest-kit-r2-20261219`, `private/theme-malformed-uat-20261219`, `private/theme-preview-v22-20261219`, and `private/theme-consumer-integration-v23-20261219`. V24 is active with actual visible Settings640 pending edits retained through desktop Properties reactivation, then cancelled without Apply. Six actual guest jobs pass, including body800/1280, lifetime800/1280, partial imports and malformed recovery. V25 adds only Run input fixes; final delivery readback/checkpoint is recorded separately.

## Remaining work

Existing-window reactivation is corrected: validation/cache warming is separate from one-time begin, and failed tray launches cannot switch tabs. Actual same-window and failed-tray full-window snapshots remain identical atbothsizes. Two whole-section omission cases now match measured native behavior; four additional measured partial-import cases remain incomplete (see THEME_PARTIAL_IMPORT report). Named30 workflow-plan coverage, arbitrary wallpaper device RGB, full non-ASCII/live font ownership, all saver programs/audio playback, other Display tabs and all release/component profiles remain incomplete. New preset samples cannot substitute for those effects. RTM/SP1/OSR1 remain not_tested, with no evidence inherited from OSR2.5.

Current visible delivery is V25, verified193 source/3004 assets, with working checkpoint themes-v25-validated-20261219. The selected public suite is now391:384 pass,3 private-media skips,4 expected native compatibility failures. Earlier361-count evidence remains scoped to its earlier candidate.
