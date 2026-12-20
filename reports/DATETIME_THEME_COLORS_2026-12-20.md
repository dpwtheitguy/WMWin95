# Date/Time dynamic theme colors — incomplete applet

## Closed-field follow-up: integration held

The candidate `control_panel/combo_field.py` draws a complete bounded read-only
field, using shared scrollbar-face bevels, semantic colors and a caller-supplied
prepared focus pattern. It is intentionally not connected to Date/Time yet.
This is a candidate building block, not a completed ComboBox or applet.

The native month outer field is75×21, not the current74×21 hit rectangle.
The time-zone field is362×21 at(21,58); its popup shows15 rows, not the current
ChoicePopup default12. Month shows12. The native year spinner reports1980–2099.
Native open-list captures also show the first outside tab click dismissing the
list while retaining the existing tab. These are concrete remaining functional
and geometry defects; the new renderer does not itself correct their handlers.

`native-states2` supplies90 captures across the three prepared profiles, three
color vectors, both pages and focused/tab-focused/inactive/open/outside-click
states. Four follow-up packets supply42 stock-color focus-history diagnostics.
All11 capture jobs finished, restored their original snapshots with zero pixel
differences and unchanged media, and left their references running. Raw source,
binary, metadata, screenshot and media hashes were verified in
`private/datetime-theme-20261220/combo-native-closure1.json`.

The unmasked full-field candidate comparison is **69/72 exact** over330,372
pixels. The three failures are353 perimeter pixels each in the Plus time-zone
focused field. No exception mask or per-image expected-style override makes
these pass. `closed-gate1` and the repeated `closed-gate2` retain all failures.

The initial profile-only focus hypothesis was contradicted by native input
history. In `native-focus-cause5`, peer activation/re-entry changes the Plus
time-zone border from dotted to solid. The repeated `native-focus-cause6`
instead retains a dotted zone border immediately after re-entry, then shows a
solid month border; reapplying identical system colors restores dotted output.
Classic/IE4 remained solid in the recorded diagnostics. This identifies a
native state/history discrepancy, **not** a qualified activation-only rule.
Do not implement a hardcoded Plus/time-zone exception from these screenshots.

Ten new unit tests cover native field/selection geometry, invalid bounds,
open versus closed selection, live color reads, label/arrow/outer clipping,
paint clip restoration on failure, prepared-focus ownership, selection-color
device-index operations and cached preparation. The targeted host suites total
54 passes and one unavailable independent-private-fixture skip. An initial
Date/Time discovery invocation lacked PYTHONPATH; rerunning with the production
source path passes all13 Date/Time units. These are not new guest-input or
performance acceptance. No runtime dependency, asset extraction, visible guest
deployment or whole-applet acceptance was added in this follow-up.

The compact public record is `config/datetime-combo-reference.json`. Next work
must close the static-frame/weekday-header color failures and qualify the combo
focus lifetime, then integrate and validate real popup/keyboard/pointer effects.
Native RTM/OSR1 and other missing release evidence remains not_tested.

Date/Time now paints its dynamic month/year/calendar/time fields, time-zone selector, unchecked daylight box, clock face and time-zone-description background through semantic system colors. The calendar's selected day uses **ActiveTitle/TitleText**, rather than Hilight/HilightText. This distinction was measured in the originals; the same default blue did not identify the role.

The static captured frame is still unconverted. Its weekday header should use InactiveTitle/InactiveTitleText and remains a demonstrated failure. This checkpoint is source-only and holds user-VM promotion; visible V38 and unsaved user work remain unchanged. Date/Time, Themes and whole Control Panel parity are not complete.

## Independent original evidence

