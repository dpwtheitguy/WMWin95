# Keyboard tab modifiers — measured correction

A private correction fixes the opt-in tabstrip regression: Ctrl+Left moved right and Ctrl+Shift+Right moved left because the code treated every Ctrl chord as Ctrl+Tab. It also stops Alt+Arrow from changing tabs and implements measured Ctrl+PageUp/PageDown page navigation. This is Keyboard-only opt-in behavior, not acceptance of all applets.

## Original evidence

`private/applet-tab-modifiers-20261218/{classic,ie4,plus}/state-00..19.{json,png}` records60 original states. The private i386 probe uses paced native keybd_event with keyboard scan codes and extended flags. State JSON records actual HWND focus/class/control bounds, selected/focused tab, GetVersion and SM_SWAPBUTTON. No focus is forced. Unique before snapshots were restored; all three restore-diff.json results are0 and probe floppies are ejected. Reference leases were explicitly released before the next agent's probe.

Reused exact component/font/display metadata: `private/applet-tabstrip-metadata-20261218/summary.json` (MAIN.CPL4.0.0.1111; classic Shell4.0.0.1111/Comctl4.70.0.1146; IE4/Plus Shell+Comctl4.72.2106.4;800×600×8bpp/96dpi/enUS). Profiles remain three OSR2.5 configurations, not RTM/OSR1. Current key probes record swapped-button mappings without using pointer injection.

All three references agree:

- Ctrl+Left and Ctrl+Shift+Left move left; Ctrl+Right and Ctrl+Shift+Right move right. At either end, movement clamps instead of wrapping. Every combination was measured from Speed, Language and General.
- Alt+Left/Right from the middle tab leave selection and actual tabstrip focus unchanged.
- Ctrl+PageUp/PageDown from Language tabstrip select Speed/General and retain tabstrip focus.
- From Speed's delay slider, Ctrl+PageUp wraps to General and Ctrl+PageDown selects Language, transferring focus into the destination page.

The native General destination focuses a driver information Edit. Existing Win95LX General has no equivalent edit tab stop and focuses OK. This is a concrete pre-existing page-control fidelity gap; the new page-key test accepts page navigation and page-owned focus, not exact General control parity. No claim that every hotkey or control is finished.

## Source and checks

Baseline: exact deployed9d4ce source `private/system-keyboard-integration-20261218/src`. Candidate: `private/applet-tab-modifiers-20261218/src`. Only `win95lx/apps/property_sheet.py` differs (full-tree scope.json passes); SHA256 `a75b00000db347750a5513093619fe934d1b50f3f0bc414d1e01d27c7bf40144`. Frozen earlier source remains untouched. Reviewable delta: property-sheet-modifiers.patch.

Navigation distinguishes page keys from arrow keys: Ctrl+Tab/Shift+Ctrl+Tab and measured Ctrl+PageUp/PageDown wrap, arrows use their actual direction and clamp regardless of Ctrl/Shift, Alt arrows are not handled. Unmeasured Shift+Ctrl+Page combinations are not newly enabled. Shared opt-in remains off for other applets.

Owned-Xvfb physical XTest check_modifiers.py covers18 cases. Baseline fails14 cases; candidate passes18/18 at800×600 and1280×720 (`before-all-800.json`, `after-800.json`, `after-1280.json`). Setup explicitly assigns the origin page/tab focus before injecting each real chord; these tests prove routing from that prepared state rather than claiming every origin was reached by a pointer. The prior fully physical Tab traversal and pointer fixtures were rerun on the corrected source at both sizes: standard-*.json and pointer-*.json pass, including pending slider edit/Cancel and mouse/keyboard focus coupling.

The draw method AST is byte-equivalent structurally to the baseline (`draw-unchanged.json`); this patch changes no artwork or assets. Earlier named native strip equality is retained for the unchanged renderer. No new runtime dependency/service, no host/session backend effect, no shared source edit and no guest deployment by this agent. Root's normal-entry guest regression remains required before acceptance.

Recommended permanent regression: extend dev/check_keyboard_tabstrip.py with the modifier matrix and explicit expected direction/wrap policy, not only Tab/Right/Ctrl+Tab happy paths.
