#!/bin/sh
# Installs only in the authorized development guest, never on the host.
set -eu
/usr/lib/win95lx/require-guest
test "$(id -u)" = 0
test -f /etc/win95lx/guest-id
root=/opt/win95lx/current
test "$(stat -c %U "$root/src/win95lx/control_panel/package_service.py")" = root
test "$(stat -c %a "$root/src/win95lx/control_panel/package_service.py")" = 644
install -d -m 755 /etc/win95lx
install -m 644 "$root/assets/addremove-programmes.json" /etc/win95lx/packages.json
python3 - <<'PY'
import json,pwd
from pathlib import Path
p=Path('/etc/win95lx/packages.json');data=json.loads(p.read_text())
data['peer_uid']=pwd.getpwnam('win95').pw_uid
assert data['peer_uid']>=1000
p.write_text(json.dumps(data,indent=2)+'\n')
PY
PYTHONPATH="$root/src" /usr/bin/python3 -c 'from win95lx.control_panel.package_service import registry, protected_json; registry(protected_json("/etc/win95lx/packages.json"))'
install -d -m 700 /var/lib/win95lx/packages
install -d -m 700 /var/lib/win95lx/packages/local
cat > /etc/systemd/system/win95lx-packages.service <<'UNIT'
[Unit]
Description=Win95LX registered program installer
After=systemd-logind.service network.target
[Service]
Type=simple
Environment=PYTHONPATH=/opt/win95lx/current/src
ExecStart=/usr/bin/python3 -m win95lx.control_panel.package_service
RuntimeDirectory=win95lx-packages
RuntimeDirectoryMode=0755
UMask=0022
KillMode=process
TimeoutStopSec=620
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable win95lx-packages.service
systemctl restart win95lx-packages.service
systemctl is-active win95lx-packages.service
