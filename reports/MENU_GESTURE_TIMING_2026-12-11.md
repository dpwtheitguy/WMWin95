# Explorer menu gesture timing — 11 December 2026

Fixed a reproduced input/render race, without changing menu artwork. Opening or
switching a heading previously installed hit targets only during repaint. A held
press→heading traversal→command release delivered before repaint lost the command.
Targets now come immediately from the same popup renderer on a clipped 1×1 Cairo
surface. Prior popup targets are removed before replacing the menu. No desktop
repaint, filesystem access, timer or polling loop was added to menu tracking.

## Evidence and scope

`dev/check_menu_pointer.py` adds a deterministic no-repaint event sequence. It
failed before the correction with “Held release before redraw lost the selected
command” and passes afterwards. The additional sequence calls real handlers
without pumping GTK; it is distinct from the fixture's physical XTest gestures.
Physical checks cover six heading hover switches, a held traversal with one
command on release, repeated-heading close, disabled rows and outside dismissal.

Reports: `private/menu-gesture-20261211-fixed/report.json` (800×600),
`private/menu-gesture-20261211-large/report.json` (1280×1024), and
`private/menu-gesture-20261211-120/report.json` (800×600 physical, 640×480 logical).
`private/menu-gesture-20261211-computer/report.json` retains zero differences in
12 existing named native IE4 regions and 11 existing interaction checks. These
sealed native captures establish only their recorded OSR2.5/IE4 states; no new
classic, Plus, RTM or OSR1 interaction acceptance is claimed. Full menu command
content parity and other applications' menu implementations remain separate work.
The complete repository-wide check-ui suite was not rerun for this bounded fix.

Guest release `1a1576b59e47281a` clones `d0972c682aa6409a`, replacing only the two
menu timing code blocks. The visible desktop was restarted; no editor was open.
QMP pointer events establish File click→hover Edit, and File held→Help→About
release. Actual screenshots are `private/menu-gesture-delivery-20261211/guest-hover-edit.png`,
`guest-held-help-open.png`, and `guest-held-help-release.png`. The modal opens after
the menu closes. The earlier `guest-held-help.png` is an unsuccessful sequence
starting from an already-open menu and is preserved, not acceptance evidence.

No runtime dependency or asset changes. Full reference timing/performance
measurement and remaining Taskbar Properties work are not accepted by this fix.

Delivery audit caught a scoped staging error: the first candidate omitted the
popup hit-boundary reset. Corrected before final delivery; final source fixture
passes in `private/menu-gesture-20261211-delivered-source/report.json`. Final
guest captures are `verified-hover-edit.png`, `final-held-open.png`, and
`final-held-release.png` in the delivery directory. Other attempts remain
non-acceptance evidence. The guest held traversal includes100ms observation
intervals; the no-repaint race is established by the deterministic handler test.
