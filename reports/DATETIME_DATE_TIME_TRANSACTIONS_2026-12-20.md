# Date/Time calendar preview and time transactions — 20 December 2026

The original sheet does not use one pending-value rule for every field:
calendar changes preview in the system date while the clock ticks;manual time
edits remain pending and freeze the displayed time. Apply commits the time and
zone. Cancel restores the opening calendar date,even after Date Apply,but keeps
an applied time or zone. OK commits the calendar date too.

DateTimeController now tracks those domains separately. The immutable opening
snapshot survives Apply. A date preview preserves actual system time rather
than leaking an unapplied time field into the clock. Date-only Apply uses the
live preview clock,not an old captured second. Date rollback preserves current
time and zone. A date-only Cancel restores the opening NTP preference;an applied
manual time/zone retains manual-clock policy. The external-zone preservation
case has unit coverage,not concurrent-administrator acceptance.

Preview/save/Cancel failures preserve the last usable state and pending values.
Failed Cancel leaves the window open for retry. Caption/WM close,Escape and
Alt+F4 route through Cancel;OK calls commit. A popup is dismissed before showing
an error. ComboPopup now checks whether a selection callback destroyed the list
before touching its model again. The live WordPad selection path is rechecked.
The applet's help summary describes the new transaction correctly;the original
Windows Help experience remains incomplete.

## Original evidence

Private root: `private/datetime-theme-20261220`.

`transactions47-native-verified.json` seals81 original states across the prepared
OSR2.5 classic,IE4 and Plus configurations:36 date/ticking/zone states,21 manual
time states and24 mixed states.33 fresh sheets and9 exact checkpoint restores
are verified with source,binary,metadata,image and component-version identities.
Keyboard input and logical primary Apply/OK clicks were used. RTM,retailSP1 and
OSR1 remain not_tested;the three prepared configurations do not accept them.

A separate classic-only five-state discovery (`calendar50-classic-verified.json`)
confirms a calendar Right key changes the system day and Cancel restores it.
The attempted typing2000 sequence retained1997. This is not proof that every
year text/paste workflow is read-only. The current year entry/spinner still
needs native input/range work;other profiles have no new year-input acceptance.
Native inventories show spinner1980–2099;the current broader frontend range is
not accepted. Original rapid calendar selection can also alter seconds phase;
no exact timing-phase claim is made here.

## Regression and active guest evidence

- `zone-units55/receipt.json`:147 targeted tests pass,zero failures/errors/skips.
  Added13 transaction tests,6 UI routing/recovery tests,4 reentrant combo tests
  and5 capture-context tests. Existing119 tests remain covered. No whole-app
  acceptance follows from that count.
- `transaction-baseline51.json`:six focused old-method tests reproduce2 failures
  and2 lifecycle errors. The earlier transaction46-before log has11 missing-new-
  API errors;those are not11 independently discovered product defects. The
  focused baseline emitted PyGI version warnings;actual actors pin Gtk/Gdk3.
- `evidence-transaction52/transaction52-evidence/result.json`:69 passing active
  non-admin session scenarios:66 Date/Time profile/size workflows,2 WordPad
  dropdown checks and1 current-date/NTP recovery case. Actual timedate1 effects,
  keyboard/pointer input,Apply/Cancel/OK,reopen,persistence and controlled one-
  shot clock/save faults are checked at800x600 and1280x720.18 fault modals are
  dismissed by actual XTest Return input. This is not physical-device testing or
  a pointer-through-Control-Panel-entry gate.
-78 live preset retention checks cover13 shipped presets across3 profiles/two
  sizes with simultaneous pending date,time and zone values. Actual preview
  effects,focus,cached label and pending flags survive. These checks do not
  accept every native theme pixel/font/control state.
- `transaction52-label-gate/result.json`:84 complete365x13 label fields compare
  398580 pixels exactly,zero differences,no masks. Captures validate bounds,
  actual X11 focus,US locale,96dpi,all25 color roles and the matching message
  LOGFONT request. Fixed body bitmap-font assets remain source-bound. Linux
  uses24bit scanout/software256 colors versus original8bit. This resolves the
  earlier narrow Cancel-after-Date-Apply label diagnostics;it does not accept
  calendar/clock geometry or whole windows.
-164 main window captures and their contexts are preserved. The prior run49
  also passed69 scenarios;do not add repeated runs to the unique scenario count.
  Run48 reached the core checks then failed its WordPad fixture because GTK
  child focus did not establish X11 focus. Actual pointer focus fixed the fixture.

## Error visibility and capture tooling

Inspection caught another harness defect:run52's18 modal images were captured
before painting and showed the underlying applet. They remain preserved and are
not error-appearance evidence. Functional response assertions do not prove a
painted dialog.

`evidence-transaction54` retests18 fault/recovery states and6 F1 states. All24
modal frames are captured after a confirmed draw and settled frame,using actual
GDK origins with matching X11 focus.48 contexts include the modal and recovered
owner. Popup grabs are released before the dialogs. Manual inspection confirms
the native-styled error frame and original stop icon. No claim of exact native
error wording or full-dialog pixel equality is made for these backend faults.

The reusable `dev/gui_capture_context.py` records actual GDK bounds separately
from GTK position,root depth,DPI,scale,locale,logical colors/fonts/metrics,
display preferences and actual X11 focus. It avoids arbitrary controller/entry
values that can contain secrets. It is QA-only,outside painting;metadata does
not prove first paint,physical input,actual font resolution or visual fidelity.
Callers must wait for a rendered frame and bind the resulting PNG digest.

## Performance,identity and delivery

Six100-paint warm renderer samples with Path.read_bytes/read_text forbidden
average about0.691–1.061ms. Seven month-key previews including synthetic input
waits take about0.730–0.870seconds. These are stated-condition samples,not a
paired speedup,total filtered frame time,cold-start or boot improvement.

Runtime213-file identities and the complete3107-file/3106-record asset bundle
are checked before/after guest work. Exactly3 Python modules change from the
qualified clock43 candidate. draw_content AST is unchanged;asset source and
conversion inputs are reused. The tree retains the qualified frozen palette
binary;the differing current host binary is not accepted by this run. See
transaction55-source-final.json and the guest postcheck logs. The capture helper
revision in run54 uses GDK origin and was separately exercised on48 windows.

The independent visible clock QA KVM guest on localhost22297 is the only Linux
VM whose date/zone were changed. Each run restores its original date/zone/NTP
with elapsed-time compensation;run52 drift is about0.235seconds and run54's exact
receipt is preserved. Host and visible V38 are untouched. A separate working
checkpoint is recorded after validation. No package installation was needed. Actor processes are terminal,outputs and
restored clocks verified,and final logs have no tracebacks. The session wrapper
does not retain child exit codes;no broader process-lifecycle acceptance is
inferred.

## Remaining work

Date/Time remains incomplete. Next:trace year typing/paste/spinner boundaries
across the three references and correct its range/input behavior;replace the
old teal clock hands/calendar geometry using independently measured native
states. Focused checkbox borders,all time-field boundaries/midnight/DST cases,
provider absence/concurrent changes,forced-process exit recovery,full original
Help and physical input and the remaining modern resolutions/DPI settings remain open.
This increment validates only800x600 and1280x720 at96dpi. Existing failed focus
and full-window gates stay failed;this report does not supersede them.
