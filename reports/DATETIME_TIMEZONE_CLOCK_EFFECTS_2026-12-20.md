# Date/Time time-zone clock effects — 20 December 2026

Applying a new zone now preserves displayed local wall time and changes UTC,
as the original Windows95 sheet does. Linux set-timezone alone preserves UTC
and shifts local time. The candidate validates the new civil time before any
write,uses the existing manual-clock/NTP policy,and verifies the clock readback.
An unchanged zone without a date edit performs no clock or NTP write.

Actual Linux testing also exposed a timedated service-job race:after SetNTP,
SetTime can fail with "Previous request is not finished, refusing." Writes now
retry only that pre-write rejection,with a2-second retry deadline,41-attempt limit and25ms waits. Each existing
subprocess still has its12-second timeout;this is not an overall2-second call
timeout.
Other errors remain immediate. Rollback uses the same guarded writer.

## Original evidence

Private root: `private/datetime-theme-20261220`.
`native-clock36/verified-states.json` binds33 original states,11 per prepared
OSR2.5 classic,IE4 and Plus configuration,including versions,source/binary,
metadata/images and three exact checkpoint restores. Nine fresh sheets were
used. Keyboard selections and logical primary Apply/OK clicks were delivered.

Immediate Time-Zone-page captures show that Pacific-to-India Apply preserves
local wall hour and shifts UTC by minus13.5h;return Apply reverses it. The same
state is visible before Date-page activation. Independent GetSystemTime and
GetLocalTime calls can straddle a second boundary;the verifier allows1second
sampling tolerance,not pixel masks or exact subsecond claims.

July calendar edits change the native global clock before Apply. Date Apply
followed by Cancel restores the opening month;OK commits. Those date-session
semantics remain implementation work. RTM,retailSP1 and OSR1 remain not_tested.

## Regression and actual guest effects

- `zone-apply38-baseline.json`:six corrected new tests against23dc332 reproduce
  four failures without fixture errors. Initial pre-correction fixture error
  is separately preserved in zone-apply37-before.log.
- `zone-units43/receipt.json`:119 targeted tests pass,zero failures/errors/skips.
  Nine new tests cover wall-preserving zone roundtrip,unchanged-zone no-op,
  combined explicit date/zone,DST-gap preflight,failed/silent clock-write
  rollback,specific busy retry,bounded busy exhaustion and immediate denial.
  Earlier zone-units37 retains one outdated backend test failure,corrected
  to test no-op semantics;explicit clock behavior has dedicated new tests.
- `evidence-clock43/clock43-evidence/result.json`:six actual non-admin active
  LightDM/X11 cases across all3 profiles at800x600 and1280x720. The accessory
  launch method opens the normal applet,then XTest operates its dropdowns,
  Apply,Cancel and reopen. This is not a pointer-through-Control-Panel-entry
  test or physical input.24 full active-window screenshots are preserved.
- Actual timedate1 readback verifies pending selections do not change the zone,
  Apply preserves wall time and shifts UTC,Cancel/reopen retains the applied
  zone,and return-to-Pacific restores UTC trajectory within3seconds. Commands
  use whole-second civil times;observed roundtrip drift is retained in JSON.
- `clock43-metadata-checks.json`:five dependency-manifest and13 ledger tests
  pass;package selection and ledger validation pass. This is not an APT resolver
  or package-effect acceptance.
- `clock43-pulled.json`:artifact digest and successful original zone/NTP/clock
  restoration;restored clock differs by about0.914seconds after elapsed-time
  compensation. No host or visible V38 clock was changed.
- `evidence-clock43/clock42-evidence/backend-error.json` records the actual busy
  failure with the authorized policy installed;clock43 is the fixed paired run.
  clock38 was an earlier missing-policy setup failure,not feature acceptance.
- Warm Apply dispatch plus the actor's80ms pump wait ranged about81–173ms.
  No paired speedup,cold-start,boot or instantaneous-response claim.

## Isolation and setup

A standalone offline Xubuntu test disk was checked and converted into a separate
KVM VM at private/clock-vm-20261220,localhost22297,unique UUID/MAC/machine-id and
SSH identity. It never attaches the active development disk. Installed existing
scoped clock policy/fixed-zone files only in this clone. Subject is win95,
local and active;no password/elevation product UI. Observed versions and active
seat evidence are in versions43.log;no APT install/resolver transaction occurred.

Guest stage38 caught data-filter extraction changing8 published file modes.
After verifying every payload hash and exact membership,setup restored recorded
modes and validated the whole3107-file/3106-record bundle before launch. It did
not bless changed pixels by rewriting manifests. The failed stage attempts are
preserved separately. Candidate43 source213 and complete assets were rechecked;
current Python matches the frozen source. Native palette binary is the earlier
qualified frozen ABI1 build,not the differing current host binary.

The working clone checkpoint clock43-functional-20261220 is verified in
private/clock-vm-20261220/checkpoint43.json. Visible V38 remains unchanged.

## Still incomplete

No renderer changed in this increment;the24 screenshots are functional evidence,
not24 new exact native comparisons. Previous narrow label pixel gates do not
accept full windows. Calendar/clock geometry (including old teal clock hands),
focused controls,year bounds,date preview/Apply/Cancel/OK transactions,actual
save-failure UI recovery,other zones/DST transitions and full applet parity remain
open. Clean installer policy provisioning also needs its own end-to-end gate.

Next:implement date-session preview and rollback independently of persistent
zone application,then test actual effects and failure recovery in the isolated
active guest. Preserve the native9-fresh-sheet evidence as the behavioral gate.
