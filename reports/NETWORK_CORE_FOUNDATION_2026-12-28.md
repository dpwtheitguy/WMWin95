# Network 1.0: plan and first implementation

Plan:`docs/NETWORK_1_0_IMPLEMENTATION_PLAN.md`. Practical scope remains IPv4,
Ethernet and supported personal Wi-Fi. This increment builds Stage1 and begins
the setup portion of Stage2; it does not complete Network1.0 or deploy to main.

## Built

- Shared typed active-device readback, separate from saved profiles: adapter/type,
  connection UUID,state,carrier,IPv4 addresses/prefix,gateway,DNS and domains.
  The bounded `nmcli device show` query requests no secrets and never mutates.
- Scoped service verifies live effects after active-profile edits. Saved-profile
  success alone is insufficient. Inactive-profile edits stay saved-only.
  Pending activation/address/DNS convergence waits are bounded by10seconds and the existing overall
  operation deadline. Wrong identities/link loss fail promptly; persistent effect mismatches fail at the bounded deadline.
- Failed post-write verification restores affected profiles and verifies their
  live baseline too. A restoration not established by live readback keeps the
  recovery journal and blocks a new transaction. The native error retains the
  pending edit and includes the specific safe runtime mismatch reason.
- Read-only evidence collector records NM state,independent kernel addresses/
  routes and resolver inputs. A kernel mismatch cannot pass; failed runtime
  checks still produce a protected diagnostic receipt. This does not establish
  a DHCP server lease transaction,DNS query success or Internet connectivity.
- Setup-time policy builder prepares a separate0600 candidate for explicitly
  selected existing wired/wireless profiles, bound to hardware identity and target
  UID. Unknown/duplicate/unbound/nonhardware selections fail. It cannot overwrite
  an existing candidate or write the live policy path; it installs no service and
  does not create/activate/change a connection.
- Network service installation now checks the new runtime module is root-owned
  alongside the existing service modules. Kernel readback tooling is recorded in
  the dependency inventory; existing resolver inspection is optional and must not
  replace or start a different resolver.

## Passed

- 581 combined host unit/regressions,0 failures/errors;one optional GTK/Pycairo
 module skipped on the host. New runtime/collector/policy/identity cases cover
 stale identities,carrier loss,usable DHCP results,wrong static prefix,address
 clearing,gateway/DNS/search mismatch,manual DNS removal,extra addresses,
 inactive/unchanged profiles,rollback/journal retention,bounded retry,no secret
 query,argument rejection,independent kernel mismatches and failed receipts.
- 55 targeted guest tests passed on v4; all42 runtime cases,including the final convergence regression,pass on v6. These overlap
 host checks; do not sum them as unique tests.
- 14 actual XTest assertions across800×600 and1280×720: saved-success/live-failure
 fixture opens a native-style error,restores and verifies baseline,keeps pending
 edits,releases grabs/returns focus,and commits on a successful retry. The pending
 state is fixture setup; OK/Escape/retry are real input. No real writes/policy
 authorization are accepted by these synthetic GUI cases.
- Unprivileged developer UID1000 readback on the real QA Ethernet adapter matched
 NM's active IPv4 to the kernel in0.037s. Routes and running resolver inputs were
 recorded independently. This is an SSH/read-only caller, not an ordinary local
 graphical-session apply/rollback proof.
- A real hardware-bound candidate for the existing QA Ethernet profile validates
 through `load_policy`, remains0600 and survives a refused overwrite unchanged.
 The live service policy is absent; the candidate was not installed.
- GTK/control reuse,new-color,consumer-registration and dependency-list checks pass.
 No new GUI primitive,local RGB override or native artwork was introduced.

## Setup issue found and corrected

The existing visible clockQA guest was stopped; it was resumed from its current
persistent disk without restoring an older checkpoint. It had no stable guest
marker, so the policy setup tool correctly refused it. A new development-only
bootstrap requires root,QEMU/KVM,exact expected DMI UUID and hostname,plus a valid
machine identity. Wrong target environments fail before marker creation. The
existing identity installer then installed the usual protected marker/guard.
No production runtime check was bypassed, no hostname changed and no network
service or live policy was installed. The identity setup persists in this QA VM.

