# Add Fonts delivery — 18 December 2026

Guest release `96d4b156f53ff1a0` delivers the native-style Add Fonts browser and
preserves session fonts during catalog refresh. All163 deployed source content hashes
match the tested candidate; installed file modes were normalized to0644. Only two new private original icon/
provenance assets were added; unrelated assets remain unchanged. Recovery is the
previous verified161-file release/checkpoint. Working checkpoint
`fonts-session-validated-20261218` is verified.

## Functionality and visuals accepted within this scope

The402×314 browser supports non-recursive folder navigation, supported-font
listing, multi-selection, drive selection, copy installation, managed linked
registration, cancellation and actionable failures. It uses the existing user's
Fontconfig setup. Source identity checks reject stale or replaced selections;
installation/removal updates the protected managed ledger and cache with rollback.
Deleting a linked registration preserves its source. Unavailable registered
sources remain reachable for unregistration. Dependencies are installed by setup,
never by the applet.

Thirty-six backend unit methods pass (13 new source/registration cases and23
catalog cases). Both prior Fonts UI suites pass. Fifteen input groups at each of
800×600 and1280×720 cover actual keys, pointer input, modifiers, popup teardown,
resize, copy/link effects, cancellation, failure/retry and source preservation.
The original physical comparison has94 exact full classic frames across the two
sizes. Separate state-fixture rendering matches150/150 primary full frames across
classic, IE4 and Plus; two of five supplementary hover frames also match. The
remaining three contain105/208/208 raw pointer differences; they are neither
masked nor claimed exact.

Prepared native references are separate OSR2.5 configurations. RTM, retailSP1,
OSR1 and unmeasured releases remain not tested. Font input collection names such
as RTM or Windows98 do not confer UI acceptance for those operating systems.

## Defect discovered and corrected before acceptance

The earlier163-file candidate successfully installed personal fonts but discarded
all181 process-registered Windows/Plus faces on refresh. Its actual guest list
fell from733 to552 after removal. That build was withdrawn, with its evidence
preserved in reports/ADD_FONTS_GUEST_HOLD_2026-12-18.md.

The replacement constructs a separate Fontconfig configuration, retains existing
application font files, rebuilds ordinary fonts and publishes only after success.
Readers retain configuration ownership for their whole read. Eighteen regression
checkpoints preserve exact file/index/family/style/format/version identities for
all181 faces across six collections. Coverage includes copy/link/removal, ledger
rollback, missing/corrupt source, load/cache/build/register/publish failures,
retained readers and concurrent inventory/private previews. The ownership check
balances64 explicit config references; it is not whole-process leak profiling.

Actual non-admin guest tests confirm source bytes, managed copy/link targets,
ledger state and independent per-user `fc-list`. The list goes733→734→733 for
copy and again733→734→733 for linked registration. Declining Delete preserves the
link; confirming Delete unregisters it while preserving the source. Disposable
fixtures were removed, the initially absent ledger restored to absence and the
existing Regional preference retained byte-for-byte. The installed library is
existing amd64 Fontconfig2.15.0-1.1ubuntu2; the used ownership semantics require
2.12 or newer. No new runtime package, service or architecture was introduced.

A stalled vmmouse route initially left the actual X pointer at(400,300) despite
QMP click acknowledgements. Those attempts are excluded. Selecting the existing
USB absolute adapter produced verified X pointer positions and real button
responses; GDK identifies that device as mouse. This was a guest-input transport
finding, not an applet defect. Readback prevented false acceptance of removal.

## Evidence and retained checks

- `private/fonts-add-20261218/rebase-v3/`: original browser scope, original-state
  provenance, unit/input/full-frame results and two private art outputs.
- `private/fonts-session-preservation-20261218/{README.md,freeze.json,v2-gate/}`:
  source identity, reproduced failure and accepted correction.
- `private/fonts-session-preservation-20261218/guest-v2/`: actual copy/link/
  decline/removal readbacks, verified source export, cleanup and VM checkpoint.
  Accepted screenshots include `add-open.png`, `fonts-after-copy.png`,
  `fonts-copy-removed-final.png`, `link-copy-unchecked.png`, `fonts-after-link.png`
  and `fonts-after-link-removal.png`. Earlier immediate captures may show stale
  frames and are not substituted for these observed states.
- `dev/check_add_fonts.py`, `dev/check_font_session.py`, `dev/check_fonts.py` and
  `tests/test_add_fonts.py` retain the checks; `check-fonts` invokes the new
  browser and session checks. Fifteen asset outputs regenerated byte-identically,
  and49 asset-cache unit methods pass. Cache units alone do not accept artwork.

Per-stage isolated refresh/check times include test overhead and independent
readbacks; no before/after desktop latency improvement is claimed.

## Fonts applet remains incomplete

Native F4 behavior needs decisive evidence. Three supplementary raw hover frames,
font-print integration, shortcuts/renaming, broader properties parity, nondefault
font/palette profiles and cold-session persistence of an installed personal font
remain separate work. External `fc-list` proves a fresh consumer discovers the
registration; it is not a whole desktop reboot test. Disabled Print and shortcut/
rename commands retain explicit capability reasons. This delivery accepts the
bounded browser/refresh workflows and does not call the entire Fonts applet or
Control Panel complete.
