# Automatic desktop arrangement: failure guard

Private v2 candidate: `private/desktop-automatic-guard-20261218/src`, copied from the immutable `private/desktop-context-integration-20261218/candidate-v1/src`. No shared source or VM was changed. The patch is `automatic-guard-v2.patch`; full-tree scope permits only Shell app.py and desktop_commands.py. The other agent's open_menu function is byte-identical.

## Reproduction

The actual map and size-allocation GTK callbacks, refresh_desktop_files and release-finally route called arrange directly. Injecting a positions-write OSError with saved Auto Arrange true produced15 unhandled/repeated callback errors and15 write attempts in the bounded fixture; release-finally also lost the underlying release result. No native failure notice appeared. Before evidence: `before-3/routes.json` and `before-3.log`. Earlier before/before-2 attempts failed fixture setup and are not defect evidence.

## Policy

All four automatic routes now call automatic_arrange. It guards against reentry and, after the first failure, pauses further automatic attempts for this session. It preserves the saved Auto Arrange flag, checked state and last good icon-position data. It does not pretend the persisted setting is off or label an access/storage error a hardware limitation.

One deferred idle callback uses the existing Windows-styled message box. No modal loop is entered from GTK size allocation. The checked Auto Arrange entry retains an accessible failure reason, and F1 capability details include it. Successful explicit sort/Line Up or a successful off/on change clears the session pause; failed manual retries retain it. Queued notices become inert after successful manual recovery, and owner destruction cancels a pending notice.

Before opening any desktop command error prompt, the scoped error helper explicitly dismisses/destroys the desktop GtkMenu and ends pending desktop gesture tracking. Instrumentation at message_box entry proves the old error helper still had a visible popup; the new helper has no popup, pending gesture or active desktop grab before prompt construction. GTK eventually hid the old popup by the mapped-dialog stage, so this is a precise pre-construction ownership correction, not a claim that the old GtkMenu always remained visible after mapping.

## Validation

- **25 unit tests pass**, including all18 prior command/transaction regressions and7 automatic guard, reentry, reason/help, manual retry, stale notice and queued-owner-teardown cases (`unit.log`).
- Actual automatic event routes under owned Xvfb: zero unhandled errors, one failed write, one deferred notice, Auto Arrange still saved/checked true, old file bytes/memory preserved and release result preserved. Explicit sort recovers (`after/routes.json`, `after/recovery.json`). The core release implementation is stubbed only in this routing fixture to isolate its automatic finally callback; this is not a full drag UAT claim.
- Actual native-styled266×173 error prompt appears once and dismisses through physical XTest Escape (`notice/result.json`, screenshot).
- Open desktop popup → failure → prompt → physical Escape and physical OK both pass. Held secondary gesture → failure → release/Escape also passes. Before prompt construction, popup/pending/active grab are absent. After closing the prompt, a Start click opens once, Escape closes it, and a new desktop context menu opens/closes normally. Receipts: `popup-after-entry`, `final-popup-ok`, `final-held-escape`.
- Pre-construction negative regression: `popup-before-entry/message-entry.json` records popup_present=true without the scoped dismiss helper; the corresponding check fails. Final cases record false for all three ownership fields.

These are800×600 owned-X11 source checks. No original Windows failure analogue, new pixel-identical error-message claim or real guest delivery is implied. The prompt reuses existing native assets/controls; no new runtime package or shipped asset is introduced.

## Remaining limits

The prior overflow renderer/reachability and all-client desktop menu input holds are unchanged. This is a session failure guard, not a crash-recovery system. Queued-notice owner destruction is covered; destruction while an existing native error dialog is already running is not accepted here. A failed test fixture exposed that the shared legacy native_prompt lacks destroy-with-parent behavior; root was notified separately. Failed OK fixture attempts using Gtk.Button text rather than the artwork button's accessible name are preserved but excluded; final OK input uses the actual accessible control and allocated hitbox.
