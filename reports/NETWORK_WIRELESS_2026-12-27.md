# Network Wireless functional increment

User direction: functionality and Windows user experience first; pixel polish
later. Wireless borrows XP's available-network/key-entry/saved-network flow,
rendered as an extension of the Win95 Network property sheet. It is not claimed
to be an original Win95 tab or an exact reproduction of XP artwork.

## Implemented candidate

- Available network list with signal, security and connected state; duplicate
  access points collapse by radio/SSID/security. Scroll, keyboard End/Home and
  paging keep entries reachable. Saved network list is separate.
- Connect with open, WPA/WPA2 Personal or WPA3 Personal; hidden SSID entry, masked
  key with mnemonic Show option, Remember and automatic-connect choices.
  Nonremembered requests use NM volatile profiles. New profiles are user-restricted,
  not overwrites of existing system profiles. Activation request is not labelled
  connected; Refresh observes actual AP state.
- Saved activation, Disconnect, radio On/Off, confirmed Forget (No default),
  automatic-connection toggle and adapter selection in Options.
- Optional network-settings taskbar icon, off by default, atomic private per-user
  persistence. Cancel in Options does not change it. This is a launcher, not an
  invented live Internet-connectivity indicator.
- Original TCP/IP pending/parent-OK/Cancel path retained. Wireless connection and
  tray commands act immediately, as labelled; cancelling the parent is not an
  implicit disconnect or undo of an explicit Connect command.

D-Bus operations run in workers, require already-granted NM permissions and own
short-lived connections. No sudo/UI elevation, shell evaluation, secret argv or
secret logging. No polling/scanning in paint or idle background discovery.
Reads are bounded by device/AP/profile limits and a45-second per-operation budget.
RequestScan is asynchronous; a later Refresh observes its results. Backend errors
are sanitized. The client does not install packages or services on a click.

## Passed

-170 Network model/service/UI-preference regressions,361 combined suite tests,
 0 failures/errors/skips. Includes own/system authorization, auth-denial without
 mutation, disappeared objects, security/SSID/key validation, profile restrictions,
 volatile persistence, strongest/active AP selection, secret repr exclusion and
 tray default/private-mode/readback.
- Final V4 frozen source/art, owned nonadmin X11 GUI fixture:22 checks at800×600
 and22 at1280×720. Real XTest covers tab/list key navigation, saved/radio/disconnect
 command routing, reveal/hide mnemonics, service failure, no-adapter explanation,
 tray enable/persistence/Cancel, stable selection after scan reorder and input ownership. Fake radio backend proves
 UI routing and fixture readback only, not physical networking or NM mutations.
- Actual unprivileged NM snapshot(scan=False):0 devices,0 APs,0 saved Wi-Fi
 profiles. No scan or network mutation. Package versions recorded in dependency
 manifest and private/clock-vm-20261220/network-wireless-v3-final.log.
- Theme consumer audit covers39/39 GUI modules. Registration is metadata only;
 the new dialog uses live semantic roles, but no all-theme/native-pixel claim.

Evidence: private/network-wireless-20261227/units-v4 and all-v4 receipts; UI V1
export under ui-v1; final V4 raw receipts/screenshots in isolated guest
/var/tmp/win95lx-network-wireless-v4. V1/V2/V3 results are earlier-source evidence,
not substituted for V4. Failed dependency-list invocation used a nonexistent
profile(runtime); corrected to the declared network profile. No packages were
installed, and no dependency-resolution transaction was needed.

## Not complete / next work

Actual Wi-Fi scan, connection, failed-password recovery, saved-key retention,
disconnect/forget and hardware-switch behavior need an exposed wireless adapter;
the VM currently has none. No such real-effects acceptance is claimed.

Unfinished software: enterprise EAP/certificate onboarding, WEP/OWE, detailed
saved-profile/key editing, scan-completion
notification, richer connection/IP properties and captive-portal routes. Wired
primary-profile provisioning, DHCP/DNS qualification, identity/sharing/access
pages and other original Network workflows remain open. Multi-adapter Options
is implemented but has not had physical multi-radio acceptance.

Startup/idle/operation performance is not accepted by test runtime. Fixture
cases took about7.5seconds including deliberate input waits; that is not click
latency. Whole Network 1to1 functionality and applet completion are not claimed.
Main VM/browser release and active connections were not changed.

API reference used: NetworkManager official manager and Wireless D-Bus docs,
https://networkmanager.dev/docs/api/latest/gdbus-org.freedesktop.NetworkManager.html
and https://networkmanager.pages.freedesktop.org/NetworkManager/NetworkManager/gdbus-org.freedesktop.NetworkManager.Device.Wireless.html.
