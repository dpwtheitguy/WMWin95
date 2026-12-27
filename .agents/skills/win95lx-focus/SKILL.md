---
name: win95lx-focus
description: Review and test Win95LX tabbed sheets, keyboard focus order, menu or dropdown input ownership, popup dismissal and teardown. Use for focus behavior changes, rather than color-only fixes.
---

# Win95LX focus

Use the active Win95LX checkout. Consult `docs/CONTROL_TOOLBOX.md` and
`docs/VISUAL_REGRESSION.md` for the changed control, not unrelated applet reports.

## Establish a small contract

Record the active tab, keyboard-focus action, default button, pressed action,
open popup and actual X11 input-focus window. These are separate states. Compare
a representative original state using measured window/control rectangles and a
visually verified tab label. Reuse matching sealed references; record missing
profiles instead of inventing variation. Keep the user's requested scope intact.

Start with the exact reported input sequence in the actual guest. An X11 pixel
read and QEMU framebuffer can disagree; verify the displayed VM too. Separate
rendering, event routing, backend effects and harness failures before editing.
Change one cause at a time and keep a failed-state artifact.

For guest-only hover/drag differences, record the actual GDK source device, not
only GTK's global touchscreen setting. Win95LX's former QEMU Virtio Tablet was
classified TOUCHSCREEN despite gtk-touchscreen-mode=False; XTest was MOUSE.
The development launcher now defaults to an absolute USB mouse. Run the guest
`dev/check_input_source.py` contract and physical guest gestures separately;
do not add fake app hover handling to compensate for a misclassified VM device,
or disable genuine hardware touch support globally.

Pin the complete installed source tree before isolated retests. Use
`tools/candidate_scope.py` with exact allowed file paths; matching a handful of
applet modules misses draft Shell changes, added files and native libraries.
Source equality still does not equate XTest input with the user's device.

## Focus traps demonstrated in this project

- Query actual guest window bounds before pointer input. A corrected inherited
  move method can change initial placement. Park the pointer with motion only;
  clicking the desktop can cover the window and invalidate a later pixel crop.
  Assert the capture owner is visible at the measured origin before comparing.

- Keep application-specific close-up focus explicit. Original WordPad returns to RichEdit after cancelling its size list; this is not a universal ComboBox rule. Test F4/Alt+Down from the actual editable child, and scope any owner-level key controller to that control.
- In editable combos, distinguish pointer hover from keyboard selection and actual Entry editing. Native WordPad Up/Down commits immediately; Escape retains it. Home/End move the edit caret, while uncommitted text typed with the popup open is discarded on closing. Verify custom unmatched text and prefix completion against the consumer, rather than assigning ListBox behavior to every key.
- A field caret can remain active while its owned popup holds X11 focus. Verify both native phases,live blink settings and timer teardown on peer focus,hide and destroy. A caret-off screenshot does not accept animation; do not keep a background polling timer for an inactive edit.
- Record keyboard focus and stacking independently. Native classic/IE4 Start
  Escape leaves taskbar focus; Run Cancel leaves desktop focus without raising
  desktop over apps. Do not unconditionally restore the previous app or call
  Shell.present() to route a shortcut. See
  `reports/START_RUN_FOCUS_RESEARCH_2026-12-16.md`.
- Internal folders share the prototype desktop canvas. Raising that canvas can
  cover native accessories; a folder needs a bounded surface and complete popup,
  drag, resize and taskbar tests before claiming independent-window behavior.

- Caption Close may share Cancel's action, but it is not a tab stop. Disabled
  controls/unchanged Apply must not enter the page's keyboard order.
- Selected tab and tab keyboard focus are independent. Test arrow switching,
  Tab/Shift+Tab, Ctrl+Tab, Space, Enter, Escape and applicable mnemonics with real
  input; direct handler calls alone do not prove keyboard routing.
- A grabbed popup receives held motion/release on its Window as well as its DrawingArea. Test press-on-arrow, drag into a row, and release; ordinary hover cannot establish held input. GDK double/triple-press notifications supplement a physical press: do not treat one as another outside click that closes a newly opened list.
- GDK virtual FocusIn can occur without X11 keyboard focus moving. Query actual
  focus before dismissing. Pointer hover outside a menu must not act as a click.
