# Simulated Wi-Fi and Plus color increment

Virtual adapter w95sta0 and an unmanaged simulated AP w95ap0 now run in the
isolated win95lx-clockqa KVM. mac80211_hwsim is the real kernel wireless stack;
NetworkManager, wpa_supplicant, hostapd and DHCP handle the connection. No physical
RF is involved. This is not a fake GUI list. Fixture SSID is Win95LX Test WiFi;
its public test key is win95lx-fixture-key. Services/module are current-boot QA
fixtures, not installed startup services or production runtime dependencies.

Passed: actual scan, WPA2 activation, DHCP192.0.2.28/24, user-restricted saved
profile, disconnect after asynchronous readback, saved reconnect and unchanged
existing default routes/resolver file:8 backend checks. Caller was privileged
maintenance with an explicit win95 fixture owner; this does not establish the
ordinary non-admin desktop's authorization. No arbitrary policy was relaxed.
DHCP advertises no default gateway or DNS. The original ens2 uplink remains.
Owned cleanup and rebuild also passed; fixture is left available after rebuild.

Early failures preserved: isolated-namespace attempt and renamed station startup
produced empty NM scan results. Direct iw scan showed the AP; reattaching the
supplicant fixed NM visibility. The reproducible script now creates the AP in
the guest namespace, unmanaged/bound only to its simulated interface, and waits
for scan readiness. First rebuild hit a startup race; retry policy and early
ownership journal fixed it. First backend disconnect assertion read too early;
the actor now awaits actual asynchronous state. These are not counted as passes.

Plus: Wireless page's modern frame/body now use semantic painters. Child key and
Options dialogs inherit shared SystemDialog instead of per-app CSS. Shared
button/check/entry styling covers role surfaces and disables inherited transitions
that caused the first live entry color mismatch. Original Network/TCPIP captured
frames are not thereby accepted and remain separate theme-migration work.

Passed in final frozen source:44 owned XTest wireless input checks at800/1280;
all13 shipped color presets plus a contrasting custom vector, at both sizes:
28 scheme/size cases,196 exact named role-color samples plus live/fresh pending
SSID/key retention. This is semantic expected-color comparison, not native
Windows pixel parity, all states, full fonts/metrics, popup or scrollbar coverage.
The first color candidate failed; its receipts are retained.

Evidence: private/clock-vm-20261220/wifi-simulation-*.log;
network-wireless-colors-v2.log and network-wireless-plus-input-v2.log. Actual
color captures are in isolated /var/tmp/win95lx-network-wireless-colors-v2 and
exported network-wireless-plus-colors-v2.tgz. Unit receipts and control audit are
under private/network-wireless-plus-20261227/.377 combined regressions pass.
Dependency versions/resolver/install logs recorded; no existing dnsmasq upgrade.
No main VM/browser deployment or physical-device/performance acceptance claimed.

Reference: Linux kernel mac80211_hwsim documentation describes the simulated
AP/station approach: https://docs.kernel.org/5.19/networking/mac80211_hwsim/mac80211_hwsim.html.
