# Taskbar, picker associations and menu input — 10 December 2026

## Delivered increment, not a complete taskbar applet

Release `d0972c682aa6409a` contains:

- Common native file-picker DEB setup icons, target-specific shortcut icons and
  arrow overlays. Folder and Notepad native16px art is retained. Desktop/Explorer
  and the picker share `shell/file_associations.py`; images are cached by type
  and scaled with nearest-neighbor only when no16px source exists.
- Explorer/My Computer open menus switch immediately across File/Edit/View/Go/
  Favorites/Help when hovering headings. Press-drag-release executes one enabled
  command on release. Repeated heading clicks close; disabled rows stay inert;
  outside clicks dismiss. GTK's additional double/triple-press events no longer
  toggle the heading a second time. The popup is cleared before invoking a modal.
- Right-click taskbar → Properties. The minimal context menu opens above the bar.
  Start→Settings includes Control Panel, Printers and Taskbar & Start Menu… in
  the observed IE4 order; Folder Options and Active Desktop stay unavailable.
- Taskbar Properties: Show Clock and Auto hide have real effects, Apply/Cancel,
  persisted options and disabled unchanged Apply. Auto-hide leaves a2px reveal
  strip, hides after500ms away, and holds visible while a shell menu/button is
  active. Pointer motion at the edge reveals immediately; a100ms fallback poll
  also observes pointer moves over accessory windows. The poll does no file I/O.
- Single clock click does not launch an applet; double-click opens Date/Time.
  Clock right-click offers Adjust Date/Time and taskbar Properties.
- Start Menu Programs has working Advanced (opens Programs in Explorer) and
  Clear Documents (clears history under its lock, preserves actual documents).

## Explicit remaining work

This applet is incomplete. Always on top and small Start menu icons are disabled
with accessible reasons; they are software work, not hardware limitations.
Dedicated stacking across native GTK windows, compact-menu metrics, the native
Add/Remove Shortcut wizard, complete taskbar/window context commands, docking to
all edges, resizing and taskbar drag interactions remain. The current minimal
context menu is not a full native menu. The full Properties frame/tab geometry,
preview states and keyboard/drag tolerances still require native pixel acceptance.
Do not treat these working controls as delivery of the entire user request.

The Programs tab uses classic static group artwork; that does not inherit IE4 or
Plus acceptance. The Options preview uses separately captured IE4 art. Dynamic
preview state and synthetic outer frame are not claimed pixel-identical.

## Evidence

Native captures preserved under `private/setup-wizard-qa/`:
`classic-taskbar-before.png`, `classic-taskbar-interior.png`,
`ie4-taskbar-interior.png`. `private/taskbar-qa/ie4-settings-expanded.png` shows
Control Panel, Printers, Taskbar & Start Menu…, Folder Options…, Active Desktop.
These are prepared OSR2.5 configurations; RTM/OSR1/Plus parity is not established.
The native classic13×13 checkbox artwork independently matches at window-relative
(34,226)/(34,257)/(34,288)/(34,319); the checked/unchecked crops are reused.

Actual guest screenshots under `private/taskbar-qa/`:

- `guest-picker-icons.png`: real Add/Remove Open picker, DEBs and drive shortcuts.
- `guest-context-abovebar.png`: real taskbar Properties context entry.
- `guest-hidden-fixed.png` and `guest-revealed-fixed.png`: actual hide/reveal.
- `guest-clock-off.png`: Show Clock unchecked/applied, live tray reclaimed.
- `guest-clock-doubleclick.png`: actual Date/Time applet opened by double-click.
- `guest-hover-edit-correct.png`: File clicked, pointer moved to Edit without click,
  Edit popup opened. Its contents are the preexisting simplified Edit profile;
  this input fix does not accept full Edit-menu command parity.

## Validation and genuine defects

Five association tests, seven taskbar/model/history/Settings tests, existing
23 Explorer model tests,10 shell tests,2 recent-doc tests and2 Start-placement
checks pass. The physical XTest menu fixture passes at800×600,1280×1024 and
120dpi on an800×600 physical display. It covers six hover switches, held traversal,
one activation on release, heading toggle, disabled item and outside dismissal.
Taskbar fixtures at both sizes exercise Apply/Cancel/persistence, clock click
classification, Advanced and history effects. Those property-fixture actions are
model/controller calls; actual guest pointer checks separately establish visible
clock and auto-hide effects. No native pixel acceptance is inferred from them.

File-picker fixtures at both sizes compare the full DEB16px asset exactly, retain
folders and distinguish shortcuts. The existing Open/Save native-region and file
operation harness passes. Existing My Computer checks report zero differences in
their named File-menu, toolbar, Web View and icon regions, with11 interaction
checks; this is regional regression, not whole-taskbar acceptance.

Defects corrected during discovery:

1. The picker assigned Notepad artwork to every file, including DEBs/shortcuts.
2. GDK double-press notifications could toggle an already toggled heading again.
3. Menu commands ran on press instead of release; hover did not switch headings.
4. Taskbar popup placement overlapped the bar; it is now anchored above it.
5. GDK get_pointer() may return a child-window field. Reading index2 mistook
   Y=300 for held-button modifiers, preventing auto-hide. Read the final mask;
   a regression exercises both tuple shapes. Scale pointer Y before edge tests.

No overall performance improvement is claimed. Root appearance/palette/wireless
and recycle work already in the worktree was preserved and excluded from this
increment's guest candidate and eventual scoped commit.

Final delivery includes the native Programs-tab group artwork and explicit disabled Add/Remove Shortcut controls. Only the affected regression harnesses were run; the entire unrelated make check-ui suite was not rerun.

A final Programs-tab visual inspection found native baked-in button shadow slivers
outside the replacement live buttons. The renderer now clears the complete old
button bands before painting live controls; a pixel regression samples the old
right edges so this cannot pass on text-only comparisons. This does not accept
the complete property sheet's geometry.

A clock capture also exposes disagreement between tray and Date/Time display time zones. Clock input/visibility acceptance does not accept timezone synchronization; investigate saved preferences versus the applied system zone next.
