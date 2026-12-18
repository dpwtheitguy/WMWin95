# Regional and Keyboard controls: actual guest delivery

Release `86d2d8dba180e40d` is running in the development guest. This is a bounded controls/persistence delivery, not complete Control Panel or all-release acceptance.

## Changes

Keyboard General has a read-only, selectable driver-information field, legacy word navigation, copy aliases, double-click word selection and native pointer roles. It reports the Linux keyboard truthfully; driver replacement remains unavailable with its existing reason.

Regional Settings now uses measured editable/list combo geometry, numeric choices, native edit behavior and per-page persistence. Leaving a page commits it; Cancel discards later active-page edits. Validation/write failures retain the page and pending edits. A consumer refresh failure after a successful save does not pretend the write rolled back or strand navigation. Selecting the British preset uses the measured short date; existing saved custom dates remain intact.

Windows Setup design metadata alone cannot enable an unbound control. Typed runtime bindings must supply actual support.

## Verification

- All 156 installed source files match the assembled candidate, zero missing/unexpected/mismatched (`private/control-panel-next-integration-20261218/installed-audit.json`).
- Keyboard actual XTest field/cursor suites pass 800×600 and 1280×720; 16 independent word-boundary vectors rerun at both sizes. Original evidence and limits: reports/KEYBOARD_DRIVER_INFO_V2_2026-12-18.md.
- Regional combined-source integration: 30 unit tests, eight physical suites at the two viewport sizes, and three profile-anchored comparison runs pass (`regional-integration/accepted.json`). Exact comparison claims apply only to the recorded fields/states; remaining Time/Date/Region text/preview discrepancies are not accepted.
- Actual guest Keyboard General opened with selected information; Ctrl+word/Shift selection worked and typing was rejected. Screenshots guest-keyboard-*.png retain states.
- Actual guest Number precision changed 2→9, saved on leaving for Currency, survived Cancel and reopening. A later same-page pending 3 was cancelled and reopened as 9. Original precision 2 was restored through the same native workflow. Screenshots guest-regional-*.png retain evidence.
- After restart, temporary QA shortcut is absent from Programs; user menu settings remain. Screenshot guest-menu-after-restart.png.
- Recovery checkpoint: calculator-package-gates-20261218. Working checkpoint: cpl-regional-keyboard-validated-20261218. Both verified by snapshot tool.

All artifacts above are under `private/control-panel-next-integration-20261218` unless otherwise stated. No runtime package or service was added by this delivery; existing assets are unchanged. PackageKit maintenance had already been restored.

## Remaining scope

The native 50-locale roster is not yet implemented; only the existing smaller Linux set is exposed. Time/Date/Region pending preview/text states, full applet hotkeys, all consumer effects and whole-profile visuals remain incomplete. Prepared originals are OSR2.5 classic, IE4 Desktop Update and IE4/Plus; RTM/retail-SP1/OSR1 are not accepted by inheritance. Global-key/visible-Run candidates remain separate and undeployed. Functional-level switching is still incomplete.
