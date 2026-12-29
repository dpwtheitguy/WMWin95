# Network 1.0 implementation and acceptance plan

28 December2026. Scope:`NETWORK_1_0_SCOPE.md`. Deliver usable IPv4,Ethernet and
personal Wi-Fi through period controls. Novell NetWare,VINES,obsolete protocol
bindings and file-sharing parity do not block this release. Unsupported security
modes stay explicitly described; no fixture pass means whole-app completion.

## Stage1 — verify the live IPv4 effect

Feature:read a bounded,typed active-device snapshot separately from saved profile
settings. Verify adapter/profile identity,activation,IPv4 address/prefix,gateway
and manual DNS/search settings after an active-profile edit. DHCP requires a usable
leased address, not an empty stored auto-address field. Inactive profile edits
remain saved-only and must not activate a disconnected adapter accidentally.

Implementation:shared `control_panel/network_runtime.py`; read-only
`dev/check_network_runtime.py` evidence collector; integration with the scoped
service's existing verification/rollback boundary. Queries run off the UI thread.
Independent kernel/resolver verification follows in the guest fixture; NM active
configuration alone is not proof of global DNS or an Internet connection.

Unit gates:valid DHCP/static/multi-address snapshots; malformed/truncated output;
escaped fields; interface/UUID mismatch; disconnected/activating/link-lost states;
DHCP without a usable address; wrong prefix/gateway/manual DNS/search domain;
inactive-profile no-op; temporary activation versus final mismatch; bounded
retry; successful saved write with failed live effect must restore only affected
profiles. Preserve unrelated routes and settings. Test failed restoration too.

## Stage2 — finish ordinary-user Ethernet/IPv4

Feature:an installed adapter gets an approved usable profile; discovery/link,
connect/disconnect,reconnect/autoconnect,DHCP/static address,mask,gateway and DNS
operate from the normal local desktop. Retain pending-child OK/parent OK commit,
Cancel,unchanged OK and reopening behavior. No sudo/UAC/terminal workflow.

Implementation:reuse hardware-bound installer policy and scoped service; finish
profile enrollment/provisioning and explicit connection operations without a
blanket privileged command interface. Installation sets dependencies and policy;
GUI clicks only invoke declared operations. Recover interrupted transactions.

Unit gates:adapter identity persists across interface renumbering/reboot; foreign
profiles/hardware substitutions/unsupported requests rejected; exact changed
fields; DHCP/static transitions; DNS override versus DHCP DNS; command failure,
stale profile,missing hardware,timeout and interrupted journal; actual-effect
readback and rollback; no unrelated profile mutation or duplicate request replay.

Guest scripts:extend the existing secondary-network fixture with a disposable
hardware-backed virtual Ethernet adapter and controlled DHCP/DNS endpoint.
Capture before-state and a protected cleanup receipt. Exercise through the real
active graphical account. Independently inspect `ip` addresses/routes and the
running resolver, query a controlled DNS name, and watch the unchanged primary
connection. Test link loss,renewal,reopen and reboot persistence. A root caller or
owned Xvfb cannot substitute for normal-account authorization.

## Stage3 — close ordinary-user wireless workflows

Feature:scan completion (implemented),connect using supported personal security,
wrong-key recovery,remember/automatic connection,reconnect after restart,
disconnect,forget,radio off/on,hidden SSID and adapter disappearance. Keep reveal
optional; protect secrets from arguments,logs,receipts and screenshots.

Scripts:reuse `guest_wifi_simulation.py`, `guest_wifi_backend_check.py`,
`check_wireless_refresh.py` and `check_wireless_ui.py`. Add ordinary-session
connection/recovery cases against the controlled hwsim AP, then physical radio
qualification. Real backend/root-fixture and normal-user UI evidence stay separate.

Unit gates:security/key/SSID validation; permissions; no profile/key overwrite;
volatile versus remembered profiles; bad-key failure and clean retry; cancellation
and teardown; saved UUID identity; forget confirmation default No; disappearance;
connection request versus confirmed state; no duplicate scan or secret exposure.

## Stage4 — visual,theme,input and delivery closure

