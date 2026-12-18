# Control Panel keyboard audit — bounded source inventory

This is incomplete keyboard coverage, not 100% applet or release acceptance. The machine-readable inventory is `private/control-panel-keyboard-20261218/keyboard-matrix.json`: 20 catalogue entries and 27 source class/page groups. Every listed page records mnemonic, default, Escape, Tab and Ctrl+Tab workflows and candidate coverage paths. Coverage paths are discovery hints, not tests rerun or assertions that every control is covered. The baseline is deployed75's pinned `private/desktop-context-integration-20261218/base-src`; no user/reference VM was controlled and no shared runtime changed.

Six catalogue entries lack implemented routes: Add New Hardware, Internet, Modems, Passwords, Power and Users. The remaining fourteen routed entries are not certified complete. Native per-control inventories across RTM, retail SP1, OSR1, OSR2 and each prepared OSR2.5 configuration are missing from this audit. All native profile cells remain explicitly not tested. Add/Remove is inventoried only; another agent owns its changes.

## One reproduced defect and private fix

Accessibility FilterKeys Settings paints the native resource labels `Ign&ore repeated keystrokes` and `Ig&nore quick keystrokes and slow down the repeat rate`, but its radio helper omitted mnemonic registration. Actual XTest Alt+N in the pinned baseline leaves bounce mode unchanged. The private candidate registers the mnemonic only for enabled radio controls, matching the existing checkbox helper. Alt+N now selects slow, Alt+O returns bounce; disabled Alt+U stays unregistered. Escape leaves the parent's pending state unchanged. The fake backend rejects attempts to apply or snapshot, so the fixture cannot modify XKB or session settings.

Evidence: `before.json` fails the expected mode transition; `after.json` and `after-1280.json` pass at 800×600 and 1280×720. The whole initial dialog PNGs before/after are byte-identical. These are implementation comparisons, not fresh original profile acceptance. Original label input comes from retained `private/shell-assets/accessibility-native-layout.json`; no new licensed assets were extracted or redistributed.

Candidate path: `private/control-panel-keyboard-20261218/src`. Changed runtime path only `win95lx/apps/accessibility.py`, SHA256 `b636c2fe181e3685d2334f0c880af1414c7cf9cf70c9d685f9ae9948c8528ae9`. Full-tree `scope.json` passes exact allowed-path checking. Patch: `accessibility-radio.patch`. Fixture: `check_radio.py`; use its owned-Xvfb wrapper with the private GTK runtime on PATH. No new runtime dependency.

## Highest-value next keyboard closures

1. Shared PropertySheet Tab navigation excludes the tabstrip. Ctrl+Tab cycles pages, but source support does not establish native Tab-to-tabstrip plus Left/Right behavior. Measure a representative original keyboard page in classic/IE4/Plus, then test active page separately from keyboard focus, forward/backward wrapping and pending edits.
2. Enumerate every enabled mnemonic from live hit registration on each page, detect duplicate keys and compare resource labels. Drawn ampersands/underlines alone do not prove a route; the radio defect demonstrates this. Include disabled controls and their keyboard-accessible reason.
3. Exercise each popup/child state with Escape, Enter, Tab, Alt+F4, Ctrl+Tab and owner destruction. Test pending edit/Cancel/Apply/reopen effects and actual X focus, not only direct handler calls. Fonts, Printers and legacy Display are distinct surface types and cannot inherit PropertySheet claims.

Display's source has background/screensaver/settings routes; Appearance and Web must not be assumed functional from painted tab artwork. The matrix is intentionally a source starting point rather than a complete native tab taxonomy. Run current guest checks and native-profile input gates before releasing even this small fix. No broad performance or applet-complete claim is made.
