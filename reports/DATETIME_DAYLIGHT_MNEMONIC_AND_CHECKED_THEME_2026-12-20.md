# Date/Time daylight mnemonic and checked-theme correction

The candidate registers Alt+D through the shared property-sheet mnemonic routing
only while the daylight checkbox is enabled. It focuses and toggles once;when
disabled it does not change focus or preference. The existing unavailable-zone
command guard remains in place.

A discovery pass also found the enabled checked control's quarantined8×8 bitmap
patch stayed stock black/white under custom colors. Date/Time now redraws the
complete checked/unchecked,enabled/disabled base using the already measured
shared checkbox renderer. Focus decoration remains separate and unimplemented;
this does not accept a full focused control or the entire applet.

## Native,unit and guest evidence

Evidence below is under private/datetime-theme-20261220:

- `native-daylight19/verified-states.json`:15 independently captured original
  states,5 in each prepared classic/IE4/Plus OSR2.5 reference. Alt+D focuses100 and
  unchecks;Space checks;selecting India disables without clearing;Alt+D then
  preserves combo focus101 and check1. All3 leases restored exact pixels/media
  and running state. This is not RTM/retailSP1/OSR1 evidence.
- `daylight-old-mnemonic20.json`:the actual frozen old draw_content method lacks
  the enabled mnemonic registration. Method-level evidence,not old physical input.
- `daylight-units22/receipt.json`:96 targeted tests pass,0 failures/errors/skips.
  Three tests added since the93-test checkpoint cover shared mnemonic dispatch,
  absent disabled routing/reason,and checked-base repaint delegation.
- `evidence-daylight22` and `evidence-daylight22-large`:12 latest actual owned
  XTest scenarios across800×600 and1280×720 pass,including enabled/disabled Alt+D,
  Space,Tab,zone changes,ignored disabled clicks,retention and Cancel. Earlier
 20/21 jobs repeat parts of this matrix;do not sum overlapping scenarios.
- `daylight-guest-gate22/result.json`:72 complete unfocused363×16 controls in
  actual guest captures—both check states,both availability states,stock/two
  contrasting vectors,three profiles,two sizes—compare418176 pixels with0
  differences and no masks. Enabled render-case zone changes are controlled QA
  calibration;the keyboard/pointer zone workflows are tested separately.
- `daylight-enabled-focus21/result.json`:pre-correction diagnostic6324 differing
  pixels across12 full focused controls,including64 non-border pixels per checked
  custom-color case. `daylight-enabled-focus22/result.json` retains all12 failing
  full-control comparisons,now5940 differences entirely on native focus borders.
  No focus border is masked or accepted.
- `daylight-checked-patch22.json`:old/new actual crops differ by exactly64 corrected
  pixels in each of6 affected checked captures (384 total);the other6 captures
  remain bytewise pixel equal. Both full diagnostic outputs remain preserved.
- `build-daylight22.json`,`daylight-source-final22.json`:213-file frozen source
  candidate,Python bytes equal to the current checkout;palette ABI1 verified.
  Source/3107-file asset inventories and complete internal provenance were checked
  before/after guest jobs. Existing schema2 catalog bundle is unchanged;no new
  runtime package,service,architecture or private asset input was introduced.

Native remains800×600×8 at96dpi/English1033. Linux uses24bit X11 with software256
color realization and96dpi/en_US context. Larger Linux comparison is a fixed-
control comparison,not independent native larger-mode,physical8bit or DPI proof.
The user's visible V38 and unsaved work remain untouched;this is source/candidate
validation,not a new visible release.

## Performance and unresolved work

Six100-paint samples averaged0.793–0.894ms in the two concurrent isolated jobs,
with read_bytes/read_text forbidden for all600 samples. These warm disabled-
state full-sheet paints do not measure cold startup,input latency,enabled-state
performance separately,a paired speedup,physical hardware or boot performance.

The native focus investigation is recorded in
NATIVE_FOCUS_PATTERN_REALIZATION_2026-12-20.md. A Plus-only dotted-focus rule is
not justified by its observed history-dependent operation. Focused borders,
pressed states,all13 preset fonts/metrics and scaling still need acceptance.
Date/Time also retains calendar/clock/year-range/full-zone-label gaps and needs
actual privileged Apply,persistence,failure recovery and whole-window validation.
A working subset remains incomplete.
