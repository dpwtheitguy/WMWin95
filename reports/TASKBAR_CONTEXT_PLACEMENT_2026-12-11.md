# Taskbar context placement — 11 December 2026

User report: Properties popup feels misplaced when right-clicking the taskbar.
The caller forced the menu above the taskbar (bottom572 at800×600), whereas the
original taskbar popup clamps to the screen bottom600 and overlaps the bar.
At the right edge Windows flips the menu left of the pointer, rather than
sliding it to the screen's rightmost pixel. Original Properties uses ordinary
weight, a24px label origin and P&roperties; our first-row default bold treatment
and23px origin were wrong for this context.

## Independent original evidence

`tools/native/taskbar_context_probe.c` uses only scalar Win32 input/geometry
APIs, respecting SM_SWAPBUTTON; it does not change settings. A fresh FAT-media
completion marker prevents stale-output copies and premature ejection. Probe
binary/media, metadata and raw QMP images are private. Public geometry and hashes
are in `config/taskbar-context-reference-profiles.json`.

- OSR2.5 IE4, blank taskbar point200,587 → popup200,465,169,135.
- OSR2.5 IE4, clock point797,587 → popup628,448,169,152.
- OSR2.5 classic, blank taskbar point400,573 → popup400,491,149,109.

Classic and IE4 menu content/dimensions differ; no release/profile inheritance.
RTM/OSR1/Plus placement not accepted. Classic case0 was rejected because x200
hit My Computer's task button and opened its system menu. Classic case3 showed
blank context correctly, but the older probe recorded requested y600 rather
than the actual clamped pointer coordinate; case1 replaces it for acceptance.
The latest probe records GetCursorPos after SetCursorPos. Mouse-overlap also
contaminates part of the IE4 blank Properties row, so the cursor-free clock row
is used for its full169×17 pixel comparison, without a synthetic mask.

## Implementation and checks

Taskbar call sites use the actual cursor position and full screen bounds.
`cursor_popup_origin` implements the measured right-edge flip and vertical clamp.
Other StartContext consumers keep their previous behavior by default. Native
text origin/mnemonics and default-command weight are opt-in for this context;
blank Properties has no bold default, clock Adjust Date/Time does.

Six unit cases cover native coordinates, clock overflow, classic dimensions,
short-menu last-row alignment, wider/negative positions and unchanged consumers.
`dev/check_taskbar_stacking.py` exercises real pointer right-click, bottom-edge
placement and dismissal at96/120dpi; at96dpi its complete Properties row matches
native exactly. Evidence: `private/taskbar-delivery-20261211/context-native-row-final/report.json`.
Assembly testing caught a missing start_context.py in the first private candidate;
corrected before delivery (old TypeError capture retained, not accepted).

Current implementation retains a reduced context command list. Full Toolbars,
Cascade/Tile/Minimize All content and effects remain separate unfinished work;
this report accepts placement/Properties-row rendering only. No new VM build
with this context fix is accepted yet. The Properties Options work and release
progress are detailed in TASKBAR_FOCUS_COMPACT_PROGRESS_2026-12-11.md.
