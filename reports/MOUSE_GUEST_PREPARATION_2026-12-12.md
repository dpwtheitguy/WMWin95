# Mouse guest delivery preparation — 12 December 2026

Read-only inventory completed through the existing pinned SSH identity and known-hosts entry. `dev/check_mouse_guest.py` checks hostname `win95lx-dev`, resolves `/opt/win95lx/current`, hashes selected modules/assets and queries package/library presence. It does not import the guest applet, read user preferences, call the X session, install anything, write guest files, or restart/deploy/reset the VM.

Evidence: `private/mouse-guest-inventory-20261212-final.json`. Installed release is `/opt/win95lx/releases/9e2b2071f316e8e8`. All seven inspected installed modules exactly match the older `private/taskbar-delivery-20261211/candidate/src` equivalents. Current checkout differs in five:

- `src/win95lx/apps/mouse.py`: Save As/replace/Delete actions and UI reasons.
- `src/win95lx/control_panel/mouse_preferences.py`: custom scheme persistence/validation/transaction state.
- `src/win95lx/apps/property_sheet.py`, `src/win95lx/shell/command_button.py`, `src/win95lx/shell/widgets.py`: newer shared-control/focus infrastructure; these must be reviewed as shared changes rather than silently swept into a Mouse-only claim.

`apps/dialogs.py` and `assets/cursors.py` match current source already. Root should either seal and validate the current combined candidate including all five differences or explicitly prove the Mouse pair works with the old shared modules. This inventory does not authorize mixing versions without tests. Existing Shell pointer-library, cursor application and catalog routing are present; no new privileged Mouse service is needed. Mouse's normal X11 mapping/acceleration uses libX11, cursor application uses existing GDK/CUR assets, and custom scheme preferences are per-user.

The 1,438 inspected installed Mouse/pointer/cursor/font files have no digest differences against corresponding staged local files. Required assets are the existing `mouse-{buttons,pointers,motion,general}-frame.png`, `mouse-test-00.png` through `mouse-test-31.png`, `mouse-icon.png`, `pointer-schemes.json` and all files referenced by its frames, existing cursor artwork, and `ms-sans-serif-8.fnt`. Custom Save/Delete itself introduces no new artwork. The count is an inventory count, not independently accepted pointer states; the checker reports existing matching paths and does not prove missing local-only unrelated assets.

Existing guest packages: python3-gi 3.48.2-1, python3-gi-cairo 3.48.2-1, python3-cairo 1.25.1-2build2, gir1.2-gtk-3.0 3.24.41-4ubuntu1.3, libX11 2:1.8.7-1ubuntu0.1, libXcursor 1:1.2.1-1build1 and fontconfig 2.15.0-1.1ubuntu2. Both X11 and Xcursor shared libraries resolve. Presence is not runtime acceptance; no new package requirement was found for the custom scheme slice.

Current source `test_mouse_preferences.py`: 11 tests pass. Existing `dev/check_mouse.py` already covers broader Mouse control/actual isolated-X11 effects and uses a private original `arrow_m.cur` fixture. Before delivery, add or confirm physical Save As, replacement No/Yes, Delete No/Yes, role Browse/Default, parent Cancel/Apply/reopen, invalid-name/native error, failure rollback and restart persistence checks using the sealed candidate. Compare native Save/Delete child states across matching classic/IE4/Plus conditions and verify final guest pointer effect. No such new physical guest acceptance was performed by this inventory.

## Clean Mouse-only candidate gate

A clean candidate was copied from the exact installed-source counterpart at `private/taskbar-delivery-20261211/candidate/src`. Only `win95lx/apps/mouse.py` and `win95lx/control_panel/mouse_preferences.py` were overlaid. No newer shared controls were included or required. Candidate: `private/mouse-only-20261212/src`; sealed manifest SHA256 `510baf5d757083cb7c719f74e39d5c276c53b48b0ec3ae9ad09f5a7ef9d5cb6b`. All Python hashes were unchanged after tests, and the overlay comparison confirms exactly those two files differ from the baseline.

The extended current `dev/check_mouse.py` ran through a pinned-package preload bootstrap on separate owned Xvfb displays at 800×600 and 1280×720. Both passed: 15 grouped checks and 67 native named comparisons per run, zero failures. Evidence: `private/mouse-only-20261212/summary.json`, source manifest, `gui-800/report.json`, `gui-1280/report.json`, logs and actual captures. The harness's generic checkout-oriented source identity is not the executed-candidate identity; the sealed pinned manifest and bootstrap establish that boundary.

These runs include actual isolated-X11 pointer mapping/acceleration and GTK timing, CUR hotspot/application, native command focus/press/leave behavior, custom scheme focused Enter Save, pending/Cancel isolation, Apply/select/Delete No/Yes, retained current combination, persistence and F1 reasons. They do not establish genuine installed guest clicks, all native child Save/replace/Delete dialog visuals, or complete Mouse parity. The clean candidate is ready for root's bounded guest delivery/acceptance decision; no guest deployment or restart was performed here.
# Root guest delivery follow-up

December16 scope correction: the earlier private host baseline was verified
against seven inspected guest modules, not the complete installed source tree.
A later complete read-only export revealed additional draft Shell/Start-menu
modules and added files in that host package. Its host results remain pinned
candidate evidence, but the phrase "exact installed baseline" must not be read
as a whole-package identity claim. The actual Mouse guest workflows below were
tested in the installed two-module delivery independently and remain valid.
Subsequent candidates now use complete exported source inventories and an exact
allowlist through `tools/candidate_scope.py`.

Activated release `da097558c8398210` by cloning the inspected installed release
`9e2b2071f316e8e8` and replacing only `apps/mouse.py` and
`control_panel/mouse_preferences.py`. No newer shared controls were included.
The normal non-admin desktop path was exercised through Run → `control mouse`.
Physical QMP keyboard/pointer tests passed Save name/Enter, Apply persistence,
replace confirmation/No, Delete No, Delete Yes pending followed by parent Cancel,
reopen preserving that saved scheme, and Delete Yes/Apply with independent file
readback. The QA scheme was removed; basic pointers, speed2 and right-handed
mapping were retained. No audio setting changed.

Evidence: `private/mouse-only-20261212/guest-delivery.json` and `guest-*.png`.
Recovery `before-game-mouse-20261212` and working
`mouse-custom-working-20261212` checkpoints were verified. Physical guest checks
were at800×600; the1280×720 acceptance remains the separate pinned isolated run.
No new whole-dialog native equality, driver replacement or pointer-trail
completion is claimed. The maintenance helper read preferences for independent
readback; normal applet operations required no elevation UI.
