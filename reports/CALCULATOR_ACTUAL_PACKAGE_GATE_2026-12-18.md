# Calculator actual guest package gate — 18 December 2026

Partial acceptance only. Active core: calculator-b66d555653c30fb2; optional package win95lx-calculator 2026.12.18.1. This does not accept the whole Add/Remove applet or all release profiles.

## Actual non-admin UI results

Using the visible development guest at 800×600, Windows Setup > Accessories showed installed Calculator. Unchecking it through Details and accepting the child preserved the pending selection in the parent. Apply opened a native styled per-package confirmation. No dismissed the confirmation without removing the package. A second Apply followed by Yes removed the package, confirmed independently by dpkg-query reporting it absent. Checking Accessories and applying then Yes reinstalled the exact same version; dpkg-query reported install ok installed.

Evidence under private/calculator-guest-gate-20261218:
- accessories-actual-installed.png
- remove-corrected-apply.png
- calculator-removal-result.png
- calculator-reinstall-review.png
- calculator-reinstall-result.png
- reinstalled-package-status.txt

The earlier desktop-only screenshots were a harness error: click y531 fell outside the measured applet (367×443 at 216,78). Correct Apply y500 opened the confirmation. They do not establish a product focus defect. Future physical tests must derive targets from measured bounds.

## Maintenance recovery

Temporary PackageKit runtime masking used during initial setup was restored before further source deployments. restore-maintenance-final.log records inactive/dead/static, MainPID 0, original unit path and hash. The package removal/reinstall above ran after restoration.

## Still required

Actual close-first workflow while Calculator is open, menu absence/restoration and custom-shortcut preservation, complete transaction/inventory export, larger viewport physical cases, failure recovery, final native visual comparisons and source-scope receipt. Scientific Calculator is unimplemented. Windows Setup compatibility catalogue hierarchy remains incomplete. No RTM/OSR1 acceptance is inferred from this development guest test.

## Open-window removal safety

After reinstall, Start > Run calc launched the actual application. With Calculator still open, selecting removal and confirming Yes displayed “Close the component window before removing it.” The package remained install ok installed. Evidence: reinstalled-calc-run.png and calc-open-remove-guard.png. The pending removal was cancelled afterward, then Calculator closed through Alt+F4. This establishes the actual live-window guard at 800×600, not the remaining full-app acceptance.

## Installed-source and resolver evidence

Export calculator-actual-gate-20261218.tar SHA256 737d2e732d84ed8c5ce37b47f13863f8a33645d87654d19af49fe6a9cd051129 retains protected initial setup audit, maintenance recovery, APT history/terminal log, DPKG log and installed core sources. installed-source-audit.json compared every source file against setup-polish: 156 expected, 156 actual, zero missing/unexpected/mismatched. Full package inventory is calculator-after-gate-inventory.txt. This source identity does not expand the behavioral acceptance scope.

## Actual Start menu publication

A second removal/reinstall cycle checked the visible Start hierarchy. installed-games-menu.png shows the user-moved Calculator in Programs > Accessories > Games. After confirmed removal, removed-games-menu.png shows only Minesweeper; after reinstall, restored-games-menu.png shows Calculator restored to that same user-chosen folder. This validates installed-state publication while preserving the preexisting override; it is not a claim that Games is the factory location.

The temporary QA shortcut was removed from the persisted customization document by exact identifier and validated expected command; cleanup-qa-shortcut.log proves all other document semantics unchanged. The running process still caches that entry until reload; subsequent cold-start validation must confirm its absence.
