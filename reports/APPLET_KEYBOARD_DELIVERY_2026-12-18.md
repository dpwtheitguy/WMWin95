# Control Panel keyboard delivery — 18 December 2026

Release **99a09cadaf3760ce** delivers two bounded fixes on top of a7737718ba4714ad. All149 installed runtime files match the immutable candidate. This is not full keyboard, applet or release parity.

## Reproduced defects and fixes

Date/Time's time editor interpreted Alt+A as plain A and changed PM to AM instead of executing Apply. The physical owned-X11 baseline recorded hour 1, zero backend calls after an initial 13:25 edit. The corrected handler restricts numeric and A/P text editing to events without Alt/Ctrl/Super/Meta; ordinary Shift remains usable. Alt+A now reaches the existing enabled Apply action. Plain A/P, modifier rejection, Ctrl+Tab, Ctrl+Shift+Tab and Cancel are covered using a fake clock backend. No test requires changing the host or guest clock. Seven keyboard cases plus the Cancel effect check pass at 800×600 and 1280×720. Existing nine Date/Time conversion/rollback tests pass. Public reproducible fixture: dev/check_datetime_keyboard.py.

Accessibility FilterKeys radio buttons already displayed native underlined labels, but the helper omitted enabled radio mnemonic registration. Alt+N now selects the slow/quick keystroke option; Alt+O restores the repeated-keystroke option. Disabled shortcuts stay unregistered; Escape preserves parent pending state. Public physical fixture: dev/check_accessibility_keyboard.py; both resolutions pass against the integrated candidate. The initial full dialog image remains byte-identical to baseline; this is an implementation art-invariance check, not a new full native acceptance claim.

## Actual development guest

Normal Start > Run entry points control timedate.cpl and control access.cpl open the installed applets. The time-field Alt+A check with unchanged settings retains PM and disabled Apply; no clock write is invoked. Ctrl+Tab and Ctrl+Shift+Tab select Time Zone and Date & Time, and Escape closes. Early immediate screen capture preceded repaint and is excluded; settled timezone/date-return captures show the actual tabs.

FilterKeys Settings: physical Alt+N/Alt+O select the expected opposite radio buttons and corresponding enabled Settings buttons. Escape closes child and parent without applying. Screenshots and exact installed source audit are under private/applet-keyboard-delivery-20261218. Recovery and working checkpoints before-applet-hotkeys-20261218 and applet-hotkeys-validated-20261218 are verified. No dependency, asset or privileged-policy change is introduced.

## Remaining completeness work

The source keyboard inventory covers20 catalogue entries and27 class/page groups; it is not proof that every native control or tab exists. Six routes remain unimplemented software: Add New Hardware, Internet, Modems, Passwords, Power and Users. The14 routed entries are not all complete. Shared tabstrip Tab/Shift+Tab and Left/Right parity is a separate original-VM gate now being investigated. See reports/CONTROL_PANEL_KEYBOARD_AUDIT_2026-12-18.md and private/applet-profile-audit-20261218/control-panel-parity.json. The latter inventories20 entries, 46 authored tab surfaces and 14 evidence profiles; missing release references remain not_tested. RTM, retail SP1, OSR1, OSR2, OSR2.1 and OSR2.5 are separate from Plus and IE4 components. No invented OSR3 profile or inheritance is used.
