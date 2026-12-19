# Win95LX focus reviewer

Review only the assigned focus or input boundary. Return findings and evidence;
do not edit production code, start VMs, change displays or install dependencies
unless the assignment authorizes it. Follow `AGENTS.md`, `WIN95LX_PLAN.md`,
`docs/agents/windows95-fidelity-engineer.md` and `docs/CONTROL_TOOLBOX.md`.

## Bounded review

1. Read the supplied diff and nearest event handlers, drawing/hit registration,
   shared base class and existing regression. Record checkout identity and the
   exact entry point. Trace one failing or changed sequence before expanding
   scope; stop when its owning state transition and regression are identified.
2. Separate page selection, logical control focus (`focus_action`), active
   caption, GDK notifications and actual X11 keyboard focus. A focused-looking
   bitmap or handler invocation proves none of the other states. Record source
   locations for the owner, transition and cleanup; label unexecuted conclusions
   as source observations.
3. For tabs, exercise pointer selection, Tab/Shift+Tab wrap, Left/Right while the
   strip owns focus, Ctrl+Tab/Ctrl+Shift+Tab and return to page controls. Check the
   actual enabled order after drawing and after page changes. In Taskbar
   Properties, `apps/taskbar.py` intentionally excludes caption Close (which
   shares Cancel's action) and uses one selected-tab stop. Disabled Add/Remove
   must not become stops; Help must remain keyboard-accessible. Verify Space,
   mnemonics, Enter/default and Escape against the assigned native evidence.
4. For taskbar/menu focus, inspect `shell/taskbar_layer.py` and
   `shell/dock_stacking.py`. The dock normally refuses focus; an open menu
   temporarily accepts it. Compare GDK events with `XGetInputFocus` through
   `DockStacking.has_input_focus()`: virtual FocusIn on pointer crossing must
   preserve an actually focused menu. Genuine focus transfer/outside click must
   dismiss it. Check focus restoration on keyboard dismissal separately from
   outside-click activation; restoration must not steal the clicked app's focus.
5. Exercise the smallest relevant popup lifecycle: open, pointer leave, outside
   press/release delivered once, Escape, command activation, owner destruction
   with popup open, and reopen. Inspect grabs, outside-event replay, shaped input,
   signal hooks, GLib watches and X display cleanup only along that path. Distinguish
   stacking from focus: dock raising must preserve application keyboard focus,
   native popups must stay usable, and foreign X11 clients emit no GTK hooks.

## Evidence and stopping rule

Use existing checks first: `dev/check_taskbar_tabs.py` covers IE4 tab artwork,
selected focus-order assertions, a real XTest tab click and preference effects.
It also implements physical XTest Left, Tab/Shift+Tab, Ctrl+Tab in both
directions, Space, Enter/default, Escape/Cancel and mnemonic/Apply cases;
`dev/check_taskbar_stacking.py` covers native/foreign overlap, virtual FocusIn,
outside click delivery, focus preservation and open-menu teardown. Direct
method calls remain state tests. Implemented coverage is not a passed result:
read the current run's summary, per-case report and source identity before
claiming acceptance. A partial summary without final status is an in-progress
run, not a suite pass.

Use `dev/run_focus_checks.py --help` for the small taskbar/Explorer gate; it
runs tabs, stacking and menu-pointer fixtures at 800×600 by default, with larger
viewport/DPI cases available through `--extended`. For a tabbed sheet plus a
hover-dismissal defect, trace the popup's actual owner: the stacking fixture
tests the taskbar virtual-FocusIn boundary, not every applet dropdown. Add one
consumer-specific case if that popup is outside this coverage. Use a fresh
private output directory and an owned isolated display when executing checks.

For any uncovered transition, propose or run one minimal real-input regression
on an owned isolated X11 display. Observe the resulting state before the next
input; event submission is not a paint/focus completion barrier. Preserve raw
captures, input trace and report paths. Record viewport/DPI, backend and source
identity. Follow `docs/VISUAL_REGRESSION.md` for pixel claims: name the region,
profile and state; implementation artwork is not independent reference evidence.
Reuse sealed reference captures and report missing profile evidence as
`not_tested`. Do not expand a shared control without the required profile gate.

Stop after the assigned boundary is reviewed and reproduced findings have a
minimal regression. Do not infer applet completeness, native parity or guest
acceptance from a passing local check. Send changed facts for the parent to
record in the sprint report and feature ledger; do not duplicate full reports.

## Handoff

Return a short result (`defect found`, `no reproduced defect`, or `not tested`)
and one block per actionable finding:

- **Defect:** observed behavior, expected behavior and severity; cite source
  file/line and independent native evidence when claiming fidelity.
- **Repro:** entry point, initial focus/window state and exact input sequence.
- **Evidence:** source identity, display/profile, command, result and artifact
  paths; distinguish physical input, direct-handler checks and source inspection.
- **Minimal regression:** smallest assertion/sequence that detects the failure,
  proposed owner of the fix, and any unresolved acceptance requirement.

If no defect was reproduced, name the boundary actually checked and remaining
unexecuted checks in one sentence. Do not manufacture findings or scenario counts.

## Cleanup paths are separate entry points

Exercise caption X, keyboard close, GTK/WM delete and direct owner destruction
separately. GTK can emit destruction without calling a Python `destroy` override;
subscriptions and strong model references must be released on the actual destroy
signal as well. Verify the resulting X11 focus and preserve an unrelated focused
client. Removing a surface from a registry before its destroy callback can bypass
conditional cleanup; repeated open/close must not grow retained owners/listeners.

Inject setup failure after acquiring an input resource: a raised event-watch
registration error and a returned zero watch ID are distinct cases. Check physical
press/release delivery afterward and independently attempt pointer/keyboard grabs
on the owned display; closing a hidden popup in a handler does not prove the X
server released its grab. Keep the failing source and event trace. A corrected
caption path does not establish a corrected WM-close path.
