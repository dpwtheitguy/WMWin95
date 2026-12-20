# Date/Time daylight controls — scoped candidate validation

Historical f3cb4e8 checkpoint. Subsequent enabled-base/mnemonic work is in
DATETIME_DAYLIGHT_MNEMONIC_AND_CHECKED_THEME_2026-12-20.md.

The candidate now disables the original daylight checkbox for the measured26
non-DST entries, skips it in Tab order, ignores disabled pointer/command input,
and retains the checked or unchecked global preference across zone selection.
Keyboard-accessible F1 Help includes a concrete explanation. Existing non-native
Linux zone entries keep their earlier enabled behavior; that extension is not
native-profile acceptance. Actual conversion continues to use current ZoneInfo,
not obsolete1995 transition rules.

## Implementation and setup

`stage_control_panel_assets.parse_native_timezone_registry` validates all52
original identities, exact44-byte TZI data, signed biases, paired valid transition
months and unique labels. The setup-only producer emits schema2 capability data
in the existing native-timezones.json. Runtime validates identity/zone/offset/
ordering/capability types. Missing legacy capability metadata requires restaging;
there is no filename/label/offset guess or click-time asset preparation. Existing
private START.REG and current Python/GTK/Cairo dependencies suffice; inventory and
cache closure were updated. No new package,service or architecture is needed.

The new shared `draw_unfocused_check_box` has an explicit limited contract.
Only its disabled path is integrated into Date/Time. Enabled/focused behavior
retains its earlier implementation and is not accepted by this change.
Independent contrasting native colors establish enabled WindowText ink and
disabled ButtonShadow ink with ButtonHilight emboss;GrayText is not a substitute.
The native control is363×16 at logical(21,277),with a13px checkbox.

## Evidence

All evidence below is under private/datetime-theme-20261220:

- `native-daylight11/registry-ui-comparison.json`:156 actual selections across
  the three prepared OSR2.5 references;26 enabled/26 disabled each,zero TZI/UI
  disagreements. No inheritance to RTM/retailSP1/OSR1.
- `native-daylight13/verified-states.json`:72 additional source/build/image-bound
  states across classic/IE4/Plus,stock and two contrasting vectors. Includes
  checked/unchecked,enabled/disabled,Tab and actual disabled clicks. Each lease
  restored0 framebuffer differences,unchanged media and a running final guest.
- `native-daylight13/gate3/result.json`:54 complete unfocused363×16 controls,
  313632 compared pixels,0 differences,no masks.18 enabled-focused states are
  outside this helper's contract,not silently passed.
- `native-daylight13/gate2/result.json`:focused candidate still fails18 states
  with9720 differing border pixels. Preserve this failed gate. In particular,
  prepared Plus brush behavior must not become an invented Plus-only causal rule.
- `evidence-daylight14` and `evidence-daylight14-large`:actual Shell accessory
  entry and XTest dropdown selection,Tab,Space,disabled clicks,command guard,
  preference retention,live color changes and Cancel at800×600 and1280×720.
  Each run has6 input scenarios and18 captures.12 input scenarios passed across
  both sizes. No actual clock/timezone Apply or physical-session effects tested.
- `daylight-guest-gate14/result.json`:all36 actual guest disabled-checkbox crops
  match their independent original profile/vector/check state:209088 pixels,
  0 differences,no masks. Fixed96dpi controls on24bit Linux/software256 display
  are compared to native800×600×8;this is not physical8bit or DPI acceptance.
- `daylight-units14/receipt.json`:93 targeted tests pass,0 failures/errors/skips;
  10 new tests cover catalog corruption/misallocation and applet state/focus.
- `daylight-old14.json`:actual frozen source-readonly7 action/focus methods
  reproduce disabled Tab inclusion and unwanted toggling for both preferences.
  This is method-level old-code evidence,not an old physical guest reproduction.
- `daylight-assets14-receipt.json`:catalog independently reproduced twice and
  checked against156 native states;complete3107-file/3106-record bundle passes.
  Only native-timezones.json and manifest.json differ from qualified frame-assets2;
  the other3105 files remain byte/mode equal. Guest checks validate source/assets
  before and after the two jobs.
- `build-daylight14.json` and `daylight-source-final14.json`:213 frozen source
  files,including separately verified palette ABI1 engine;current Python source
  bytes match. Frozen files normalize modes to0644;host modes can differ.

## Performance and remaining work

The two concurrent isolated jobs each measured100 warm draws per profile.
Six averages range0.817–1.012ms,with read_bytes/read_text forbidden during all600
paints. This is a warm drawing measurement,not input latency,a paired speedup,
a zero-cost claim,physical hardware timing or boot performance.

The first native-daylight12 probe incorrectly looked for a tab-page child on
the outer sheet;it failed before collecting states. All3 references restored
exactly. The corrected13 probe enumerates the visible checkbox and sends combo
notifications to the actual control parent. The failed probe evidence is kept.

This is a validated candidate,not a new visible VM release or complete applet.
The user's V38 and unsaved work remain untouched. Remaining work includes
checkbox focus brush/history and mnemonics/pressed states,all13 preset/font and
scaling checks,closed combo focus/inactive fields,calendar/clock/year limits,
full zone names,actual Apply/persistence/backend errors and whole-window gates.