`private/datetime-theme-20261220/` contains the new raw reference packet. Each prepared classic, IE4 and Plus reference supplies both tabs in its initial colors and two independent25-role VGA color vectors:18 native full-screen captures. They record actual child classes, IDs, visibility, font requests, selected combo rows, check states, focus, system colors, NCM, locale, depth, clock value and component versions. Tab selection is read back before emitting each state. The probe does not Apply a date/time/time-zone change. Colors and VM state are restored; all three restores have0 framebuffer differences and unchanged attached media.

All are OSR2.5 configurations at800×600,8-bit,96DPI,English-US. All use TIMEDATE.CPL4.0.0.950. Classic uses COMCTL32.DLL4.70.0.1146; IE4 and Plus use4.72.2106.4. Equal CPL versions do not establish RTM/OSR1 parity. `config/datetime-color-reference.json` pins69 original evidence/build/analysis files and records the three profiles separately.

Two-vector pixel analysis establishes Window/WindowText for plain year/calendar/time fields and the current-zone description text, Hilight/HilightText for focused month/time-zone combos, ButtonFace for clock/dialog backgrounds, ActiveTitle/TitleText for the selected calendar day, and InactiveTitle/InactiveTitleText for its weekday header. Native captures do not yet qualify every focused time-edit state, clock-hand operation, control fringe or glyph origin.

## Guest regression and actual input

Candidate packet SHA256 `a2dba9a068bc50f39d96eeb58506274519b03d9793f35d921ac239a5a6cafb6a`;210 source files. Only `win95lx/apps/datetime.py` changes from source33. The unchanged3,101-file/3,100-record asset bundle validates its complete inventory and internal provenance. Manifest SHA256 remains `576f59fd55893aeed4ae9ef2269b9182e8024e48f7b997384a9054412ab4301d`. ABI1 accelerator identity is recorded per GUI job, SHA256 `78b964e8af37e5882da2bf734b22fab02fa762a8df222c0361e511b37418d8d4`.

The ordinary shell launcher creates Date/Time in owned UID1001 guest displays. Actual XTest pointer/keys select the year, increment it, return focus with Shift+Tab, switch tabs, toggle daylight policy and Cancel. Controlled ThemeController Apply preserves pending/applied date preferences, edited value, focus and segment. Cancel closes the sheet, removes its timer and writes no Date/Time preference file. These checks do not accept actual system-clock/time-zone writes; only ThemeController appearance providers are applied here.

| Evidence | Result |
| --- | --- |
| Old source33,800 background-region baseline |0/36 pass;2,334 differing pixels |
| Candidate,800 background regions |36/36 pass;2,334 pixels,0 differences |
| Candidate,1280 background regions |36/36 pass;2,334 pixels,0 differences |
| Unconverted weekday-header strips |6 failures/900 pixels per size;still open |
| Preset propagation/live-state |13 full color/font/metric presets ×3 consumer profiles ×2 sizes =78 cases pass |
| Unit tests |13 pass,including4 new native-role regressions |

These are six small **empty-background regions**, not complete fields or whole-window pixel passes. `region-gate3/result.json` preserves every named comparison and the failing header strips, without masks. Larger guest cases compare fixed controls to native800 references, with recorded caption/body offset; they do not accept native1280 or hardware/DPI scaling. The78 preset cases establish actual application/state retention and captured renderings, not native all13-preset glyph/font/metric parity. There are102 final full-window screenshots across both guest sizes; their whole-app appearance remains unaccepted.

The first region probe, `region-gate1`, also crossed a native clock second hand in one state, yielding8 differences per size. That diagnostic is preserved. The later named clock-background box is independently empty in every original capture, leaving clock-hand shape/timing/color acceptance explicitly open. No pixel mask or clock-accuracy claim was introduced.

Private exports: `baseline1-evidence.tar`, `candidate2-evidence.tar`, `candidate2-large-evidence.tar`;baseline sealed in `exports1.json`,final candidates in `exports2.json`. The old-source actor deliberately records expected failures; its exit0 means fixture completion, not native acceptance. Candidate terminal receipts are0, with complete source/assets checked before and after each run. The point-only checks and wider background checks are separate evidence.

