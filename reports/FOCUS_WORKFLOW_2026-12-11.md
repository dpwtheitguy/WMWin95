# Focus workflow and taskbar delivery

The reusable focus skill is `skills/win95lx-focus/SKILL.md`; the installed host
skill links to this tracked directory. `docs/agents/focus-reviewer.md` is the
bounded independent reviewer assignment. One reviewer checked this workflow;
its physical-keyboard coverage finding was implemented before delivery.

## Repeatable gate

Run `make check-focus` for the small gate, or `make check-focus-extended` for
larger viewport and125% DPI coverage. Prepare the optional focus-qa dependencies
first. `dev/run_focus_checks.py` accepts a candidate source root and runtime,
owns isolated Xvfb children, times out per case, records source/harness hashes,
and invalidates a run if inputs change. It does not operate the user's VM.
Native assets remain private. New consumer controls require their own cases;
this is not a claim that all applet focus has been audited.

Actual evidence:

- `private/focus-gate-20261211-final/summary.json`: six extended cases pass.
- `private/focus-gate-20261211-physical-wrap/summary.json`: three quick cases pass,
  including the added physical Right/wrap tests; no changed inputs.
- `private/focus-gate-20261211-timeout-validation/summary.json`: deliberate
  0.05-second timeout exits unsuccessfully and leaves later cases not_tested.
- Thirteen taskbar unit tests pass with `PYTHONPATH=src python3 -m unittest
  discover -s tests -p 'test_taskbar*py' -q`.

Checks include physical tab/key input, selected versus focused tab, disabled
controls excluded from tab order, caption Close excluded, default/cancel,
mnemonics, pending preferences, Apply/persistence and write failure. Dock checks
cover foreign X11 overlap, native popups above dock, actual focus, virtual GDK
FocusIn, outside click once, hover leave, two peer docks and teardown.

Genuine defects fixed include a caption-Cancel tab-order collision, virtual
FocusIn dismissing a menu, closed X display queries, and a peer-dock restack
loop. These are recorded as specific regressions rather than general claims of
focus perfection.

## Final visible guest

Release `187535df83a6740f` is active in the visible development VM. Temporary
focus instrumentation was removed by activating this immutable release again.
`private/taskbar-delivery-20261211/reviewed-final-guest.json` records actual QMP
pointer/key input: context remains open after hover leave, Properties opens the
sheet, and Shift+Tab focuses the tab. The169x17 Properties row has zero pixel
differences from the independent IE4 native row. Both344x400 Options captures
have zero differences from the earlier independently native-matched sheets.
The raw current captures are `reviewed-final-context.png`,
`reviewed-final-options.png`, and `reviewed-final-tab-focus.png` in that folder.

Earlier actual guest effects/persistence evidence remains in
`guest-top-effects.json` and `guest-small-start.png`: Always on top changes
native-window overlap only on Apply; compact Start menu changes on Apply.
Both options are enabled. Defaults are restored (topmost on, compact off).
The Programs shortcut Add/Remove wizard and full taskbar context commands are
still incomplete; this delivery does not accept the whole applet.

Snapshot `taskbar-focus-accepted-20261212` is verified in
`private/taskbar-delivery-20261211/accepted-snapshot.json`.

## Scope and limitations

Prepared native configurations are OSR2.5 classic, IE4 and Plus. RTM/OSR1 are
not_tested; no evidence inheritance. Full Options equality is the named IE4
default state, not every preference combination/profile. Classic and Plus tab
strip comparisons are linked in the taskbar progress report; classic compact
menu differences remain separate work.

Broad checks were attempted and separated from this scoped gate. The broad
dirty-worktree theme import check fails because desktop_themes.py accesses
missing DesktopState width/height. That unrelated work is excluded from the
VM candidate. A subsequent unit invocation lacked PYTHONPATH; the corrected
scoped unit invocation above passes. Earlier fixture path assumptions and a
legacy recycle confirmation mock were corrected. Do not claim all check-ui
passes. Logs remain in `private/taskbar-suite-tools/`.

The process improvement is to reproduce one sequence, gate its small state
matrix, reuse unchanged native captures, then run dependent checks once.
Wall times are recorded per child in the summaries; these measure test runs,
not boot time or a universal UI latency claim.

## Follow-up started after user testing

User reported Properties incorrectly receiving a task button and requested
bottom-left initial placement with a small gap above Start. The follow-up opts
this sheet out of task enumeration via GTK skip-taskbar metadata and places its
first map at the lower left with a measured3px work-area gap. Fresh native opening and actual guest bounds now confirm this placement; see TASKBAR_FOLLOWUP_2026-12-11.md. Taskbar command geometry/controller unit cases are
added; real pointer, GTK effects and native comparisons remain pending.
