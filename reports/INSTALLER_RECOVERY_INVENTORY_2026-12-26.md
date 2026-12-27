# Add/Remove recovery inventory regression

Passed: installed software remains visible read-only when a previous transaction
requires recovery and no package operation is active. The previous backend
unconditionally rejected refresh in this state, causing the entire applet to
show “Installed software information is unavailable.” A real non-admin GUI
trace identified ComponentBatch.refresh as the rejecting path; the generic
Diagnostics backend alone did not reproduce it because the installed component
adoption manager supplies ComponentSetBackend.

The read-only observation path retains the triple-status/two-inventory stability
gate. Mutation paths still reject recovery, and active package operations still
prevent publication of an unverified snapshot. Install/Remove and optional
component changes are disabled with a recovery reason. Built-in Desktop
Enhancements remains independent. Clearing recovery requires separate verified
repair; this change never clears the service journal or its recovery flag.

Passed: five new regressions and27 existing component-contract tests. Main guest
release `inventory-recovery-fix-20261226` was launched through normal Start/Run,
with the real active non-admin desktop. The list again shows Calculator,Desktop
Enhancements,Event Viewer and vim-tiny. The failed Office95 transaction journal
still reports recovery_required=true. Original failure frames and diagnostic-only
release are retained. A normal GUI failure now logs its reason; Help exposes the
actual load error instead of only the generic unavailable string.

The initiating local Office95 installation failed in APT with “Pathname to install
is not absolute” after download-only preparation. That separate local-install
failure is being reproduced in an isolated guest; package repair, normal install,
reinstall/remove and automatic Start entries are not accepted by this read-only
fix. No new runtime dependency was added.

Evidence: private/addremove-regression-20261226/ and
private/desktop-levels-main-20261226/addremove-*.log. User testing initially
interfered with a typed Run command; that frame is rejected and the retry is
separately identified.
