# Add/Remove Programs — incremental delivery

Status: incomplete, unregistered prototype. No new VM deployment or package writes.

## Reconciled baseline

The applet already exists in `apps/addremove.py`, with a curated inventory and
transaction controller in `control_panel/addremove_preferences.py`. The catalogue
entry is not enabled. The November 26 report contains bounded native frame/tab/
button comparisons at two resolutions; these are historical evidence, not a new
full-window acceptance run. No Ubuntu Store embedding is required: package
services and desktop presentation are separate layers.

## Delivery slices

1. **Inventory reliability (started).** Preserve curated application names rather
   than exposing system libraries. Load off the UI thread, cache between paints,
   provide explicit loading/error/refresh states. Test absent/partial packages,
   multiarch, malformed responses, timeout, stale snapshots and window destruction.
2. **Install/Uninstall page fidelity.** Reuse measured classic, IE4 and Plus sheet
   geometry. Independently qualify dynamic empty/populated/selected/unfocused/
   disabled/scrolling rows and Install/Add-Remove button states. Capture physical
   keyboard and pointer input at 800x600 and 1280x720. Compare whole window as well
   as control regions; preserve version differences. Do not infer whole-window
   acceptance from reused static frame artwork.
3. **Guest package service.** Register exact managed application/package IDs.
   Resolve a transaction before confirmation, including dependencies, removals,
   conflicts, disk and connectivity errors. Keep dependency installation in setup.
   Execute through a narrowly scoped guest service from the nonadmin desktop;
   no shell command construction or elevation prompt in the applet. Report actual
   progress and cancellation boundaries. APT changes are not generally atomic:
   verify final state and provide repair/recovery instead of promising rollback.
   Validate a disposable guest package install/remove/reopen and interrupted run.
4. **Windows Setup.** Connect one working optional component end to end, then
   expand. Keep OS release, Plus components, Desktop Update, Active Desktop and
   Web View independent. Test dependency constraints, pending choices, Apply,
   Cancel, persistence, actual consumer effects and restart requirements.
5. **Full applet gate and delivery.** Inventory Install/Uninstall, Windows Setup,
   Have Disk and Startup Disk workflows. Implement feasible equivalents; document
   genuine remaining limitations with accessible reasons. Repeat native visual,
   nonadmin guest, failure and performance checks before registration and VM
   release. Preserve a recovery snapshot and evidence for the delivered build.

## This iteration's evidence

`python3 -m unittest discover -s tests -p 'test_addremove_preferences.py' -q`
passes **23 tests** (20 baseline plus 3 new tests). New checks cover malformed
inventory failing visibly, architecture/version ambiguity in both row orders,
and matching multiarch packages retaining one application entry.

Corrected defects: malformed rows were silently treated as absent packages;
conflicting architecture versions previously used whichever row appeared last.
The reader now rejects those ambiguous inputs. Different-version multiarch
support needs explicit architecture-aware registrations before it can be enabled.

No native screenshots, new pixel comparisons, package transactions or performance
measurements were produced in this iteration. Earlier visual evidence remains
bounded to its recorded source and states. RTM/OSR1 acceptance remains not tested.

## Delivery checkpoint

The Install/Uninstall slice and Control Panel icon are now delivered. See `ADDREMOVE_DELIVERY_2026-12-10.md` for bounded native, input and real-package evidence; the full applet is still incomplete.
