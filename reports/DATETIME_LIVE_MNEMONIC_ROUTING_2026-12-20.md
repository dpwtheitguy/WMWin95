# Date/Time live mnemonic routing and Date-group focus

The previous mnemonic wiring depended on the shortcut table built by the last
paint. The controlled guest reproduction caught three failures:after changing
to a non-DST zone,Alt+D moved focus to the disabled checkbox;after changing to a
DST zone,it failed to activate the newly enabled checkbox;after a tab change,it
could route to a hidden checkbox instead of the Date group.

DateTimeWindow.key now resolves Alt+D from the current tab and pending zone.
On Time Zone it focuses/toggles only when enabled. On Date & Time it focuses
the month field without opening its list or toggling the hidden checkbox.
Tab changes also clear the stale daylight mnemonic immediately. No shared
PropertySheet dispatcher or drawing implementation was changed.

## Original and regression evidence

Private evidence is under private/datetime-theme-20261220:

- `native-daylight24/verified-states.json`:27 current native states,9 per prepared
  OSR2.5 classic/IE4/Plus configuration,with source/build/image/metadata hashes.
  Year edit706 followed by Alt+D focuses month716. On the disabled Time Zone
  page,focus remains101 and check1 is retained. All3 native captures independently
  completed and restored0 framebuffer differences,identical media and running
  VMs. The outer orchestration exited143 after reporting all3 completions;the
  verifier uses each sealed capture/restore record,not wrapper success. No retry
  replaced those completed captures. RTM/OSR1 evidence is still not_tested.
- `evidence-daylight-stale24`:initial12-scenario old-code reproduction.
  `evidence-daylight-stale26-old`:expanded paired15-scenario old-code reproduction
  at800×600. Both have expected_fixed=false:successful harness completion means
  the desired behavior failed as expected,not feature acceptance.
- `evidence-daylight25` and `evidence-daylight25-large`:the same expanded actor
  with expected_fixed=true passes15 scenarios per size (30 total) at800×600 and
 1280×720. Each profile tests enabling/disabling with both preferences plus the
  Date group. Real XTest Alt+D/Tab/Ctrl+Tab are delivered while Gdk.Window updates
  are frozen;an actual draw-count assertion proves no intervening repaint.
  Zone/check transitions are controlled calibration. This demonstrates prepaint
  dispatch under owned X11 input,not ordinary physical-user timing or hardware.
- `daylight-units25/receipt.json`:100 targeted tests pass,0 failures/errors/skips.
  Four new regressions cover stale enabled mapping,missing enabled mapping,
  Date-group focus without hidden toggling,and synchronous stale-map clearing.
- `build-daylight25.json`,`daylight-source-final25.json`:213 frozen source files;
  only apps/datetime.py changes from source22,only key/tab_changed methods differ.
  Drawing AST is identical. Current Python bytes match the tested snapshot.
  Source/assets and complete3107-file/3106-record bundle provenance were checked
  before and after guest work;no new dependency,service,architecture or asset.

Normal native behavior was measured in the original. Guest deterministic races
are intentionally held-frame stress cases,not a claim that the original was
internally held in the same way. Existing100-test total includes previous tests;
do not add it to the old96-test total. Likewise12 initial old cases overlap the
expanded15 baseline. Captures after thaw and Date-group focus are preserved
with actual owner focus,locale,DPI,colors/fonts and screen dimensions.

## Scope and follow-up

This is functional input evidence,not new full pixel acceptance. The previous
source22 unfocused checkbox pixel packet remains its own scoped historical
checkpoint;unchanged rendering code is not a new all-state screenshot pass.
Focused-border,pressed-state,full modifier/audio,all-preset/font/DPI/physical
scaling and whole-applet backend acceptance remain incomplete. No real system
clock/timezone Apply was performed. The user's visible V38 and unsaved work
remain untouched.

A useful next original observation is Static723 in native24 G00:it still reads
"Current time zone:  Pacific Standard Time" after selecting pending India37.
Measure applied-versus-pending label/clock preview behavior before changing the
current app's pending-zone abbreviation. Full native names,calendar/clock,
year bounds,actual Apply/persistence/errors and complete focused visuals remain
on the Date/Time plan.

The initial generated stress actor failed compile preflight and was not uploaded;
a corrected,compiled actor was used. Harness failures are not product defects.
