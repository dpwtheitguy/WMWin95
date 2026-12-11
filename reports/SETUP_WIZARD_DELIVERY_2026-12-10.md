# Local DEB Setup — working guest delivery, 10 December 2026

## Delivered behavior

Double-clicking a DEB in the desktop or Explorer opens a classic-styled wizard.
Add/Remove Programs → Install… → From a package file… uses the same wizard and
shared native file dialog. Package information is inspected off the UI thread.
Next prepares a real dependency plan; Install is unavailable without the reviewed
service token. Back invalidates the token. Normal nonadmin guest UI invokes the
scoped root package service without a terminal, sudo or elevation prompt.

An installed package is detected before Welcome completes. The maintenance page
offers Remove (selected initially) and Reinstall. Removal uses the existing
reviewed removal engine; reinstall uses an explicit fixed APT option. Advanced
exposes the typed reinstall setting and package implementation context. Arbitrary
command strings are not accepted as package-manager arguments.

The wizard uses original setup artwork extracted from SETUPX.DLL ICON9 and shared
bitmap text, command buttons, radio/checkbox artwork and scrollbars. Its backdrop
now fades bright blue to black, with a white italic serif title and black shadow.
The32px icon is original; the taskbar16px icon is a documented nearest-neighbor
reduction, not a claimed original16px resource.

## Real guest evidence

- Desktop DEB double-click opened Setup: `private/setup-wizard-qa/guest-open.png`.
- Actual install review/result: `guest-ready.png`, `guest-result.png` in that folder.
- Add/Remove package-file entry and wizard: `guest-program-source.png`,
  `guest-addremove-file-open.png`.
- Installed detection and choices: `guest-maintenance-options.png`.
- Real reinstall review: `guest-reinstall-ready.png`; corrected result:
  `retry-reinstall-result.png`.
- Maintenance removal review/result: `guest-maintenance-remove-review2.png`,
  `guest-maintenance-remove-result.png`.

The test package is Ubuntu hello2.10-3build1, sha256
`e68cf4365b7aa9c4e2af4af6eee1710d6f967059b7b4af62786e8870d7366333`.
It installed from Add/Remove's package-file path at21:19:22 guest time and
reinstalled at21:22:30. Dpkg recorded a same-version upgrade followed by unpack
and configure, confirming actual reinstall work. `/usr/bin/hello` printed
`Hello, world!`. Subsequent maintenance removal succeeded. Setup's OCSF6002
queued/download/install/success events and successful removal event were verified.

Private machine-readable guest evidence is under
`/home/developer/event-viewer-candidate/evidence/`: `setup-live-verification.json`,
`reinstall-verification.json`, `maintenance-remove.json`.
The actual operation was initiated by win95 UID1001's graphical session. Root
maintenance commands only inspected results and deployed reviewed code.

## Tests and defect discovery

103 relevant unit/regression tests:27 DEB/icon/resolver/staging,7 navigation,
19 local transaction,23 registered package service,27 Add/Remove model/registration.
Two-size XTest UI checks at800×600 and1280×1024 exercise physical Next/Back,
keyboard Install/Finish, no unconfirmed installation, plan invalidation, Cancel,
failure completion, Escape, installed maintenance, Advanced and owner restoration.
The existing Add/Remove transaction harness passes13 scenarios, retaining its
explicit zero-real-package-change fixture scope. Reports live under
`private/setup-wizard-qa/`.

Genuine defects found and corrected:

1. APT `--no-upgrade` caused `--reinstall` to skip an installed target while
   returning success. Removed that conflicting flag only for reviewed reinstall
   plans; added argv regression and verified dpkg's actual reinstall records.
2. Closing Setup could focus the shell over its Add/Remove owner. Added explicit
   owner restoration and backdrop teardown checks.
3. Cancellation while the status request was in flight could be ignored. Queue
   the intent until the service reply, without interrupting database updates.
4. Long dynamic titles could draw through the caption buttons. Clip caption and
   heading text; dependency/program descriptions wrap and scroll.
5. The first backdrop faded dark-to-light. The user's screenshot establishes the
   requested bright-blue-to-black direction; corrected presentation and title.

## Limits — not full native pixel acceptance

This is a working local installer, not acceptance of every package or the entire
Add/Remove applet. Version-changing upgrades, downgrades and core desktop changes
remain explicitly unsupported. Removal plans that affect other packages are
rejected. A failed database update enters recovery-required state; no atomic
rollback is promised. Generic local packages' desktop entries remain their
publishers' artwork/UI, not automatically converted Win95LX apps.

Exact classic/IE4/Plus original-installer geometry and full-state pixel comparison
are still outstanding. The wizard dimensions503×362 and backdrop typography are
chosen prototype geometry, not measured original HWND acceptance. The provided
Mastodon screenshot is a modern style reference, not a Windows95 release oracle.
No RTM/OSR1 evidence is inherited. No speed improvement is claimed; real
transaction timestamps are retained for subsequent measurements.

## Installer-style research

Primary source examples and implementation references:

- Gigabyte GN-WLBZ201 manual, chapter2, pages6–10: a complete InstallShield driver
  setup sequence. This is a2002-era classic example, not proof of Win95RTM layout:
  https://download1.gigabyte.com/Files/Manual/comm_manual_gn-wlbz201_e.pdf
- MICROS RES3.1 Setup Instructions, Running Server Setup section: welcome,
  licensing/configuration and setup workflows, published2002:
  https://docs.oracle.com/cd/E73152_01/docs/res-31-ig.pdf
- I-O DATA PCET/TX manual Windows95 section: original vendor installation dialogs:
  https://contents.iodata.jp/lib/manual/pdf/13652_1_844_pcet_tx-13386-02.pdf
- InstallShield vendor SetColor documents gradient background support (BK_BLUE);
  SetTitle documents configurable title styling. Current documentation confirms
  the mechanism; it does not establish exact1995 defaults:
  https://docs.revenera.com/installshield29helplib/LangRef/LangrefSetColor.htm
  https://docs.revenera.com/installshield27helplib/LangRef/LangrefSetTitle.htm

User screenshot RGB samples at right edge, y12/100/300/500/700/850:
(0,0,254)/(1,0,228)/(4,0,170)/(6,0,112)/(2,0,49)/(0,0,13).
These establish the gradient direction and approximate endpoints, not exact
cross-resolution equality or native installer pixel acceptance.

Taskbar Properties is queued separately: right-click entry, Taskbar Options and
Start Menu Programs tabs, with the user's two original screenshots as references.

Final delivery release:`c95a5b5ad6631eb0`. Source changes after the real transaction
checks are caption clipping, nonblocking plan discard, a bounded completed-job
cache and parent restoration; the transaction command correction is unchanged.
Final fixture reports:`private/setup-wizard-qa/final-93/report.json` and
`final-94/report.json` (10 scenarios each). The full unrelated make check-ui matrix
was not rerun; affected Setup and Add/Remove regressions were run explicitly.
