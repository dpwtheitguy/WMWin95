# Year hold acceleration — 20 December 2026

Status: partial Date/Time candidate. This increment supersedes the known
long-hold value-step mismatch in DATETIME_YEAR_POINTER_2026-12-20.md. It does
not accept exact timing,pressed-arrow visuals,all themes or the complete applet.
The regular user VM is unchanged.

## Implementation

YearEdit now owns the measured held-spin policy. Short holds use single-year
steps. After two seconds,the candidate aligns in the direction of travel and
takes a five-year step:2012→2020→2025 and2099→2090→2085. Overflow wraps to the
range endpoint,not a modular remainder;1982 downward under acceleration becomes
2099. Keyboard arrows remain single steps.

HeldRepeat exposes elapsed monotonic time. Moving inside the same arrow does
not reset it;leaving and returning resets acceleration without restarting the
initial repeat delay. Stop/destroy clears the state and retains callback
generation guards. This adds a clock read to the existing repeat callback,
not another polling timer. Repeats still stage the field only;release previews
the date once. No new runtime package or service dependency is introduced.

## Independent native value evidence

Private root:
`/home/dwilson/Documents/Windows95/private/datetime-theme-20261220`

The sealed year66 native traces already cover6.5-second holds in both directions
in classic,IE4 and Plus OSR2.5. `dev/check_datetime_year_acceleration.py` replays
368 recorded value transitions through the new model;all match. The previous
single-step policy misses234. This is model-value evidence,not a GUI test or a
complete timing claim. The14 observations in the1.9–2.2second onset band check
the observed step kind only;native sampling/timer granularity does not establish
an exact2.000second boundary. See `year69-native-replay.json` for every case and
the bound model/native-seal hashes. Behavior beyond the native6.5second holds
has not been newly established.

## Guest validation

The year69 actor first passed5 workflows,then failed a stale pre-release-value
assertion:the field could repeat again before GTK received the queued release.
The clock write/readback agreed on2073 while the test expected its earlier2072
sample. Its failure,terminal log,captures and clock restoration remain under
`evidence-year72/year69-evidence`. Production code was unchanged for the rerun.

The corrected year72 actor compares the delivered release state. Its digest
matches the staged identity. `evidence-year72/year72-evidence/result.json`
passes42 XTest workflows in the isolated KVM's actual active local non-admin
session:the prior30 workflows plus12 long holds,both directions at800×600 and
1280×720 across three profiles. Actual histories demonstrate accelerated
five-year steps,downward wrapping,pause outside and single-step resumption.
Each long hold has zero clock writes before release and one on release;Cancel
restores the opening year. These guest holds last approximately3.05seconds;
the native6.5second replay is separate evidence.

84 full-window captures retain focus/environment/image identities. The entire
215-file source and actor identity were verified before and after execution;
the3107 asset files/3106 provenance records also validate. Candidate source is
`candidate-year69/src`;the successful rerun uses that same source in the guest's
year72 directory. The qualified palette binary remains preserved. Original
clock/zone/NTP restoration passes with compensated error−0.343seconds.

`year72-pixel-gate/report.json` passes all60 full63×21 stock year fields:
79380 pixels,zero differences,no masks. Focused captures use the established
explicit phase pairing;pointer-selection additions require caret-off evidence.
Native profiles are800×600,8-bit,96dpi,US locale;Linux is24-bit,and the larger
viewport reuses native geometry. This does not compare pressed arrows or the
entire calendar/clock.198 targeted tests pass,including98 Date/Time and11
HeldRepeat tests;those subsets are included in the total.

## Remaining gates

Pressed and drag-out arrow rendering;capture/focus loss and owned timer cleanup
with real input;caret-on reverse selection;actual year-path failure/retry;
all13 themes and independent color vectors;blink/repeat timing and measured
input/repaint latency;physical VM pointing-device and fractional-viewer input.
The rest of the calendar/clock and previous applet discrepancies remain.
RTM,retailSP1 and OSR1 remain not_tested. No whole-control or applet completion,
end-to-end speedup or main user-VM deployment is claimed.
