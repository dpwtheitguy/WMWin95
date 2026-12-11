# Add/Remove Programs: Install/Uninstall delivery

The Install/Uninstall slice is working in the development VM. The **whole applet
is incomplete**: Windows Setup feature bindings, Have Disk and Startup Disk remain
explicitly unavailable. This is not acceptance of every Windows release, theme,
font size, program installer or package-manager recovery situation.

## Delivered behavior

- Original Control Panel icon, normal Control Panel opening and `control appwiz.cpl`.
- Alphabetical registered installed-program list; system dependencies stay out of
  the list. The current optional registry contains DOSBox and ScummVM. Desktop
  Enhancements routes to Windows Setup, as previously agreed.
- Actual APT preparation, confirmation, copying, install/remove and authoritative
  inventory refresh, off the UI thread. The window runs as the ordinary desktop
  user; a scoped root service performs approved changes without elevation prompts.
- Dependency plans reject removals outside the requested program and upgrades of
  existing components. Plans expire and are checked again before execution and
  after downloading. Cancellation can interrupt download-only work; database
  mutation is not interrupted. No automatic APT version rollback is claimed.
- Native-style shared confirmation/error controls and a classic program chooser
  and status window. The package catalogue is a Linux integration extension;
  there is no claim of a pixel-identical Windows 95 APT wizard.

## Native evidence

The three visible originals are OSR2.5 configurations, not RTM/OSR1 evidence.
Original APIs reported build 1111, 96 dpi and 8-bit display. Direct version probes
and copies establish APPWIZ.CPL **4.0.0.950** in all three, SHA256
`0c3942d94b8401c59385544f0832570def5f8189328896990765d0bed8f21fa6`.
Classic has COMCTL32 4.70.0.1146 and SHELL32 4.0.0.1111; IE4 and Plus have
COMCTL32/SHELL32 4.72.2106.4. The Plus reference has swapped mouse buttons;
classic and IE4 do not. These values are recorded, not inferred from labels.

`config/addremove-dynamic-references.json` pins independently captured expected
screens and actual window origins. Each comparison covers **367×443 pixels**:

| Native condition | Cases | Result |
|---|---:|---|
| Classic, 800×600, empty initial list | 1 | zero differences |
| IE4, 800×600, initial/first focused/first unfocused/last focused | 4 | zero differences |
| Plus, 800×600, initial/first focused/last focused | 3 | zero differences |
| Classic, 1280×1024, empty initial list | 1 | zero differences |
| IE4 and Plus, 1280×1024, last focused | 2 | zero differences |

Evidence: `private/screenshots/addremove-accepted-matrix-800-{classic,ie4,plus}-20261210/report.json`
and `private/screenshots/addremove-accepted-large-{classic,ie4,plus}-20261210/report.json`.
Controlled native labels establish placement and rendering; they are not product
inventory. Original assets and native binaries remain private.

Additional actual-guest comparisons of the top 367×222 and bottom 367×100 regions
both have zero differences (118,174 pixels total), with no masks:
`private/addremove-inspection/guest-{top,bottom}-comparison-v2/report.json`.
The actual program list contains different software; it is not passed off as a
whole-window match to Microsoft's installed applications.

## Function and regression evidence

- **49 applet/service unit tests**: 25 inventory/controller, 2 registration and
  22 package-service tests. Another 12 route/asset-preparation tests pass.
- **13 distinct transaction/input scenarios**, repeated at 800×600 and 1280×720,
  use XTest pointer/key events plus an explicitly fake service and confirmation
  responses. They include chooser Cancel/Escape, declined confirmation, install,
  remove, reopen, preparation/job errors, copying cancellation, pending-edit
  preservation and destruction during preparation. Event-loop timers fired
  72/72 times during worker calls, rather than freezing with them.
- Existing applet checks pass at 800×600 and 1280×1024: six bounded caption/tab/
  Cancel comparisons and eight behavior groups at each size. Offline-service
  default-button differences are excluded from those region claims; the full
  available-service native matrix accepts the actual default-button states.
- Real DOSBox install/remove cycles ran through the active, nonadmin LightDM
  desktop, including the normal Control Panel icon route. Private evidence saves
  versions, real resolver/transaction logs, screenshots and session scope.
- Real ScummVM preparation/copying was cancelled from the guest UI. The service
  reported `cancelled`; the **entire dpkg inventory hash remained identical** to
  its pre-transaction value. No ScummVM software components were installed.
- A same-UID maintenance process outside the active graphical login was rejected.
  Normal desktop operations require no password, sudo or UAC-like flow.

Evidence folders: `private/addremove-inspection/final-installed-evidence`,
`final-removed-evidence`, `final-cancelled-evidence`, plus
`/home/developer/addremove-candidate/evidence/cancellation-verification.json`
in the guest. Screenshots include `control-panel-icon.png`,
`icon-launched-applet.png`, `final-installed.png`, `final-removed.png` and
`final-reopened-visible.png`. UI fixture reports are under
`private/screenshots/addremove-transactions-final-{800,1280}-20261210/`.

Target packages: APT 2.8.4ubuntu0.1, dpkg 1.22.6ubuntu6.6, libsystemd0
255.4-1ubuntu8.19; DOSBox tested at 0.74-3-5build2. Runtime/setup/QA requirements
are in `config/installer-dependencies.json`. Package service setup is explicit;
no applet handler installs its own runtime dependencies.

## Genuine defects and evidence corrections

Corrected malformed/ambiguous package reads, valid versionless `not-installed`
rows, one-pixel list text offset, initial unwanted selection, incorrect default
buttons, focus-outline glyph intersections, grey chooser interior, chooser Tab/
Cancel behavior, loss of pending component edits, and slow download cancellation.
The first real removal exposed an old service instance using the stricter reader;
the package was removed but verification failed. It was not counted as a successful
cycle. The corrected service was restarted and repeated cycles passed.

A screen-edge native capture contained a 39-pixel caption artifact. Reusing it
as artwork and expected evidence initially produced an apparent exact match.
Fresh interior-window and redrawn larger originals exposed it. Clean, independently
pinned captures replaced the product art and the expected references; rejected
captures and failed reports remain private. A wrong-tab large capture and reboot
screens were also rejected, not masked or accepted. See the added visual-regression
checklist section. First-paint/boot improvements are not claimed.

Owned-host construct/load/settle measurements were approximately 164–169ms;
these include the harness settling delay and are not guest first-paint latency.
There are no package scans or service requests in paint handlers.

## Remaining capability list and next slice

1. Bind Windows Setup's 39 feature entries and four presets to real consumers,
   with dependency rules, Apply/Cancel, persistence and actual effects. Unknown
   states remain unknown, and disabled controls expose reasons.
2. Implement Have Disk/local installer support through an explicit validated
   format and service boundary; arbitrary paths/commands are not accepted today.
3. Implement boot/recovery media creation before enabling Create Disk.
4. Extend registered application coverage, package repair workflows and retention
   of transaction evidence. Current raw private transaction logs are not OCSF.
5. Expand visual/input coverage to other themes, DPI and release profiles.

Proposed future logging direction, discussed with the user: a shared structured
journal API, validated OCSF events, optional rotating JSON-lines export and an
optional NT4-styled Event Viewer. Windows 95 itself did not ship the NT event-log
facility. CIM mapping belongs at the SIEM adapter; this iteration does not claim
to implement that logging architecture.

Final active release: `02684156b8f1e859`. The last two chooser/progress keyboard fixes were revalidated in 13-scenario runs at both UI sizes; the package backend is byte-identical to the service used for the latest actual install/remove/cancel evidence.