- Native edit focus and a running caret are separate. Test a menu opened from
  a focused editable field in both caret phases: WordPad freezes the current
  phase during its native menu loop. Opening a menu from an already-open size
  list first consumes the click and returns focus to the document; inspect the
  whole window before assuming an outside click should always be replayed.
- A popup with no explicit GDK cursor can correctly inherit the shell's root
  cursor. Verify actual pixels, hotspot and animated frames after a live scheme
  change before adding an override that could freeze that inheritance.
- Check outside-click delivery exactly once, focus return, broken/held input and
  destruction with an open popup. A passing screenshot does not establish grab
  release or persistence.
- A dock must coexist with peer docks. Test two instances with a bounded restack
  count; strict adjacency can generate an endless event storm.

- Taskbar enumeration must respect each window's skip-taskbar hint. Test an
  owned property sheet alongside ordinary apps; visual ownership and task-list
  membership are separate facts.
- Measure initial placement from a fresh native opening. A moved or remembered
  capture establishes artwork dimensions, not the initial-position rule.
- Wizard Ctrl+Tab must not bypass Next validation. Check inline editing's Enter
  and Escape semantics against native behavior, including effects that persist
  after Cancel. For popup commands, test held press, drag outside, and release;
  a click-only test cannot establish the activation boundary.

## Run and report narrowly

Use `dev/run_focus_checks.py --help` for the bounded taskbar focus suite. It
orchestrates existing visual and physical-input fixtures in isolated X11 servers;
it never restarts a user's VM or modifies their preferences. Supply a working
Python/GTK runtime and private native assets. Add a consumer-specific case when
this suite does not cover the changed widget. Do not claim it audits every app.

Keep the release gate: actual guest input/effects, correct native visual state,
persistence and failure recovery for the change. Run broader dependent checks
once the candidate passes the small gate. An unrelated dirty-worktree failure
must be identified separately, not silently ignored or turned into scope growth.

When a review agent is requested, use `docs/agents/focus-reviewer.md`. Give named
files, one reproduction and evidence paths, rather than the entire conversation.
Return changed facts: defect, minimal fix, failing/passing check, screenshot/state,
and remaining coverage. Keep unavailable evidence explicitly not tested.

## External client coverage and restoration

Use `docs/EXTERNAL_WINDOW_ACCEPTANCE.md` for external-app stacking/task failures.
Observe process lifetime, root stacking, mapping, WM_STATE, _NET_WM_STATE and
actual focus independently; fullscreen shell coverage is not a crash. Test
managed and genuine no-WM sessions separately, including real Control Panel
coverage, one-click task restore and modal focus ancestry. Use a separately owned
X11 observation connection and close it on teardown: draining the dock's own
event queue can break its policy. Reuse existing always-on-top behavior outside
paint; never fix coverage by repeatedly focusing/raising arbitrary clients.
The Retro-only private task protocol is not generic Linux window management.
Keep held-input dismissal, desktop/Start/Run/peer transfers, stale XIDs and idle
restack/resource measurements as separate gates. Isolate0700 runtime/DBus as well
as HOME/config/cache; installed files do not update a still-running process.

## Credential prompts and delayed applet activation

For coupled prompt/applet launches, read the credential-prompt section in
`docs/EXTERNAL_WINDOW_ACCEPTANCE.md`. A visibly active caption or even X focus
does not identify the secure-grab recipient. Observe actual harmless pointer/key
delivery, mapping order, transient owner and loaded grab-library identity; never
log credential text or weaken grabs to pass a focus test. Check prompt-first and
applet-first, Cancel, repeated launch, newer peer focus and retained pending tabs.
Delayed marker callbacks must not reactivate/recreate a sheet or reset its page.
A stale GTK user timestamp can reject map-time presentation: use the responsible
owner's actual map lifecycle and a fresh server/event timestamp under its WM
policy, rather than an activation timer or forced foreign focus. WM focus proxy
shapes/properties are version-specific observations, not universal eligibility
rules. Keep managed and no-WM results independent.
