# Event Viewer and local Setup progress — 10 December 2026

## Delivered guest prototype

Release `70019b7e861fcd8b` is active. `eventvwr.exe` opened from the real Start →
Run route. The read-only log broker is active. Raw guest evidence:
`private/event-viewer-qa/delivered-20261210.png`. This shows two actual setup
records. System journal and authentication source behavior was exercised in the
preceding prototype; those captures remain private. No Windows 2000 pixel-perfect
claim is made. Native reference comparison, full-history paging and broader
application instrumentation remain incomplete.

The viewer now recovers when an adapter raises instead of leaving its refresh
latch set forever. Fixture checks at 800×600 and 1280×1024 cover forty records,
literal search, sorting, unavailable-source rejection, scrollable Event Properties,
read failure and successful retry. Evidence: `private/event-viewer-qa/retry-800/`
and `retry-1280/`. Both report a 740×440 window. Tests:20 event/route,11 source,
23 package-service tests passed. No performance improvement measurement claimed.

## Setup groundwork, incomplete

`deb_package.py` inspects a bounded private snapshot and returns actual package
metadata, size and SHA256. It rejects empty/oversized inputs, symlinks, special
files and malformed metadata; subprocess arguments are literal, with a timeout.
This temporary inspection copy is not an installation authority ticket. Root-owned
staging, resolver planning and immutable reviewed transaction data are still needed.

`setup_wizard.py` separates navigation from rendering and package effects. Merely
opening a file cannot install anything. Back invalidates the reviewed plan;
installation requires a service-issued token; repeated start is rejected. Cancel
waits for service acknowledgement and becomes unavailable after database changes
start. Fourteen inspection/navigation unit tests pass. These tests establish
models only, not an actual installer UI or working local-DEB installation.

No new wizard controls were propagated before original reference measurements.
The blue wizard screens, Explorer association and real local installation remain
next work. See `ADDREMOVE_NEXT_STEPS_2026-12-10.md` for the acceptance contract.

## User's package fixture

Downloaded through the guest's configured Ubuntu noble-updates source:
`vim-tiny`, `2:9.1.0016-1ubuntu7.20`, amd64, approximately806kB.
Placed at `/home/win95/Desktop/Vim-Tiny.deb`, owned by win95, mode0644.
SHA256:`c34fc5f03822e36ac2812d8d59eeb20aaeb5b018491b049f5d94285991c36cb2`.
This is a real package, not a fake extension or test archive. It has not been
installed by this work. Its terminal interface will not become a graphical
Windows app simply by installing it. The local-DEB double-click association is
not delivered yet. Installer dependency inventory records dpkg/python3 inspection.

## DEB icon association follow-up

Release `3d1aeb328e8c69cc` adds a case-insensitive `.deb` icon association through
Shell.drive_file_icon, shared by desktop and Explorer. It reuses the inspected
original `cpl-addremove` artwork already staged at32 and16pixels; no new runtime
asset or package is needed. Three association regressions pass, including mixed
case/literal filenames and unchanged document associations. Raw desktop evidence:
`private/event-viewer-qa/deb-icon-desktop.png`. The fixture visibly uses the setup
artwork. This is a Win95LX extension, not a claim that Windows95 recognized DEBs.
The file-open installer route is still unfinished and not accepted by this change.

### Corrected setup artwork after user reference

The user supplied the computer/software-box/floppies setup icon, distinct from
Add/Remove Programs. Inspection of original SETUPX.DLL ICON resource9 found the
matching32×32 artwork. `tools/stage_setup_icon.py` now stages it with source and
resource SHA256 provenance; the asset pipeline/cache declares those exact inputs.
DEB association uses `setup-package` rather than `cpl-addremove`. Guest release
`ed6a3a73447e51e3` delivers this correction. Three association tests pass.
No image synthesis/resizing or modification of the user's screenshot was used.

## Continued setup planning and Event Viewer filtering

Release `5922e787601b3571` includes Event Viewer All / Warnings and errors /
Errors only filtering, composed with literal text search. Enter on the event table
opens properties; Escape in Find clears the search. Two-size fixture checks pass
at800×600 and1280×1024 (`private/event-viewer-qa/severity-93/report.json` and
`severity-94/report.json`). This remains a classic-styled prototype, not a native
Windows2000 pixel acceptance claim.

New `deb_staging.py` copies only regular files owned by the authenticated user to
a protected service-owned directory, cleans failed inspections and verifies the
owned snapshot's size/hash before resolution. `deb_resolver.py` runs a fixed
read-only APT simulation, rejects removals, reports install/update entries and
checks architecture and staged bytes before/after planning. It is not exposed as
a privileged IPC operation yet and does not install anything. Existing root
service transaction paths are unchanged.31 DEB/icon/navigation tests pass.

A real root-owned staging/simulation check in the development guest succeeds for
the desktop Vim Tiny package; it returns no changes because that version is
already installed. Retained guest evidence:
`/home/developer/event-viewer-candidate/evidence/local-deb-plan.json`.
No package installation or performance improvement is claimed. Remaining work:
service-reviewed immutable plans and commit API, essential/session package policy,
real dependency pinning/cancellation/recovery, measured wizard visuals and Explorer
file-open integration. APT simulation alone does not accept installation behavior.

A second real fixture, `/home/win95/Desktop/Hello.deb` (Ubuntu hello2.10-3build1),
now produces a one-package pending install plan with no removals. SHA256:
`e68cf4365b7aa9c4e2af4af6eee1710d6f967059b7b4af62786e8870d7366333`.
The simulation leaves it uninstalled for the future interactive installer test.
Guest evidence:`/home/developer/event-viewer-candidate/evidence/hello-deb-plan.json`.
Latest raw Event Viewer framebuffer:`private/event-viewer-qa/severity-delivered.png`.

The filter's oversized inherited GTK padding was found in the actual guest capture
and reduced with scoped combobox rules. The compact800px fixture passes the same
interaction checks. Latest deployed release:`53ad62cffeb47abf`. Backend/model
checkpoint:`0556c82` (28 inspection/staging/resolver/navigation tests; the additional
three icon association tests remain part of the shell worktree).
