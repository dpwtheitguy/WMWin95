# Themes: live font rendering work — 19 December 2026

Themes remains incomplete. The user VM has not received this candidate. These results separate the theme preview, live font renderer and actual desktop application.

## Defect and implementation

The existing live FontLibrary differs from original GDI glyphs for43 of45 nominal font records;28 have different cell heights. Windows maps several small MS Sans Serif requests to its13px bitmap strike. Our former proportional scaling instead made an−8 request9px high. Using original font files through FreeType alone also did not reproduce GDI.

A private successor moves the reusable GDI glyph reader into the assets layer and gives FontLibrary an exact-record lookup. Measured ASCII glyphs use original GDI draw-source data. Unmeasured records and non-ASCII retain the existing fallback. The live adapter does not use the preview's fixed whole-label artwork. One Lucida Sans bold italic record remains excluded because generic string positioning is unqualified.

Four additional record aliases are individually measured, rather than inferred from a nearest-size rule. Classic and IE4 references independently supplied glyphs, advances, metrics and twelve text extents per record. Their−5 normal and−12 bold requests match existing strikes;−13/−15 normal use an additional preserved original strike. These prepared references are OSR2.5 configurations, not RTM/OSR1 acceptance.

## Evidence and scope

- Frozen private source180: `private/theme-live-font-prototype-v2-20261219/source-manifest.json`, SHA256 `6f780e87c6a798bb94db3b13f5c5effb78951929173df4404a71ed179a02c6b7`.
- Assets2990: `assets-manifest.json` alongside it, SHA256 `459e6f85cc44660d995ffc88215b7eb61dd951ca15068511ec4d07f27d4e09b6`.
- Six focused tests pass, covering48 measured font records/4560 glyphs, cache reuse without text-time file reads, fallback, corrupt inputs and path rejection.
- `labels-comparison.json`:576 independently drawn original whole-string masks and extents match generic glyph positioning exactly. This is a bounded English text sample, not arbitrary-text or full-window acceptance.
- `private/theme-live-font-native-20261219/gate.json` and `adapter-proof.json` preserve separate classic/IE4 API evidence and the direct production-path comparison. Reusable `stage_strikes.py` reproduces the extended atlas; no screenshots are runtime input.
- Existing combined Themes checks pass against this successor at800×600 and1280×720:45 measured visual-component preview states per size, #210 Previews input/ownership/teardown and phase-qualified pointer comparisons. Animated/caret raw differences remain13/490/229 pixels in their recorded states; six matching-phase comparisons are exact. This does not accept all eight component checkbox states: the offline screen-saver provider is absent.
- Constructor median37.3ms and warm text/glyph pass0.0086ms in the recorded microbenchmark. These exclude process startup, GTK paint and physical presentation; they are not end-user latency claims.

## Remaining acceptance

Independent code review, complete actual theme Apply/Cancel/rollback/persistence, desktop and Explorer title/menu/icon geometry, restart recovery, italic positioning and non-ASCII behavior remain. Native actual-Apply component ownership is being measured separately; pending-preview behavior alone cannot establish it. No complete Themes, applet, whole-desktop or unavailable release-profile acceptance is claimed.
