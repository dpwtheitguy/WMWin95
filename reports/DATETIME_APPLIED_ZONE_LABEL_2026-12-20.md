# Date/Time applied zone labels — 20 December 2026

The candidate loads original standard/daylight names once from a validated
schema3 catalog. The live clock uses the applied zone rather than pending
selection. The full label is cached until open or successful Apply;failed Apply
retains it. Observed backend zone supersedes stale saved zone preferences.

## Evidence

Private root: `private/datetime-theme-20261220`.

- `native-zone29/verified-states.json`:36 original states,15 fresh sheets across
  prepared OSR2.5 classic/IE4/Plus. Actual keyboard selection and primary-button
  Apply/OK. All3 checkpoints restored with identical pixels/media and running
  VMs. RTM,retailSP1 and OSR1 remain not_tested.
- `zone-label-gate31/result.json`:39 prepared full fields,185055 pixels exact.
- `zone-guest-gate33/result.json`:66 full365x13 fields at800x600/1280x720,
  313170 pixels exact,no masks. Six separate clock-transaction diagnostics fail
  with1392 differing pixels and remain failed.
- `evidence-zone33` and `evidence-zone33-large`:54 matching lifecycle cases and
  78 live preset retention cases. Controlled in-memory backend;no actual
  privileged clock-effect,physical hardware or all-native-theme acceptance.
  Failed-Apply error UI was stubbed,not modal acceptance.
- `zone-units35/receipt.json`:110 targeted tests pass,zero failures/errors/skips.
- `zone-publication35.json`:old setup publication mutates inherited hardlink;
  new atomic publication preserves it,uses separate inode and0644 mode.
  All3106 final payload bytes/modes match visually tested31;only provenance
  changes. Guest35 complete bundle and non-admin catalog read pass.
- `zone-source-final35.json`:current Python matches guest32 snapshot. Current
  host libpalette.so differs;guest uses qualified frozen ABI1 binary. No current
  host native-binary acceptance is inferred.
-600 warm paints with file reads forbidden:profile means0.792–1.122ms.
  Concurrent controlled jobs;no paired speedup,cold-start,input or boot claim.

## Remaining work

Native date edits can preview changes in global system time. Cancel restores
opening date even after Date Apply;OK commits. Applied zone persists through
Cancel. Current Linux model does not reproduce this transaction;all6 diagnostic
failures remain visible. Post-Apply Date-page observation retains local wall
hour while UTC changes;immediate Time-Zone-page behavior needs further tracing.
Implement date-session rollback separately from persistent zone changes,then
validate actual effects in an isolated Linux VM. Calendar/clock geometry,year
bounds,focused borders and full-app comparisons remain incomplete.

Visible V38 and unsaved user work were not changed. No complete applet claim.
