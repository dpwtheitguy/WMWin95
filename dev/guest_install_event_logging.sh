#!/bin/sh
# Setup-only permissions. Viewers receive read access, never root GUI privileges.
set -eu
/usr/lib/win95lx/require-guest
test "$(id -u)" = 0
getent group win95lx-logs >/dev/null || groupadd --system win95lx-logs
usermod -a -G win95lx-logs win95
install -d -o root -g win95lx-logs -m 2750 /var/log/win95lx
for name in events.jsonl events.jsonl.lock; do
    test ! -L "/var/log/win95lx/$name"
    touch "/var/log/win95lx/$name"
    chown root:win95lx-logs "/var/log/win95lx/$name"
    chmod 640 "/var/log/win95lx/$name"
done
# JsonlWriter rotates under its append lock: 8 MiB, five archives, no copytruncate.
# Do not add a second independent logrotate rule for the same files.
PYTHONPATH=/opt/win95lx/current/src python3 - <<'PY'
from win95lx.logging.events import event,emit_best_effort
if not emit_best_effort(event('Event logging configured.',source='System Diagnostics',channel='System',status=1,code='1000'),mirror_journal=True):
 raise SystemExit('Event logging could not be initialized.')
PY
python3 - <<'PY'
import json,pwd
from pathlib import Path
p=Path('/etc/win95lx/log-reader.json');p.write_text(json.dumps({'peer_uid':pwd.getpwnam('win95').pw_uid})+'\n');p.chmod(0o644)
PY
cat > /etc/systemd/system/win95lx-log-reader.service <<'UNIT'
[Unit]
Description=Win95LX fixed-source read-only log reader
After=systemd-logind.service
[Service]
Environment=PYTHONPATH=/opt/win95lx/current/src
ExecStart=/usr/bin/python3 -m win95lx.logging.service
RuntimeDirectory=win95lx-log-reader
RuntimeDirectoryMode=0755
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
RestrictAddressFamilies=AF_UNIX
ReadWritePaths=/run/win95lx-log-reader
MemoryMax=128M
TasksMax=32
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable win95lx-log-reader.service
systemctl restart win95lx-log-reader.service
systemctl is-active win95lx-log-reader.service