An early guest unit export omitted the collector's `dev` namespace. Its three
import failures remain diagnostic; the final job includes the correct package
and explicit source path. Final guest tests and two-size UI checks pass.

## Visual references and remaining gates

The plan names the reviewed original OSR2.5/IE4 Network and TCP/IP IP/DNS/Gateway
captures,original radio state matrix and System IP-digit font,then the prepared
classic/Plus variants. These sources stay separate from Win95LX regression
captures. No original Win95 Wireless tab or RTM/OSR1 acceptance is invented.
This backend increment changes no control geometry; the new failure consumer is
captured but does not establish whole-window native pixel identity. Stage4 still
owns full visual/theme/input and functional-level closure.

Next:controlled secondary Ethernet/DHCP/DNS fixture and ordinary graphical-user
service integration,profile provisioning,connection/link/reconnect behavior,
actual change readback,recovery and reboot persistence. Then finish normal-user
wireless connection/key/remember/forget recovery. The primary QA connection,
main/browser VM and host network configuration were not edited in this increment.

## Evidence

Private root:`private/network-core-20261228/`.

- `all-final-v2/result.json`:581 passing host cases,one skipped module and hashes.
- `evidence/network-core-20261228-evidence/readonly/result.json`:real unprivileged
  active-NM/kernel/resolver receipt,0.037s.
- `evidence/network-core-20261228-ui-final`:two-size recovery/error/retry captures.
- `evidence/network-core-20261228-evidence`:full source/art and actor identities;
  prepared policy remains private evidence, not a repository configuration.
- `../clock-vm-20261220/network-core-final-qa.log`:55 final guest tests.
- `../clock-vm-20261220/network-core-policy-prepared.log` and
  `network-core-policy-no-overwrite.log`:guarded setup/candidate receipts.
- `../clock-vm-20261220/network-core-versions.log`:installed packages.

Final backend runtime:`/opt/win95lx/qa/network-core-20261228-v6`; earlier UI/read-only captures use v4,whose geometry is unchanged. Owned non-admin Xvfb
jobs use private HOME/runtime/DBus and bounded service lifetimes. No test-input
injection into the user's desktop is used. No new APT transaction was needed.
Existing installed versions:NetworkManager1.46.0-1ubuntu2.9,iproute2
6.1.0-1ubuntu6.4,systemd-resolved255.4-1ubuntu8.18,amd64.

Runtime field selection and escaping follow the official
[nmcli documentation](https://networkmanager.dev/docs/api/latest/nmcli.html).
Native UI geometry remains governed by the independent Windows captures.

## Real-effect follow-up: passed after defect discovery

The first actual owned-dummy test failed:NetworkManager reported connected while
its active address still reflected the previous configuration. Restore could
also temporarily expose no address. Saved-profile state had already converged.
The verifier now retries address/gateway/DNS convergence within its existing
10-second bound; identity/link failures remain immediate. The new regression
covers missing address,old address,then correct address without assuming timing.
Failed run receipts are preserved as `network-core-live-effect{,-v2,-v3}.log`
in the private clock QA directory; each removed the exact owned fixture and
confirmed the primary connection unchanged.

Passed:final actual root backend apply,address/DNS NM+kernel readback,nonadmin
missing-policy denial,baseline restore and live verification;owned profile and
device removed,primary state unchanged. Evidence:
`private/network-core-20261228/evidence/network-core-20261228-live-effect-v4/report.json`.
This maintenance-root dummy proof is not ordinary-user Ethernet or DHCP/DNS
acceptance. No production policy was installed. Final host result:581 passed,
one optional UI module skipped,zero failures/errors;Networking240/240.
`guest-runtime-final.log`:42 final guest runtime cases pass.
