# Network 1.0 practical completion scope

User direction,28 December2026: finish IPv4,Ethernet and wireless; obsolete
Novell NetWare,VINES and comparable protocol parity are not release requirements.
Keep the period appearance while making these everyday workflows actually work.

## Required acceptance

- Ethernet: discover adapters and link state; establish a usable connection,
  disconnect/reconnect and automatic reconnection. Normal installed adapters must
  have a usable configuration path rather than remaining QA-only/read-only.
- IPv4: DHCP and static address/subnet mask,gateway,DNS and search domains.
  Verify real address,route and resolver effects, not only stored profiles.
- Wireless: scan,select,connect with supported personal security,key reveal,
  remember/autoconnect,reconnect,disconnect,forget and radio-off recovery.
  Failed keys,removed adapters and unavailable services must recover cleanly.
- Ordinary desktop operation: no terminal,sudo or elevation prompt. Installer
  policy/helper integration and actual local-user effects must be tested together.
- Lifecycle and UI: pending edits,OK/Cancel,persistence after reopening/reboot,
  failed-apply recovery,keyboard/pointer input,themes and responsive feedback.
  Unsupported features need clear disabled reasons; they must not look functional.

Sharing,obsolete protocol clients,WINS/NetBIOS binding parity and complete
historical Network component installation do not block this practical release.
IPv6 and further security/VPN/certificate workflows need separate scope and
acceptance. Supported Wi-Fi security must be stated truthfully; unsupported
modes are not silently accepted as working wireless.

## Evidence baseline and remaining work

Passed evidence is narrower than the whole scope:

- `reports/NETWORK_NORMAL_DESKTOP_2026-12-16.md`:ordinary-user dummy-adapter static
  IPv4 edit,Cancel,persistence and failure recovery; no primary DHCP/DNS acceptance.
- `reports/NETWORK_WIFI_SIM_PLUS_2026-12-27.md`:real simulated-radio WPA2/DHCP/
  disconnect/reconnect under a privileged fixture; not ordinary-user acceptance.
- `reports/WIRELESS_REFRESH_2026-12-28.md`:completed-scan behavior,UI/theme/recovery
  checks and a real hwsim scan; normal desktop authorization remains unaccepted.

Next acceptance work:finish the installed ordinary-user Ethernet/IPv4 path,
including DHCP,static gateway/DNS,real readback and failed-change recovery. Then
close ordinary-user wireless connect/bad-key/reconnect/remember/forget testing.
Physical adapters remain a separate hardware qualification gate; the VM can
and should establish the software workflows first. Do not call the applet done
from fixture routing or package presence alone.
