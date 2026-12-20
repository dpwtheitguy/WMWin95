# Date/Time read-only dropdown checkpoint — incomplete applet

Date/Time now reuses the existing owned `ComboPopup` input loop through a small
read-only selection protocol. It has no hidden GTK ComboBox or new runtime
registry. Date/Time owns its measured field bounds,12/15-row limits and setting
callbacks;the reusable popup owns the viewport,input grab,selection and cleanup.
WordPad keeps its default13-row editable list and unmodified focus styling.

The new `PropertyChoicePopup` supplies the measured read-only focus operation to
`ComboList.draw`. Its DC uses WindowText/Window;the border cannot be borrowed
from the closed ComboBox DC or selected solely by Plus profile. Glyph pixels on
the perimeter receive the operation too. The focus pattern is prepared outside
painting. The existing `ComboField` paints only the expanded **plain** field;
closed focused/inactive-field parity remains unaccepted.

## Native evidence and corrections

Independent classic,IE4 and Plus OSR2.5 captures use TIMEDATE.CPL4.0.0.950,
800×600×8,96DPI,English-US. Classic COMCTL32 is4.70.0.1146;IE4/Plus4.72.2106.4.
The existing sealed `native-states2` packet supplies three color vectors for
both open lists. New `native-readonly-input7`,`pointer8`,`keys9` and `keys10`
packets contain84 functional states across12 completed snapshot-restored jobs.
Every restoration has zero framebuffer differences,unchanged media and a
running reference. Original source,binary,metadata,image and media hashes bind
the evidence in `readonly-native-closure7.json`.

Implemented behavior matches the recorded cases:

- Month/zone field rectangles are(30,79,75,21)/(21,58,362,21),with12/15 rows.
- Keyboard changes commit immediately;Escape retains them. Page movement uses
  rows minus one;Home/End reach the endpoints. Enter closes the list,not the sheet.
- Space leaves a closed read-only field closed and does not close an open list.
  Alt+Up/Alt+Down close an open list without changing selection;F4 opens it.
- A field opens on mouse-down;one held press can drag into a row and release.
  Pointer hover remains pending until release. Native held captures avoid
  AttachThreadInput,which can reset button state. Their live cursor overlaps
  controls,so they are diagnostics,not staged pressed-state artwork.
- The first outside tab click dismisses without switching;the second switches.
  The owner stays visually active while the popup owns X11 keyboard input.
- Theme refresh preserves edits,selection,scroll and input ownership,and
  recomputes the physical anchor when caption metrics change.

## Exact pixels and actual guest input

| Check | Result |
| --- | --- |
| Initial generic editable-list renderer against native read-only lists |0/18 exact;7,902 differences |
| New prepared read-only popup renderer |18/18 exact;748,476 pixels |
| Final guest full popup,800/1280 |36/36 exact;1,496,952 pixels |
| Final guest expanded complete field |36/36 exact;165,186 pixels |
| Final guest active owner caption |36/36 exact;243,576 pixels |
| Targeted units |110 pass;1 unavailable independent-private-fixture skip;13 new tests |
| Live theme changes with popup open |78 cases across13 presets,3 consumer profiles,2 guest sizes |

All component comparisons are unmasked. The final context matrix explicitly
records en_US.UTF-8,256-Color preference1,actual24-bit X11 output,96DPI,fonts,
metrics,popup and owner bounds,real X11 input focus and inherited cursor state.
The original bitmap-font SHA256 is
`b025245ebc5dca6592eaa09883fc96ad42ea8235221dbc585880f39b2487ef1a`.
Window origin is forced to the matched110,110,not accepted as natural placement.
The1280 case compares fixed controls to native800,not native1280 or physical
8-bit/DPI behavior. Full-owner diagnostics remain failing and are preserved;
pending Apply/preview values,calendar/clock and existing control gaps differ.

Two final main jobs and two peer jobs use actual XTest pointer/keys. The peer
focus transition is requested through GDK and verified against actual X11 focus;
it is not a physical outside-peer click replay test. The jobs verify
keyboard/held selection,Space/Alt arrows,Page Up/Down,Enter,F4,Pacific Tab and
Ctrl+Tab,first-click dismissal,thumb dragging to the maximum,peer focus without
reactivating the old owner,and direct-popup/parent destruction. Callback and
appearance-listener cleanup,clock-timer removal and the seeded preference file
are checked. No Date/Time backend Apply or system clock/timezone write occurs.

An old frozen source5 guest reproduces the wrong Space/Alt-arrow behavior in
all three consumer profiles. That fixture exits successfully **because the
expected native discrepancies occur**,not because its behavior is accepted.
A separate method-level teardown counterexample exposes a late Tab accessing a
detached owner;the guard now returns before using it. This does not claim a
spontaneous physical-input crash was reproduced.

Final source7 archive SHA256:
`ed0bd60ee8cd5388223ab63506c4ac656e7cfa35cb02f0292df7edf63ccf2f26`.
All212 runtime source files and the unchanged3,107-file/3,106-record asset bundle
are verified before/after owned guest runs. The independently built ABI1
accelerator remains pinned separately from installedV38. Main datasets are
`evidence-readonly7*`,`evidence-readonly-peer8*`,`evidence-readonly-context10*`;
the compact public index is `config/datetime-readonly-popup-reference.json`.

## Performance and process findings

Theme Apply median/max is5.387/11.001ms at800 and5.738/11.317ms at1280.
The combined owner-plus-popup warm-paint batch median/max is2.260/2.963ms and
2.304/3.411ms. All780 paint pairs prohibit file reads. These concurrent isolated
measurements are not click latency,a paired speedup,zero overhead or hardware/
boot acceptance. The popup adds no polling or animation timer.

Intermediate source3/5 successes are retained separately;final-source acceptance
uses source7. The first explicit-context actor failed compilation due to a
duplicated metadata keyword;the corrected smaller actor is precompiled before
upload. One export used an incorrect output prefix and one comparison ran before
its evidence download. These are preserved harness failures,not product defects
or reasons to restart completed jobs. Future generated actors need compile and
input-file preflight before launching a full matrix.

## Remaining work

Date/Time and the complete ComboBox are **not complete**. Closed focus/activation
rendering,pressed-arrow art,repeat/wheel/typeahead/full modifier behavior,
calendar/clock/zone-label geometry,natural placement,native all-theme/font/metric
variants,effects/persistence/errors and physical-device/scaling gates remain open.
The native Tab destination skips the daylight control for India but visits it
for Pacific;per-zone availability and the corresponding Linux behavior/Tab order
need implementation and their own evidence. Missing RTM/OSR1 evidence remains
not_tested. The visibleV38 and unsaved user work were not replaced.
