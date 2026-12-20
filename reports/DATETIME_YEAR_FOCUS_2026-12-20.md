# Date/Time year focus and capture recovery — 20 December 2026

Status: partial candidate; regular user VM unchanged. Themes and whole Date/Time
remain incomplete.

Year input now stops held repeat on actual X11 focus loss or pointer capture
transfer, commits the pending date once, and guards reentrant failure dialogs.
Closing the sheet marks input closed before teardown, preventing Cancel from
reapplying an edited year. Caret activity uses cached actual window focus.
The post-dispatch capture observer is idempotent with the specialized signal;
it handles the GDK event union without assuming flat payload attributes.
No new package, service or polling timer is introduced.

## Evidence

Private evidence root:
`/home/dwilson/Documents/Windows95/private/datetime-theme-20261220`.

`year74-verified.json` seals24 independent native states and6 traces across
classic, IE4 and Plus OSR2.5, with reference restoration verified. Real caption
click reactivation corrects the weaker programmatic activation in year73.
These configurations do not establish RTM, retail SP1 or OSR1 acceptance.

`evidence-year96/year96-evidence/result.json` passes72 guest workflows at
800×600 and1280×720 across the three profiles. This repeats the prior42 and
adds30 checks: focus transfer during hold, same-client pointer capture transfer,
controlled clock-write failure/retry, closing while held, and selection-drag
focus loss. Tests use XTest plus controlled X11 focus/GDK capture transitions;
this is not a physical-device or viewer-scaling acceptance claim. The six
injected failures are expected; retry reaches the actual backend. Replacement
pointer ownership is independently checked with another X client.

120 state screenshots plus6 modal screenshots are preserved. Full source and
asset inventories were checked before and after. The isolated guest clock,
zone and NTP were restored; compensated clock error is−0.513seconds, passing
its recorded tolerance. User settings in the regular VM were not changed.

`year96-stock-pixel-gate/report.json` passes60 stock year-field regions:
79380pixels, zero differing pixels, no masks. This does not accept the newly
added focus-state pixels: native caret phases differ and require explicitly
paired captures. `year-units97/receipt.json` records210 targeted tests passing,
with zero failures, errors or skips. These are tests, not210 guest workflows.

## Defect discovery and limits

The preserved year75 baseline demonstrates repeat continuing after focus loss.
Intermediate harness failures and experiments remain preserved; explicit seat
capture experiments were reverted. The year93 diagnostic accessed a generic
GDK event incorrectly and interrupted harness cleanup. The isolated clock was
repaired and independently verified; year96 cleanup now restores it even if
input cleanup fails. These harness faults are not production defects or passing
acceptance evidence.

Remaining: pressed-arrow rendering, caret-on selection and matched new focus
pixels, all13 themes and independent color vectors, blink/repeat timing,
measured input/repaint latency and physical/fractional-viewer input. No speedup,
whole-control parity or complete applet delivery is claimed.
