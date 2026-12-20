# Date/Time year control discovery — 20 December 2026

Status: incomplete. Native discovery and a candidate shared edit model are
available; the live Date/Time window still uses its older input path. No Linux
year-field pixel, pointer, performance or deployment acceptance is claimed.

## Original behavior

Prepared classic, IE4 Desktop Update and Plus95 references are configurations of
OSR2.5. In all three, year60 independently records eight states at800×600,
8-bit color,96dpi,US locale. The year Edit is63×21 at sheet coordinate115,79;
its spinner is16×20 at178,79. Tab selects the four digits. A valid pasted2000
remains pending until focus leaves,then updates the system year without enabling
Apply. Clearing the selected field is allowed;leaving it normalizes to2099.
This last result is reproduced with the UDM_GETPOS getter removed from the probe.
The caret reports500ms blink,client25,1 at the text end and1,1 when empty.
Each profile retains48 additional caret-phase frames;these are not automatically
classified as painted/on/off and do not yet establish a Linux raster comparison.

Earlier year57/58/59 preserved probes exercise real QEMU keyboard input,valid and
invalid pastes,partial deletion and keyboard/mouse spinner differences. The
whole prospective year must be valid1980–2099,except a completely empty field.
Replacing all1997 by typing the first digit2 is rejected;replacing its final7
with8 succeeds. Leading-zero2000 pastes normalize on blur. Keyboard spinner input
marks Apply but defers the clock change until blur;mouse spinner changes it
immediately. Those earlier runs remain separate evidence pending a consolidated
machine verifier. The year56 trace was truncated by wsprintf and is not accepted.

## Reproducible year60 verification

Private root:
`/home/dwilson/Documents/Windows95/private/datetime-theme-20261220/native-year60`

Run `python3 dev/check_datetime_year_native.py PRIVATE_ROOT --output NEW_JSON`.
The checker verifies all24 state metadata/screenshot receipt hashes,probe/build/
binary/capture/media identities,environment,geometry,text,selection,system year,
Apply state,caret metadata and presence of144 phase frames. It checks each
restore receipt and before/restored screenshot hashes,and final running state.
It also rejects inputs changed during verification. It does not replay the
experiments or compare candidate Linux pixels. Phase hashes are inventoried in
the verifier output rather than pinned by the original capture receipt.

Result:
`/home/dwilson/Documents/Windows95/private/datetime-theme-20261220/year60-verified.json`

All three runs finished;each reference restored with zero differing screen
pixels and its original media inventory,and resumed running.

## Candidate implementation and tests

`control_panel/year_edit.py` extends the shared SingleLineEdit rather than
creating an app-specific selection engine. It implements prospective-value
validation,classic rejected-deletion selection,empty normalization,range wrap,
leading-zero-safe parsing and a separate spinner-modified marker. These rules
are scoped to this measured year control,not all numeric controls.

DateTimeController adds staged date-only edits and silent preview support so a
year text change need not incorrectly enable Apply. Date-only Apply uses the
live clock;Cancel still restores the opening date. Save failure retains staged
edits for retry. Mixed year/time Apply retains pending time semantics.

Validation: `PYTHONPATH=src:tests python3 -m unittest discover -s tests -p
'test_datetime*.py'` passes75 tests,including11 year-edit and19 transaction tests.
These are model/backend-fixture tests,not actual timedated or physical-input
acceptance for the new path.

## Remaining gate

Wire the model into DateTimeWindow with focus/clipboard/caret and spinner input;
compare normal,selected,empty and themed field pixels against independently
matched native frames;test repeat/drag/click/Tab/Apply/Cancel/failure on the
isolated Linux clock VM. Check warm rendering and input latency. Preserve other
known Date/Time calendar,clock,focused checkbox and combo discrepancies. RTM,
retailSP1 and OSR1 remain not_tested. No user VM update in this increment.
