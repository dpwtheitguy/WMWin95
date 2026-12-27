# Regression tooling acceptance

Passed: scoped installer, Views, Start-menu and tooling suites:182 tests,
0 failures/errors/skips. Evidence: private/view-modes-20261226/unit-suite-v7/.
The runner records source, test, tools and dev Python hashes, test IDs/timings
and verbose logs. Summary output is compact and machine-readable.

Passed: final frozen V3 source/art at800×600 and1280×720:76 checks per size,
152 total. Each includes real XTest menu/keyboard input, four View modes,
Auto Arrange transitions, Refresh, XDG fixture placement/launch and four exact
native classic Details regions. Native evidence remains limited to those named
regions, not full-window parity. Evidence:
private/view-modes-20261226/final-two-size-summary.json and isolated guest
/var/tmp/win95lx-views-matrix-v3b/ (private captured inputs and frames).

Passed earlier: V2 all47 advertised virtual sizes,2961 checks. The final V3 adds
the original16-pixel Display icon,16-pixel drag ghost and more checks; its full
47-size matrix has not passed yet. Do not inherit V2 acceptance for these changes.

Failed, retained: first V3 staging had a stale app.py source receipt and one
asset permission difference. The source was matched to the current host SHA256
before updating its receipt; the asset bytes matched, and its expected mode was
restored. The next job lacked pixels/compare modules. Those were supplied before
the two-size passing retry. A missing native capture stopped a preparation step.
The committed guest driver now checks all required job files before launching
any displays and records their hashes. These failed attempts are harness defects,
not passing feature evidence. Their logs remain under private/clock-vm-20261220/.

Seven summary regressions verify empty/incomplete/failed matrices, skipped unit
tests, counts and unsupported receipts. Missing/unreadable receipts return a
failed verdict. Existing evidence is never overwritten by the suite runner.

Use docs/SCOPED_REGRESSION_RUNNER.md. This toolset does not accept all eight
outstanding product tasks or establish main-VM publication. GUI installation,
live package update/removal of Start entries, final deployment and remaining
View-menu parity must retain separate acceptance evidence.
