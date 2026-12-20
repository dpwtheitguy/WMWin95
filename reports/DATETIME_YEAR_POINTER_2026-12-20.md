# Year pointer selection and held repetition — 20 December 2026

Status: partial;regular user VM unchanged. This increment implements pointer
selection and the short-hold transaction. Long-hold acceleration,pressed-arrow
artwork,external focus and theme/timing gates remain incomplete.

## Native discovery corrected the transaction

The earlier click experiment only observed the settled state. It did not prove
that the mouse writes the system year on button-down. New native year65/year66
traces show that the year text repeats while held but the system date remains
unchanged until release. Leaving the arrow pauses repetition;returning resumes
on the repeating timer rather than waiting for another full initial delay.
The candidate therefore stages the field on press/repeat and performs one
system-date preview on release. This avoids unnecessary repeated clock writes
and more closely follows the original ownership loop.

The original starts with a roughly500ms repeat delay and100ms timer,quantized
by Win95 scheduling in the measured traces. Long holds accelerate after roughly
two seconds:year66 shows five-year steps and alignment jumps. Leaving and
returning resets that acceleration. The current candidate still uses single
steps throughout a hold. Its long-hold mismatch is known and is the next input
correction;the short-hold test does not accept acceleration or exact cadence.

Native selection is consistent in the three prepared OSR2.5 configurations:
dragging the last two digits selects2..4;reverse dragging selects0..4 with its
active endpoint on the left;double-click selects the whole numeric word;the
subsequent measured Shift-click selects0..1 with anchor0. The candidate preserves
those anchors and active endpoints. A supplemental GTK double-press event is
ignored on the spinner so two physical clicks cannot become three increments.

## Evidence and checks

Private root:
`/home/dwilson/Documents/Windows95/private/datetime-theme-20261220`

`dev/check_datetime_year_pointer_native.py` verifies `year65-verified.json` and
`year66-verified.json`:48 native states and12 held-input traces across classic,
IE4 and Plus. Trace exports are compared byte-for-byte to their captured floppy
media members. Source/build/binary/capture/media and state screenshot/metadata
hashes are checked;all six reference runs restored with zero changed screen
pixels,original media and final running state. year65 contains1145 timed
samples;year66 contains2098. These are samples,not unit-test counts. Preliminary
year64 evidence and its failed unused-function build remain preserved separately.

The isolated active non-admin KVM ran `year_actor67.py` against the frozen215-file
source.30 XTest workflows pass at800×600 and1280×720 across the three profiles,
including the previous18 year workflows,6 selection sequences and6 short-held
spinner sequences. Each held sequence observes zero set-time calls before
release,one on release,pause outside,resumption inside,timer removal and Cancel
rollback.72 full-window screenshots carry actual focus/environment/image
identity records. Original clock/zone/NTP restoration passes with compensated
error−0.312seconds. Source and all3107 asset files/3106 provenance records were
verified before and after the run. New runtime package dependencies:none.

An initial QA launch selected the older year61 actor and exited before setting
up this test. Its script and terminal log are preserved. The corrected actor's
digest matches the host actor;the original staging identity was not overwritten.
`evidence-year67/corrected-identities.json` binds the corrected launch. This was
a harness defect,not a product defect or an accepted input run.

`year67-pixel-gate/report.json` passes60 full63×21 year fields,79380 pixels,
zero differences,no masks.36 repeat the stock text/selection/empty/blur cases;
24 add the four pointer-selection states at both Linux resolutions. The latter
explicitly capture caret-off state and require the corresponding native
caret-off stripe;the other focused states pair sealed on/off phases as before.
The full candidate screenshot was inspected. Native references remain800×600,
8-bit,96dpi,US locale;Linux is24-bit,and1280×720 reuses the native geometry.
These exact fields do not accept the rest of the sheet or every caret phase.

189 targeted tests pass,including92 Date/Time tests and8 HeldRepeat tests;
these counts overlap and are not additive. New tests exercise drag endpoints,
Shift/double-click,press-vs-release clock routing,duplicate-event suppression,
repeat pause/resume,generation guards,teardown and failed callbacks. Warm input
now avoids timedate writes while held,as demonstrated by actual call counts;
no broader latency or speedup claim is made.

## Remaining requirements

Implement and independently validate native long-hold acceleration/alignment;
compare pressed and drag-out arrow artwork;qualify caret-on reverse selection,
external focus/capture loss,actual backend failure/retry and all13 themes plus
independent role vectors. Measure repeat/caret timing and repaint/input latency,
and exercise the physical VM pointing device and viewer scaling. Calendar,
clock artwork and other existing Date/Time discrepancies remain. RTM,retailSP1
and OSR1 are not_tested. No whole-control or whole-applet completion is claimed.
