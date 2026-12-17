# Network: ordinary desktop static IPv4 acceptance

Development release `8f80950494e2000e`, Windows-style Network and TCP/IP property sheets, actual LightDM desktop UID1001, QEMU USB mouse and keyboard,800×600. The scoped root service authorized the actual local graphical peer; no root/runuser request was substituted for an applet action. The guest-maintenance fixture created one temporary dummy adapter with no upstream, no default route, no DNS server, private route table49995 and autoconnect disabled. No new packages were required. Existing NetworkManager1.46.0-1ubuntu2.9 and python3-dbus1.3.2-5build3 are recorded in the earlier preflight; current immutable source/tool hashes are in `private/network-normal-desktop-20261216/guest-evidence/versions.json`.

## Actual effects and recovery

Seven independently read back checkpoints pass:

| Workflow | Saved profile and actual interface |
|---|---|
| Edit .1→.2; child OK and parent OK |192.0.2.2/30|
| Reopen .2; restore .1 through the UI |192.0.2.1/30|
| Pending .2; child OK then parent Cancel |192.0.2.1/30|
| Noncontiguous subnet mask; error; Escape/Cancel |192.0.2.1/30|
| Stop test service before parent Apply |192.0.2.1/30, native failure dialog|
| Restart service; cancel/reopen; apply .2 |192.0.2.2/30|
| Restore .1 through the UI |192.0.2.1/30|

Reopening independently displayed the persisted address. Failed Apply preserved pending .2 in the dialog while authoritative state remained .1. Invalid-mask and transport errors used the shared Windows-style message box; Escape dismissed without a stranded grab. The unrelated primary profile stayed read-only, with keyboard-accessible capability reasons. Parent OK is this native sheet's commit action; it has no separate Apply button.

An independent watcher recorded122 passing primary-state samples covering addresses, routes/rules, resolver settings, hostname and profile UUID inventory. Each readback also checks primary equality. Cleanup removed the exact owned UUID/dummy, authorization policy, temporary service and socket; no recovery journal remains. `cleanup.json` confirms primary baseline equality and all removals. Dormant Wireless configuration was untouched. The current test VM is back to its read-only Network service-absent state, not left with a test adapter.

## Repeatable validation and limits

`dev/guest_network_secondary_qa.py` provides explicit prepare/watch/verify/cleanup stages for a recognized guest only. It refuses existing foreign service/policy artifacts, records expected hashes before partial setup, preserves recovery journals, and never repairs/modifies the primary connection automatically. Ten mock-only cleanup tests cover foreign artifacts, symlinks, interrupted creation, owned cleanup and installer template identity. The actual executed private fixture hash is8d73d2aa6e89eafd269c9bda9f1d3f66af6aa84f873ae648fef2d02c67b18dc0; the public tool differs only in its descriptive docstring.

Evidence index: `private/network-normal-desktop-20261216/acceptance.json`, seven `*-readback.json` receipts, screenshots, protected guest evidence export and122 watcher samples. Captures include `reopened-address-2.png`, `invalid-mask-error.png`, `transport-failure.png`, `failure-pending-retained.png`, and `primary-policy-reason.png`.

This accepts ordinary-desktop dummy static IPv4 edit/cancel/persistence/failure recovery only. It does not accept physical Ethernet, DHCP, DNS, wireless, profile creation/removal, sharing, WINS, complete Network parity or full-window pixel identity. Existing classic/IE4/Plus native sheets remain the separate visual reference; RTM/OSR1 remain not_tested. No new runtime build or performance improvement is claimed by this validation-only increment.