## Controlled performance

Across39 preset/profile cases per size, controller Apply median/max is1.790/3.800ms at800 and1.713/3.698ms at1280. Median guarded10-paint batch averages are0.867/0.884ms; largest batch averages1.263/1.117ms. All780 guarded warm paints forbid Path.read_bytes/read_text. No new preparation, package installation or asset extraction occurs in paint/click handlers. Both owned GUI jobs ran concurrently while reference VMs remained running. These are controlled batch/apply timings, not a before/after improvement, worst-frame/interactive latency, total CPU or boot-speed acceptance.

## Remaining work before delivery/completion

Migrate both static frame tabs through source-bound native role maps, including weekday header, arrows, group frames, world-map surround and checkbox bevels. Qualify selected control fringes and text origins, clock hands/shading/timing, current-zone full standard/daylight names (the existing abbreviation differs from native wording), and map highlight changes. Independently check focused time segments and the full native keyboard/range behavior. Then run matched complete-window comparisons, already-open/fresh/reopened and Apply/Cancel/persistence/failure checks, all13 native preset conditions where available, larger native resolutions and physical viewer/DPI input. Actual clock/time-zone effects need their protected guest acceptance path; this theme fixture never changes the host or guest clock.

Add/Remove's Dangerous Creatures focus border remains open separately: saved native evidence shows different middle device-palette entries per reference configuration. No fixed RGB substitute or borrowed whole palette was added. Continue Date/Time frame migration before moving to another applet.


Local visual evidence for the deliberate contrasting first vector: [old source33](/home/dwilson/Documents/Windows95/private/datetime-theme-20261220/evidence-baseline1/capture/plus-first-date.png), [dynamic-color candidate](/home/dwilson/Documents/Windows95/private/datetime-theme-20261220/evidence-candidate1/capture/plus-first-date.png), [original Plus reference](/home/dwilson/Documents/Windows95/private/datetime-theme-20261220/plus-colors1/state-s10.png). The candidate's gray static header/frame and unfinished clock hands are visible; these images must not be described as identical complete windows.


The final candidate2 actor repeats the unchanged source1 checks and additionally records actual root geometry/depth, GDK/Xft DPI, Python locale, per-capture fonts/metrics/colors and X11 input-focus owner. All102 recorded frames have the actual Date/Time focus XID and active owner; screens are800×600/1280×720,24-bit X11,96DPI. Native references remain8-bit English-US; Linux LC_TIME is C with English labels. The VGA color-region checks do not accept locale/glyph equivalence, physical8-bit display operation or mode-specific quantization behavior. The palette preference was not separately recorded in this actor, so those wider mode claims remain untested. `runtime-versions.txt` records the actual installed GTK/Cairo/Pango/GI versions; no packages were installed or changed.

A private provisional static-frame analysis (`provisional-frames1/report.json`) finds zero source mismatches across all six profile/tab frames. Classic and IE4 have no changed unclassified pixels after excluding the dynamic overlays. Plus retains8 unclassified pixels on Date/Time and353 on Time Zone. These are investigation results, not accepted/generated runtime frame assets. Keep separate profile planes and resolve those operations before publishing a complete frame migration.


Further analysis locates the Plus exceptions entirely on the focused combo fringes:8 pixels at the month field's right edge and353 on the time-zone selection border. All share the stock-yellow→first-vector-olive→second-vector-maroon sequence. The captured device palettes support the candidate Hilight-index XOR HilightText-index operation:4 XOR255=251,253 XOR254=3,and254 XOR255=1. RGB XOR and a single fixed palette index do not reproduce that sequence. `focus-operation1.json` preserves the derivation. This does not accept dynamic focus rendering: complete client bounds,selected/unselected/inactive/fresh behavior and consumer integration remain required. It also does not change Add/Remove's different DC-brush qualification.
