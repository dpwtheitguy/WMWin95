# Desktop Enhancements functional levels

Entry: Control Panel → Add/Remove Programs → Install/Uninstall → select
Desktop Enhancements → Add/Remove. This opens a shared-control options sheet,
with independent IE4 Desktop Update and Microsoft Plus! Desktop Themes switches.
It adds no separate Control Panel icon and performs no package installation.

## Delivered behavior in the QA candidate

* Plus-off applies the prepared Windows Default appearance and removes Desktop
  Themes from the cached Control Panel catalogue. The normal Run/app launch
  route also rejects a disabled Themes applet with the shared message dialog.
  Defaults cover colors, fonts, sizes, wallpaper/pattern, icons, pointers and
  sound assignments; the existing saver provider applies its default when
  available. Plus-on restores the icon without deleting/reapplying saved themes.
* Removing Plus resets icon spacing too. This is intentionally stronger than
  ordinary native Themes Apply, which preserves manually chosen icon spacing.
* IE4-off hides Explorer Standard Buttons, address bars, folder Web View,
  IE branding, Go/Favorites headings, Start Favorites and web-only My Computer
  File commands. Desktop context menus use the existing classic profile.
  Existing and newly opened windows follow the switch. The independent browser
  package is retained; IE4 Desktop Update and a browser installation are separate.
* IE4-on restores each existing window's saved presentation choices. All four
  IE4/Plus combinations are supported independently. Per-window view modes,
  document contents and unrelated selection are retained.
* Apply acts live. Cancel discards pending changes. A newly created session reads
  the persisted choices. Disabling Plus requires closing its editor and the
  existing conflicting Display/Mouse/Sounds sheets before changing their pending
  settings; the shared native prompt explains this rather than discarding edits.

Persistence: `~/.config/win95lx/desktop-enhancements.json`, schema1, strict boolean
`ie4` and `plus`. Existing installations default to both enabled. Flags are loaded
at activation and compiled into cached runtime state, not queried on paint/input.
Changes use atomic file replacement, stale-window detection and session/provider
rollback on save failure. No root privilege or new dependency is introduced.
The old functional-profiles catalogue still describes the broader unfinished
generation matrix; these two working switches have a separate runtime document.

## Passed

Final V6:42 actual guest checks passed,0 failed;12 screenshots at two guest
resolutions. Unit/regression suite:229 passed,0 failed,3 skipped (232 total).
The skipped tests require private native fixtures absent from this checkout.


The final targeted unit suite and exact-source guest results are pinned under
`private/desktop-levels-20261226/`. Tests cover independent combinations,
persistence, Cancel, stale writes, failure rollback, strict/redirected input,
classic window state, Start geometry, catalogue filtering, metrics reset,
editor conflicts and selection retention. Existing package/component, namespace,
Run, menu and Start customization regressions are included.

Actual non-admin guest workflows exercise the normal Add/Remove route, pointer
selection and Apply/OK/Cancel, Alt+P/Escape, default provider effects, hidden/restored
icon, saved custom files, existing/new windows, classic menu cleanup, both-off
state, classic-plus state, IE4 restoration and a fresh shell/session readback.
Runs use owned isolated displays at800×600 and1280×720; their output records actual
root dimensions, source/assets identities and individual checks. Each final run
has six full guest screenshots. Source/art inventories are unchanged by tests.

## Failed and corrected

* First guest run failed metrics reset: normal Themes Apply retained icon spacing.
  Plus removal now explicitly restores the full prepared default metrics inside
  the same recovery transaction.
* Screenshot discovery found the legacy classic Control Panel grid could paint
  an icon below its client area. Classic uses the existing bounded namespace
  renderer for wrapping/clipping and scrolling instead.
* The generic caption painter treated an unknown Help symbol as Close. The new
  sheet now paints the Help command explicitly using the shared face/text roles.
* Review found global activation unnecessarily cleared unrelated file selection.
  It now clears only a hidden Themes item and restores selection on rollback.

One staging attempt referenced a nonexistent baseline directory and stopped before
GUI mutation. Its log is preserved; a corrected fresh staging run is separately
identified. Earlier candidate checks are not inherited by the final source.

## Scope still open

Native exact-pixel Classic menu spacing, all original release/component profiles,
every preset/DPI, full boot animation, additional Plus package gates and external
application-specific toolbar generations are not accepted by these two switches.
This does not emulate RTM/OSR release numbers. The new options sheet is a Win95LX
extension using existing controls, not a claim that Microsoft shipped that CPL.

The main VM is still on the browser project's release. Its integration hooks are
preserved in this candidate using that project's existing `consumer-72.patch`.
Main-VM release replacement/restart is held for coordination with its active
browser validation. No user VM state or preference was changed by isolated QA.

## Evidence index

Private root: `/home/dwilson/Documents/Windows95/private/desktop-levels-20261226/`.
Final candidate: `/opt/win95lx/qa/desktop-levels-20261226-v6/` in the isolated guest.
The final export, source-scope check, individual workflow results, full PNGs,
unit logs and metadata guard results are indexed in that private root. Earlier
failed/intermediate packets are retained separately. No native screenshot or
profile acceptance is fabricated for the custom options sheet.

## Startup artwork — delivered in isolated QA

Passed: classic, Internet Explorer and Plus! startup branding all displayed in
actual QA reboots after ordinary non-admin applet clicks. Both enabled selects
Plus! art. Root setup installs the three-profile bundle once; an asynchronous
fixed service updates the next-boot selection. Six additional unit tests pass.
Failed/remaining: classic and Plus loading ribbons are static; early boot text
and non-GRUB platforms remain outside acceptance. See
[boot switching evidence](BOOT_PROFILE_SWITCHING_2026-12-26.md).

V7 follow-up:44 guest checks pass,0 fail,14 screenshots at800×600 and1280×720,
including Help popup dismissal.223 source files match the checkout; the224th
member is the unchanged guest-built palette accelerator pinned to sealed V6.
