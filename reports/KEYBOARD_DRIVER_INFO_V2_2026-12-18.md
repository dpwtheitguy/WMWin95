# Keyboard read-only field — secondary keys and word selection

This v2 closes the specifically requested remaining workflows in a private Keyboard-only candidate. It preserves the v1 freeze and shared TextEntry defaults. Root still owns normal-entry guest delivery; no whole-applet/all-release completion claim.

## Original facts

`private/keyboard-driver-info-v2-20261218/{classic,ie4,plus}` contains31 independently recorded states per profile (93 captures). Native paced keybd_event uses scan codes; double-click is actual logical-primary mouse_event, respecting SM_SWAPBUTTON. Every unique before checkpoint was restored with zero framebuffer difference and floppy ejected; all three leases explicitly released. Metadata records actual Edit HWND focus/selection/text/bounds/style. Component/font/depth provenance remains the sealed per-profile metadata in the v1 report. These are three OSR2.5 configurations, not RTM/OSR1.

For `Standard 101/102-Key or Microsoft Natural Keyboard`:

- Ctrl+Left from50 visits42,34,24,21,9,0; Ctrl+Right from0 visits9,21,24,34,42,50. Endpoints clamp. Slash/hyphen inside `101/102-Key` are not delimiters: words are separated by whitespace.
- Ctrl+Shift+Left/Right preserve the anchor and extend the same word ranges. Ctrl+Home/End and their Shift variants use the corresponding text endpoint and preserve the anchor only with Shift.
- Ctrl+Insert copies the current all-text selection exactly. Shift+Delete, Ctrl+X/V and Shift+Insert leave field text and selection unchanged. These observations establish read-only value/selection rejection, not every possible clipboard side effect of cut aliases.
- Double-clicking inside Microsoft selects24..34, including its trailing space. The original pointer is parked outside the field before artwork capture.

The helpers/fixtures and native raw states remain private; no licensed art is redistributed. Word-policy facts were relayed through root to the independently owned Regional work, without changing another consumer or asserting that IE4 Run shares this edit profile.

## Candidate and effects

Baseline is exact root8414 source `private/system-polish-delivery-20261218/src`. Candidate `private/keyboard-driver-info-v2-20261218/src` overlays only apps/keyboard.py, including the v1 field and the new bounded additions. `accepted-scope.json` checks all149 source files, added/removed files and native libraries. Frozen accepted SHA256: `23017abd4c89c3e05924d6f265647e7e29bdf5258374451c8c35ac4fe314159b`.

Review patches: `keyboard-driver-v2-accepted.patch` (complete delta over8414) and `keyboard-driver-v2-accepted-increment.patch` (delta over frozen v1). Earlier934/7965/ce3 provisional hashes and their patches are superseded. Runtime still displays the existing generic Linux label `System keyboard`, never a fictitious Windows .DRV. Change-driver remains disabled with its existing accessible explanation.

Pure whitespace-boundary helpers live in this consumer; Ctrl+word movement and Shift ranges use them, Home/End accept modifiers, Ctrl+Insert routes to the same selected-text copy operation as Ctrl+C, and double-click initializes the measured word range. Shared single-line edit behavior elsewhere is unchanged. The field switches to the existing original beam cursor on hover and restores arrow outside. Cursor updates are cached by role, including page changes beneath a stationary pointer; no filesystem/policy scan or polling is added to each motion.

## Validation and discovered defects

`before-v1.json` reproduces three absent v1 behaviors with actual XTest: Ctrl+word movement, Ctrl+Insert copying and double-click word selection. The new check_driver_v2.py runs16 distinct pure word-boundary vector assertions and real keyboard/clipboard/pointer workflows with both native-equivalent50-character and actual15-character labels at800×600 and1280×720. All four final-*.json files pass with the accepted loaded-source hash. These are16 distinct vectors rerun across fixtures, not64 different unit tests.

Hover checks read actual X server cursor pixels/hotspots through XFixes, rather than asserting a cached role: beam32×32 hotspot15,16 inside; arrow32×32 hotspot0,0 outside, both exactly matching the existing original pointer-library input. Moving the pointer once, then changing away from General using keys restores arrow; returning to General restores beam without pointer movement. All four final fixtures pass these checks. XFixes is a QA reader only; no new runtime library is required by this patch.

The visual discovery pass found reverse-selection carets inside navy are native yellow(255,255,0), while the caret outside selection is shadow gray. It also caught an implementation mistake using normalized RGB for Painter.fill; that API takes integer0..255. Both failed comparisons are retained. The accepted painter now produces60 zero-difference whole273×23 field regions (ten named states × three native profiles × two viewports), including new reversed word selections and double-click selection. Explicit caret-on/off phases are matched; no pixels are masked. Results: final-field-visual-comparisons-v2.json.

V1 Ctrl+C/all/partial selection, plain arrows, Ctrl+A no-op, typing/Delete/Backspace rejection, pointer caret/drag, Tab/Shift+Tab and Escape regressions pass on final source at both sizes (accepted-v1-regression-*.json). Default Enter also closes and invokes the existing unchanged-settings apply once through the fake backend (accepted-enter-800.json). All backends are disposable fakes; no host XKB writes, package transactions or VM deployment occurred.

## Acceptance boundary

The requested Ctrl-word, legacy-copy, double-click-word, Home/End-modifier and mutation-rejection list is implemented and tested for this default-profile field. Shift-click/word-drag/triple-click mouse variants, arbitrary Unicode/IME inputs, custom theme/font profiles and Windows .DRV loading are not established by these captures. This remains a bounded field implementation, not a complete generic Win32 Edit certification or entire Keyboard applet acceptance. Root should promote the regressions and run the normal Control Panel/guest gate on its assembled release.
