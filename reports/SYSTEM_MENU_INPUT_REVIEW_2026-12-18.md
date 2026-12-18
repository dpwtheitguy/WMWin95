# System menu input review — 18 December 2026

Owned Xvfb/XTest only; no public runtime edits, actual guest control or reference VM input. Baseline is the complete fae installed export at `private/windows-setup-diagnostics-20261217/installed-src`. Candidate is Root's immutable `private/system-menu-20261218/v2-src`; exact three-file scope and hashes are in `private/system-menu-key-audit-20261218/v2-scope.json` and `v2-validation.json`.

At both 800×600 and 1280×720, 24 cases were observed; 22 scoped behavior assertions pass for v2. Two menu-open Alt+F4 controls are recorded separately, not counted as passing behavior. Internal My Computer is opened through a physical desktop double click; GTK Notepad uses the ordinary launch_accessory entry and physical caption focus. All tested menu actions, arrows, Escape and close keys are real XTest events. Source inventories match before and after every qualified run.

| Case | Installed internal My Computer | v2 internal My Computer | GTK Notepad, before and after |
| --- | --- | --- | --- |
| Alt+Space, m, Right, Escape | Menu remains; no move | Moves 8 px; Escape restores bounds | Moves 8 px; Escape restores bounds |
| Alt+Space, s, Right, Escape | Menu remains; no size | Width increases 8 px; Escape restores bounds | Width increases 8 px; Escape restores bounds |
| Alt+Space, x | Menu remains; no maximize | Maximizes | Maximizes |
| Alt+Space, c | Menu remains; no close | Closes | Closes |
| Normal window, disabled r | No action; menu remains | No action; menu remains | No action; menu remains |
| Maximized window, r | Menu remains; no restore | Restores original bounds | Restores original bounds |
| Maximized disabled m/s/x | No action; menu remains | No action; menu remains | No action; menu remains |
| Maximized menu, Down | Skips disabled Move to Minimize | Selects disabled Move | Not changed/tested by this specific internal navigation case |
| Mouse system-icon click | Restore is initially selected | No initial selected row | Not expanded to a new GTK mouse-profile gate |
| Plain Alt+F4 | Closes | Closes | Closes |

Menu-open Alt+F4 did not close either target in unmanaged owned Xvfb, before or after. Root separately observed actual development-guest My Computer closing in this sequence. This environment difference is retained explicitly; no actual-guest GTK Notepad result is inferred. The regression fixture does not assert that these controls pass.

GTK popup allocation and GdkWindow size remain 126×113. All ten captured normal/maximized GTK popup states compare at zero differing pixels before versus v2 at each viewport: twenty exact comparisons. The earlier moving candidate's global width change produced 127×113 GTK menus; v2 scopes 127 to Explorer and retains GTK 126. This is unchanged GTK rendering evidence, not a new native Notepad menu fidelity claim. Root's separate native menu art/profile gate remains the source of native acceptance.

Qualified artifacts are `baseline-800-r4`, `baseline-1280-r4`, `v2-800-r4`, and `v2-1280-r4` under `private/system-menu-key-audit-20261218`, with screenshots, popup crops, focus XIDs, bounds, row states, source inventories and the saved executed fixture. `comparison.json` contains individual evaluated behavior conditions; `v2-validation.json` summarizes scope and raster results. The private `check_system_menu_keys.py` can be reused/promoted later.

Rejected development runs are preserved: first expanded runs failed JSON serialization of a Window object; candidate-r2 was rejected when source changed during the run; r3 hit a click-series setup boundary after the fast plain-close case. The corrected fixture waits longer than the configured 500 ms double-click interval between independent desktop-entry cases. These are harness corrections, not additional product defects or passing gates.

No full system-menu completeness claim is made. Actual guest physical retest, native art acceptance and the separate native GTK menu geometry/font gate belong to Root's delivery validation. No RTM/retail/OSR1 or cross-profile acceptance is inherited from these owned-X11 observations.

## Promoted public fixture

`dev/check_system_menu_input.py` (SHA256 60bf77606967e6a5d3eeea6151508d256f400236e0294e91b5d1cce32ea8233b) runs successfully against immutable v2 at 800×600 and 1280×720: 22/22 explicit checks at each size, 24 observations, no GTK criticals or traceback, and complete source unchanged. Outputs are `public-800`, `public-1280` and `public-validation.json` in the audit directory. No public script/runtime edits were made by this verification.

One assertion-strength difference is recorded: public x/max-r and disabled-command branches verify bounds but omit the private checker's menu-dismissal/retention conditions. All current saved public observations also satisfy those stronger conditions in independent postchecks. This does not invalidate current behavior results, but the promoted fixture could preserve those conditions for future regression detection.

Root-reported guest input limitation, separate from these tests: USB-injected input stalled despite a GDK MOUSE source. Selecting existing QEMU vmware absolute device #5 recovered input. Temporarily changing the device power policy from auto to on was ineffective and was reverted to auto; no persistent power-policy fix is accepted. We did not control the actual guest or independently retest this transport issue. Root's separate guest system-menu captures/gestures must not be replaced by the owned-Xvfb results.
