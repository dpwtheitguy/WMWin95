# Wireless Refresh: scan completion and recovery

Delivered scope: responsive Refresh in the modern Wireless tab. This is an
isolated candidate; the main/browser-controlled VM is unchanged. Whole Network
applet, normal-session policy and physical wireless acceptance remain incomplete.

## Corrected behavior

Refresh previously requested a scan and immediately displayed cached AP results.
It now waits in the existing worker for each requested radio's LastScan to
advance, then reads results once. NetworkManager documents LastScan as the last
finished scan timestamp, not request acknowledgement; see its
[Wireless D-Bus API](https://networkmanager.dev/docs/api/latest/gdbus-org.freedesktop.NetworkManager.Device.Wireless.html).

The wait polls only while that user request is outstanding, at200ms intervals,
with a15-second scan-wait budget inside the existing45-second operation deadline.
No idle scanner, recurring GTK timer, new daemon or package installation is added.
The snapshot's redundant second read was removed.

The sheet shows “Searching for wireless networks…”, disables overlapping wireless
actions, and leaves tab navigation/close responsive. Refresh/F5 repeat does not
queue scans. Success reports the visible adapter's network count. Empty results,
software radio off, hardware block, no adapter and timeout each have distinct
status text. Timeout retains previous results and permits retry. Saved-list
Refresh reloads profiles without requesting a radio scan.

Selection uses radio/SSID/security identity or saved UUID across reordering;
row focus follows the retained item. Closing cancels the applet's wait and closes
its private client; it does not cancel a scan NetworkManager already accepted.
An in-flight D-Bus call remains bounded by its existing call/operation timeout.

## Passed

- 525 combined host unit/regressions,0 failures/errors;one optional GTK/Pycairo
  module skipped on the host. New scan tests cover delayed completion, exactly
  one request, read-only snapshots, cancellation, shorter deadlines, timeout,
  retry, missing/removed adapters, software/hardware block, permission denial and
  waiting for all requested radios.
- 45 targeted guest tests pass. These overlap host coverage, not an additional
  unique test total.
- 100 final XTest/theme assertions:50 at800×600 and50 at1280×720. Actual pointer
  and F5/Alt+R input verify pending/disabled state, no queued duplicates, UI
  heartbeat, switching tabs during search, retained selection, timeout/retry,
  empty/off/blocked/missing states, saved refresh and close cancellation.
- 60 of those assertions sample real root-framebuffer ButtonFace/Window pixels
  across stock,all13 shipped presets and a custom contrast vector at both sizes.
  Full per-theme and searching/completed/error screenshots are preserved; this
  does not accept all text/native geometry or every applet theme region.
- Existing wireless regression:44 additional XTest assertions pass, covering tray
  options/default-off/persistence/Cancel, saved connection/automatic/radio routes,
  key reveal/hide and tab recovery. No real credentials/settings are used.
- Real NetworkManager/hwsim scan completed in10.031s, advanced LastScan and found
  the fixture AP. The guarded root-maintenance caller scanned only w95sta0 backed
  by mac80211_hwsim. This is neither ordinary desktop authorization nor a physical
  radio/connectivity acceptance claim.
- The new completion-order regression fails on sealed older source: AP results
  were read at tick0 instead of after completion at tick2. It passes on candidate.
- GTK reuse/new-color and theme-registration guards pass. No new controls, local
  RGB overrides, private artwork or dependencies were introduced.

## Discovery pass

Cached AP rows could leave Connect available while software radio was off or
hardware blocked. Connect/Hidden/Disconnect now require an enabled, unblocked
adapter; the off-state fixture retains cached rows and verifies Connect is disabled.
No-adapter text no longer exposes VM implementation instructions. Singular counts
are corrected. The rest of the Network capability backlog remains explicit.

## Dependency and acceptance limits

LastScan requires NetworkManager1.12+. The installed versions remain
network-manager1.46.0-1ubuntu2.9,python3-dbus1.3.2-5build3,python3-gi3.48.2-1,
amd64; the existing dependency manifest now records the API requirement. No APT
transaction was necessary. Applet clicks do not install anything.

No original Windows95 Wireless tab exists to accept pixel-for-pixel. This remains
the approved modern extension in period controls. Classic/IE4/Plus native release
acceptance is not inherited from these Linux-only checks. Physical scan latency,
normal-account scan permissions, enterprise/certificates and wider connectivity
workflows remain unaccepted. A15-second wait may time out on slower radios;
physical testing must qualify that policy before hardware release.

## Evidence

Private root:`private/wireless-refresh-20261228/`.

- `all-v2/result.json`:host hashes/tests/timing.
- `evidence/wireless-refresh-20261228-v2`:two-size final GUI matrix, progress,
  root captures and supervisor input hashes.
- `evidence/wireless-refresh-20261228-identities`:complete frozen source/art/actor
  inventories. Frozen runtime:`/opt/win95lx/qa/wireless-refresh-20261228-v2`.
- `evidence/wireless-refresh-20261228-regression`:existing44-check GUI matrix.
- `../clock-vm-20261220/wireless-refresh-guest-units.log`:45 guest tests.
- `../clock-vm-20261220/wireless-refresh-red-baseline.log`:old-source failure.
- `../clock-vm-20261220/wireless-refresh-real-scan.log`:real scan measurement.
- `../clock-vm-20261220/wireless-refresh-versions.log`:installed versions.

Each GUI job uses an owned non-admin Xvfb, private HOME/runtime/bus and bounded
service in the guarded isolated KVM guest. Tests never operate the user's desktop
or host networking. Synthetic failures and network data are kept separate from
the real privileged scan evidence.
