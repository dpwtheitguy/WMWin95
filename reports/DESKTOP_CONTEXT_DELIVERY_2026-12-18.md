# Desktop menu and shared dialog delivery — 18 December 2026

Development guest release **a7737718ba4714ad** replaces75c9896b0b08205f. The immutable candidate changes five runtime modules and contains 149 source files. Complete installed SHA256 inventory equals the candidate; private/desktop-context-integration-20261218/installed-audit.json records it. This accepts the bounded delivery below, not full desktop-menu or Control Panel parity.

## Delivered and measured

The desktop background popup has separately measured OSR2.5 classic and IE4/Plus parent layouts. Arrange Icons now has the measured 110×100 child, native overlap and 21-pixel checkmark. Forty-eight full parent/child/combined geometry and unmasked RGB comparisons pass with zero differences at 800×600 and 1280×720. Twelve existing Explorer system-menu comparisons also remain exact. Frozen integrated evidence: private/desktop-context-v2-qa-20261218/README.md; candidate manifest and source scope: private/desktop-context-integration-20261218/candidate-v2.

Input uses existing XInput2 grabs/replay rather than runtime synthetic clicks. The integrated candidate passed 102 primary and 28 additional isolated input checks, including delayed hover handoff, keyboard Left, queued and held events, foreign processes, teardown and failure fallback. Those counts are separate from48 image comparisons. No assertion that isolated XTest equals every physical device is made.

Actual800×600 development guest, current absolute vmmouse adapter: opening the desktop popup, moving to a separate GTK process and clicking delivers exactly one press, release and activation. A rapidly queued second opening/click increments all counters once. A third held press reaches the target; dragging out before release adds the release without activating. Retained receipts: guest-counter-once.json, guest-counter-queued.json, guest-counter-held.json, guest-counter-dragout.json. Actual input-focus sampling reported XID 1 and no _NET_ACTIVE_WINDOW while GTK reported active/focused; **general WM activation is not accepted from this fixture**. No USB-driver or reboot recovery claim is made.

Automatic arrangement now pauses after one write failure, preserves the saved preference and last good positions, reports one deferred native prompt and supports explicit retry. Its 25 unit checks and physical prompt/error-route checks are documented in reports/DESKTOP_AUTOMATIC_GUARD_2026-12-18.md. The inherited overflow renderer still needs a reachability fix.

The shared run_dialog helper now destroys a modal with its parent. Eight integrated owned-X11 cases pass, including NativePrompt, namespace confirmation and FileDialog owner destruction, plus real Save/Cancel/OK/Escape/default-No input. Teardown returnsNONE without orphan or grab and consumers require explicitOK/YES. Existing full dialog images remain unchanged; CommonDialog checks pass both sizes. Reusable regression: dev/check_dialog_lifecycle.py. Detailed evidence: reports/DIALOG_OWNER_LIFECYCLE_2026-12-18.md.

## Delivery and limits

Verified checkpoints: before-desktop-context-20261218 and desktop-context-validated-20261218. The separate pointer test process was stopped, receipt retained. Target libXi6 version 2:1.8.1-1ubuntu0.2, GTK 3.24.41-4ubuntu1.3 and python3-gi 3.48.2-1 were already installed; no APT operation was needed. Their read-only inventory is guest-dependencies.json. libxi6 is now an explicit setup dependency, not a click-time installation.

New and Active Desktop child artwork, inline folder rename, Desktop shortcut wizard, unsupported ShellNew types, overflow reachability, complete Apply/persistence and general foreign WM integration remain incomplete. RTM, retailSP1, OSR1 and other release evidence is not inherited from OSR2.5. No whole-applet100% claim is made.
