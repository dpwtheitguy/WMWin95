# External application lifecycle acceptance

The27 December browser handoff established three separate observations: a live
browser can be covered by the fullscreen NORMAL shell; an unmanaged X11 session
may have nobody to consume WM_CHANGE_STATE; and a real WM can iconify correctly
while the shell still omits the external task. Do not diagnose disappearance as
a crash without checking process lifetime, mapping, stacking and focus.

## Ownership and boundaries

Document whether the session has a genuine managing WM. An absent EWMH support
property alone does not prove no ICCCM manager exists. Record the actual manager,
root/client states and installed executable/source identity. Repeat managed and
genuine no-WM tests independently. Ordinary applications need a documented
standards-based shell/manager lifecycle policy; the current prototype does not
gain general WM support from a browser-specific bridge.

Retro's private task command, exact WM_CLASS and executable-identity checks
belong exclusively to that adapter. Do not send its commands to other apps or
fake generic restore by mapping a window from a test. Standard desktop files
remain OS-owned Start integration. Keep painting free of discovery, restack and
focus operations. Reuse the existing dock preference/policy outside paint.
An observer owns a separate X connection and closes it on teardown; it must not
drain another component's event queue.

## Required actor cases

Record source/assets, package version, actual session and input device. Preserve
raw root stack, mapping, WM_STATE, _NET_WM_STATE, work area, actual keyboard focus,
PID/start time/executable identity and screenshots before/after each transition.
Managed frames and client windows have different XIDs: include both and record
focus ancestry, including a modal descendant, rather than equating frame XID
with client focus. Process properties are observations, not trust authorization.

| Case | Observable result |
| --- | --- |
| Physical caption Minimize | Same process/document; iconic, hidden/unmapped; task persists |
| One task click | Same client visible, actual focus in client/modal, bounds and maximized state retained |
| Start → Settings → Control Panel covers loaded external app | Root stack proves coverage; task click activates same window/content without unmaximizing |
| Two windows, title change, close/reopen | Stable distinct task identities; stale XIDs removed; reused XID/PID never receives old command |
| Transient, override-redirect, skip-taskbar, bootstrap | Explicit inclusion policy; modal focus ownership respected |
| Start/Run/peer/desktop and foreign popup | Independently measured focus; dismissal delivers initiating input once; no held grab after teardown |
| Always on top on/off and auto-hide | Existing preference honored, application focus preserved, no restack loop |
| Maximize/minimize/restore | Exact client/frame bounds and work area preserved where expected |
| Alt+Tab, task context, arrange/minimize-all | Test separately or mark not_tested; browser restore does not accept them |
| Repeated lifecycle and idle | Bounded connections/watches/tasks and measured CPU/restack deltas; no assumed performance pass |

Installing new files does not update running engines. Test a controlled relaunch
and preserve unsaved documents. Fixtures isolate HOME, config, cache, a private
0700 XDG_RUNTIME_DIR and their DBus session; inherited runtime appearance state
can contaminate the real profile even when HOME is temporary.

## Reusable tools

`dev/capture_window_lifecycle.py --display :OWNED --xid 0xCLIENT --xid 0xSHELL
--output /absolute/private/fresh.json` takes a read-only one-shot snapshot. It
opens its own X connection; xprop/xwininfo subprocesses have separate connections
and bounded timeouts. Requires existing QA libX11 and x11-utils, not new product
runtime dependencies. It selects no events and does not activate/map/raise.
Capture is non-atomic; a closed window is retained as a failed observation.

`tools/window_lifecycle_contract.py /absolute/private/actor-receipt.json` checks
one minimize/restore transition. Schema1 requires `session` managed/no-wm,
`wm_observation.session`, `restore_clicks`, `input_kind` physical/xtest,
`source_sha256`, `artifacts` and `stages` before/minimized/restored. Each stage
records `xid`, `alive`, `process_identity` (pid/start_ticks/exe_device/exe_inode),
`map_state`, `wm_state`, `task_present`, `focus_in_client`, `bounds`, `maximized`,
`work_area` and optional stable `content_token`. The actor supplies observed task
membership and focus ancestry; the validator does not infer them from screenshots
or execute a UI. Tests contain synthetic receipts, explicitly not live acceptance.

Use `tools/regression_suite.py --suite lifecycle --output /absolute/private/fresh`
for receipt-validator regressions. Existing run_focus_checks.py covers owned
shell/taskbar behavior, not this entire foreign-application matrix. Reuse its
fixtures where relevant without upgrading the scope of old evidence.

## Evidence received, not independently rerun

InternetExplorerUI/docs/minimize-taskbar-regression.md reports installed DEB37
owned-VM passes for normal no-WM minimize/restore, covered Control Panel recovery,
fresh maximized restore and separate xfwm4 control. Linked raw evidence is in
that project's .build/qa/package37-minimize-taskbar-acceptance.json. Its generic
app management, two-window cycles, task context/Alt+Tab and idle-performance gates
remain open. Main deployment belongs to the browser chat; this update changes no
main VM, browser adapter or session. Do not import its acceptance into generic
native applications or into a different source/profile.

## Credential-prompt / applet launch coupling

Browser handoff27 December reports a real GCR/CPL mismatch: upstream GCR retained
an all-device grab while bootstrap callbacks activated the applet above it. A
separate helper map-time gtk_window_present used an earlier request's timestamp,
which could be rejected after newer CPL focus. Theme timers must be audited by
what they actually call; a CSS/draw timer is not evidence of repeating activation.

Require a coupled trace, not separate passing prompt and applet tests:

- Record prompt-first and applet-first mapping, real input recipient, X focus,
  root stack, transient/modal ownership and actual loaded GCR/helper identities.
  Prompt detection is a presentation heuristic, not proof of secure-grab state
  or an authentication boundary. Do not inspect or log secret widget contents.
- Complete/Cancel the prompt physically, then enter a harmless fixture in the
  intended applet field; verify no hidden recipient. Repeat launch/navigation
  callbacks and retain Security/tab/pending values without an unsolicited Show.
- Close either owner, test child modals and newer peer/Start focus. Pending
  requests must cancel with their owner/navigation, be consumed before Show, and
  explicit new requests must remain possible. Restoration must not steal newer
  focus. Polling, when necessary, belongs to the live request/owner lifetime,
  never paint; measure idle cleanup and do not invent a timeout for a real user
  prompt that remains open.
- Preserve upstream secure grabs/backend. At the prompt owner's real map event,
  ordering relative to the upstream grab and freshness of event/server time
  matter. Managed activation follows EWMH/WM policy; do not force foreign focus
  or add repeated presentation to compensate for rejected stale timestamps.

Reported strict no-WM coupled tests passed in browser-owned fixtures with exact
PID/class/ELF identities, both startup orders, Cancel/repeated launch and pending
Security edits. This team has not independently rerun them. The browser reports
a separate xfwm4 control proxy:5×5 override-redirect root child at(-1000,-1000),
with _NET_ACTIVE_WINDOW data[None,timestamp]. Treat this as a version-specific
xfwm4 observation, not a generic app/window classification rule. Runtime193
narrow proxy eligibility remains under test; no managed acceptance is imported.

Source/design: InternetExplorerUI/docs/keyring-internet-focus-audit.md. Its saved
runtime191 candidate status predates the newer chat-reported coupled results;
retain both provenance and that distinction. No shared-shell or active-desktop
change is authorized by this lesson update. Main/live keyring was not touched.