Reuse shared controls. For each changed screen, compare its full window and
named control states at800×600 and1280×720 before a wider resolution smoke pass.
Stock/all13 presets/custom contrast; live and fresh windows; normal/focused/
disabled/pressed/open states; Tab/Shift+Tab,mnemonics,arrows,Enter,Escape,paste,
popup dismissal and no stranded input grabs. Check supported functional levels.

Reference matrix:

| Screen/control | Reference and conditions | Acceptance |
| --- | --- | --- |
| Network Configuration | Reviewed OSR2.5 IE4 `private/screenshots/network-native-reviewed-20261126/network-configuration.png` |366×460 frame,tabs,list,Properties,OK/Cancel. Match native focus/selection. |
| TCP/IP IP Address | `tcpip-measured-page-6.png` in the same folder |356×437; automatic/manual state,disabled fields,segmented address controls. |
| TCP/IP DNS | `tcpip-measured-page-3.png` |DNS enable/disable,host/domain/server/search lists,Add/Remove/order and pending state. |
| TCP/IP Gateway | `tcpip-measured-page-4.png` |Gateway entry/list/buttons,focus and disabled states. |
| Radios/IP digits | `private/reference-tools/network-radios-native-20261126` and source-bound `network-assets-provenance.json` |Native13px MS Sans Serif radio profile and16px System IP digits; no averaged fonts. |
| Classic and Plus variants | Prepared OSR2.5 classic and Plus95 VMs; reuse sealed matching captures,otherwise capture before expanding shared controls |Record actual component versions,depth,DPI,theme and state. Missing exact evidence remains not_tested. |
| Wireless extension | Approved existing Win95LX wireless layout; period Network controls supply its visual language |No original Win95 Wireless screen exists. XP-inspired behavior is not claimed as native Win95 or pixel-exact XP artwork. |
| Errors/recovery | Shared native-style message-box references plus consumer captures |Correct ownership,default button,Escape/focus return and actual recovery. |

Preserve originals and private art. Hash source/assets/reference inputs; no
resizing,tolerances or broad masks to hide defects. Use `tools/compare.py` for
full/region diffs and `tools/theme_consumer_audit.py` for coverage metadata.
Visual registration is not acceptance. RTM/OSR1 do not inherit OSR2.5 evidence.

## Reusable run order and completion evidence

1. Small unit/model red case,then fix and `tools/regression_suite.py --suite network`.
2. Frozen source/art inventory; one owned-display preflight before a large matrix.
3. Existing Network/TCPIP and wireless UI scripts; new per-feature input cases.
4. Actual local-account disposable-network effects and error/rollback/reboot cases.
5. Native/theme visual gate and measured performance; review discovered defects.
6. Full scoped regressions once after final changes; dependency/asset/source audit.
7. Update feature ledger and sprint report with passed/failed/not_tested; commit
   and push; then promote a reviewed build to the user's VM after reconciling the
   concurrently maintained browser payload. Main and host networking stay outside
   disposable fixture mutations.

Acceptance report must identify delivered controls/workflows,real effects and
caller identity; test counts/skips; exact comparison regions/differences;
source/reference hashes; cleanup/rollback receipts; repaint/operation/idle CPU
measurements; remaining unsupported capabilities and concrete blockers. No success
based only on stored JSON,package presence or synthetic command routing.

## Current execution

Stage1 implementation and first Stage2 setup tooling are built; see
`reports/NETWORK_CORE_FOUNDATION_2026-12-28.md`.581 host tests,55 initial targeted guest
tests,14 two-size recovery UI assertions and an unprivileged live-NM/kernel
readback pass;42 final runtime guest tests and an actual root dummy apply/restore
convergence test also pass. A protected hardware-bound Ethernet policy candidate is prepared,
not installed. The stopped clockQA VM was resumed and its missing stable identity
was provisioned through the explicitly UUID/hostname-fenced setup path.

These are foundation proofs, not ordinary-user DHCP/DNS change acceptance. Next
is the controlled secondary Ethernet/DHCP/DNS fixture,normal desktop service
integration and provisioning/reconnect workflows. Stage3 wireless real-user
recovery and Stage4 visual closure remain unaccepted.
