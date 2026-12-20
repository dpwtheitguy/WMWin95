# Date/Time year-field integration — 20 December 2026

Status: partial. The shared YearEdit is now used by the live Date/Time candidate.
This does not complete Date/Time Properties or the year control's full input,
theme and timing matrix. The regular user VM has not been updated.

## Changed behavior

The old four-digit timeout accumulator is replaced by shared classic caret,
selection and clipboard editing. Whole prospective values are validated against
1980–2099,with native empty-field behavior. Tab selects the year;Left/Right move
the caret instead of changing the year. Valid typing/paste waits for focus loss
before previewing the system date and does not enable Apply. Keyboard spinner
input enables Apply but defers the preview;mouse spinner press previews at once.
Both spinner ends wrap. Cancel uses the existing date rollback transaction.

The field hit rectangle is corrected to115,79,63,21 and the spinner to178,79,
16,20. The text origin moves up one pixel to118,82. Painting includes selection
and the shared event-driven caret. An asynchronous clipboard callback is
discarded after intervening edits,focus changes or owner destruction. A valid
30000-character leading-zero paste retains its full model text while painting
and width measurement are bounded to a short visible segment.

## Actual guest input and effects

Private evidence root:
`/home/dwilson/Documents/Windows95/private/datetime-theme-20261220`

`evidence-year61/year61-evidence/result.json` records18 workflows across classic,
IE4 and Plus configurations at800×600 and1280×720,using actual XTest input in
the isolated KVM's active local non-admin session and the real timedate backend.
It covers rejected full replacement typing,valid clipboard paste,Tab/blur,
empty-field2099 normalization,keyboard spinner staging,mouse spinner preview
and Cancel rollback.42 full-window captures have focus/theme/environment/image
identity records in `capture-contexts.json`. No unexpected errors or callback
exceptions occurred. The original clock,zone and NTP state were restored;
elapsed-time-compensated clock error was−0.620seconds,within the2second gate.
This is an accessory-launch path;Control Panel entry and fractional viewer
scaling are not newly accepted by this run.

The entire frozen214-file source was verified before activation and after the
actor. Host candidate and exported guest manifests agree. The asset bundle's
3107 files/3106 provenance records validated before and after staging. The
existing qualified palette binary was preserved;the other worktree binary
remains outside this candidate. Actor,stage and maintenance logs remain private.

## Native pixels

`dev/check_datetime_year_pixels.py` consumes the sealed year60 discovery,
frozen candidate source,guest input/capture evidence and source manifest.
`year61-pixel-gate/report.json` passes36 full63×21 fields,47628 compared pixels,
zero differing pixels,no masks. Each profile separately covers initial1997,
selected1997,pending pasted2000,blurred2000,empty,and normalized2099 at both
Linux viewport sizes. The native references are OSR2.5 at800×600,8-bit,96dpi,
US locale;the Linux server is24-bit.1280×720 reuses measured native800×600
geometry and is explicitly marked as a resolution mismatch in the report.

The raw focused comparison initially differs by13 caret pixels in12 captures;
it remains preserved at `evidence-year61/year-focused-diagnostic.json`. The
acceptance checker classifies the known1×13 caret stripe as on/off and chooses
the first independently sealed native phase of the same class. It then compares
the entire field,including that stripe. It does not mask the caret or choose a
minimum-error frame. This establishes matching focused raster phases,not blink
period or reset timing. Phase captures were inventoried by the discovery seal;
the original capture receipt did not independently pin those extra frames.

The full candidate screenshot was also inspected. Its clock hands remain teal
and its calendar is still discrepant;the exact year region is not whole-applet
acceptance. Native images and private assets are not committed.

## Regression and remaining work

176 targeted tests pass,including87 Date/Time tests and12 new UI routing,
clipboard-lifetime and bounded-paint tests. These totals overlap;do not add them.
The first broader run had one old namespace fixture missing the new focus-exit
method. Binding the actual method fixed the fixture;the failed receipt remains
at `year-units62`,and the passing receipt is `year-units63`. Runtime code did not
change after the year61 freeze. The unit suite does not establish actual guest
failure-retry behavior for this new year path.

Next gates:held spinner repeat and boundaries,selection dragging/double-click,
external focus transfer,clipboard formats and slow callbacks,actual backend
failure/retry,all13 theme presets and contrasting independent role vectors,
blink preferences and timing,plus warm repaint/input-latency measurements.
The existing general calendar/clock and focused checkbox/combo discrepancies
remain. RTM,retailSP1 and OSR1 are not_tested. No whole applet completion or
performance speedup is claimed.
