# Native Start and Run ownership — research and implementation plan

Native classic and IE4 agree on the requested sequence: Ctrl+Esc transfers
foreground ownership from Calculator to the taskbar without hiding, minimizing,
moving or covering the applications with the desktop. Run opens as its own
normal dialog. Canceling Run transfers foreground ownership to Program Manager
(the desktop), **without raising the desktop over the applications**. Calculator
stays visible and inactive. A subsequent 7 does not enter Calculator. A separate
Calculator→Start→Escape test leaves foreground ownership on the taskbar; a
subsequent 8 also does not enter Calculator. These are different close policies,
not a general “restore the previously active application” rule.

No runtime source was edited. No development Linux VM input was used. Both
original reference leases were checkpointed before each capture and restored,
including their prior floppy media; final read-only restoration receipts are
`private/start-run-ownership-20261216/{classic,ie4}-restoration.json`. The leases
are released. Observer executables, source, private media, captures and API traces
remain under `private/start-run-ownership-20261216/`.

## Independent reference conditions and results

| Condition | Classic prepared configuration | IE4 Desktop Update prepared configuration |
| --- | --- | --- |
| Actual OS build/CSD |1111 / ` C`|1111 / ` C`|
| Explorer version |4.0.0.950|4.72.2106.4|
| SHELL32 version |4.0.0.1111|4.72.2106.4|
| Calculator version |4.0.0.950|4.0.0.950|
| Display / DPI / user locale |800×600, 8bpp, 96dpi, 1033|800×600, 8bpp, 96dpi, 1033|
| SM_SWAPBUTTON |0|0|
| Taskbar API bounds |[-2,572,804,30]|[-2,572,804,30]|
| Open Start API bounds/class |[2,385,127,191] / `#32768`|[2,237,148,339] / `BaseBar`|
| Run API bounds/class |[5,405,347,163] / `#32770`|[5,405,347,163] / `#32770`|
| Run owner |Fresh invisible `Static` HWND|Fresh invisible `Static` HWND|

Each profile was measured independently. The recorded Start menus also differ
in compact/large icon presentation and entries; those captures do not establish
that shell version alone causes every visual difference. Preserve their separate
expected states and preferences. Run's classic explanatory text mentions a
program/folder/document; IE4 adds an Internet resource. Do not average the two.
The Run outer width is 347, while the current model constant is 346: retain this
one-pixel discrepancy as an explicit visual gate for the future Run surface.
These are OSR2.5 configurations, not RTM/SP1/OSR1/OSR2 acceptance.
The observer recorded DPI, depth and locale; a complete independent inventory
of every font/palette customization was not performed.

The read-only Win32 observer records GetForegroundWindow, GetWindowRect,
GetWindow(GW_OWNER), GetParent, visibility/iconic state, styles, OS/component
versions and display metrics. GetGUIThreadInfo is not exported on these Windows 95
references; descendant GetFocus therefore remains unmeasured. No thread-input
attachment, focus setting or activation was performed by the observer. Foreground
API traces, active/inactive captions and actual subsequent keyboard effects are
the evidence for the observed ownership contract.

Run's owner is neither Calculator, Progman nor Shell_TrayWnd. It is a fresh hidden
Static window for each opening. Run ex-style is 0x10501, without WS_EX_TOPMOST;
there is no Run taskbar button. This supports a separate scoped normal dialog,
not a dock or the full-screen desktop. Modeless behavior toward other apps is a
reasonable design inference from that owner/style, but clicking other native
apps while Run is open was not tested and remains an acceptance case.

Core evidence per profile:

- `{profile}-ownership/receipt.json`: exact input/capture sequence and checkpoint.
- `{profile}-ownership/{calculator-reactivated,start-over-calculator,run-over-calculator,after-run-escape,after-final-key-7}.png`: requested flow.
- `{profile}-ownership/{direct-start-over-calculator,direct-start-escape,direct-start-escape-key-8}.png`: direct Start cancellation.
- `{profile}-ownership/trace.jsonl` and `capture-summary.json`: foreground, bounds and visible/non-minimized Calculator records.
- `{profile}-owner-class/trace.jsonl`: explicit invisible Static-owner identity/style.

The reference snapshots were restored after every batch. Keyboard-only control
avoided button mapping ambiguity; the pointer was parked away from the compared
application/dialog controls. This is observed behavior/geometry research, not a
pixel-acceptance report for a new implementation.

## Current implementation cause

The read-only study is pinned in
`private/start-run-ownership-20261216/code-study-sha256.json`.

`TaskbarLayer` already provides a bounded, shaped surface and can own keyboard
focus while Start is open. It paints only taskbar/menu rectangles, so it can be
raised above an app without raising the backing desktop. Its current closure
path automatically restores `return_focus`; the measured Start/Run paths require
more specific policies. Preserve existing context-menu policies unless separately
measured rather than changing every popup's return behavior.

Run is currently only a model plus painting on the full-screen Shell canvas:
`Shell.action(('run',))` closes Start and sets `state.dialog='run'`,
`Shell.dialog()` paints `RunDialog.draw`, and `Shell.key()` forwards to the model.
`TaskbarLayer.sync()` hides the layer for `state.dialog` and restores previous
focus as it closes the menu. Thus it cannot hand input to a separately visible
Run surface. Raising/presenting Shell makes the internal Run paint visible and
keyboard-reachable, but also raises the entire desktop over the application.
That is the defect mechanism; blanket `Shell.present()` is not an acceptable fix.

The removed accessory Ctrl+Esc branch should not be restored in its previous
form. Current accessory capture controllers handle their own system-key paths;
a new Start request must target the existing taskbar surface directly and consume
the chord once, without presenting the desktop or passing Escape to Calculator.

## Scoped implementation plan

1. Add a small explicit focus-role transition contract for the Start/Run path:
   desktop, taskbar, Start menu and Run. Keep existing shaped TaskbarLayer rendering
   and input ownership. An active accessory's captured Ctrl+Esc calls a central
   Start request, sets menu state, then focuses/raises only TaskbarLayer. Record
   the origin for diagnostics; do not make it the unconditional close target.
2. On Start Escape, close the menu and retain taskbar keyboard ownership, matching
   Shell_TrayWnd. Do not return input to Calculator or start sending taskbar keys
   into desktop editing. Outside activation of another app should naturally give
   that app focus. Keep context-menu behavior separately scoped.
3. Add a `RunSurface` in a new scoped module. Use an ordinary dialog-sized GTK
   window with type hint DIALOG and skip-taskbar/pager hints, not keep-above/DOCK.
   A hidden per-dialog owner/isolated Gtk.WindowGroup can match the native hidden
   Static owner without making the full-screen desktop its raised transient parent.
   Avoid a default application-wide modal grab that would block every built-in app.
   Verify native cross-app activation before accepting that aspect.
4. Reuse the existing RunDialog model and drawing/action logic through a surface
   adapter: translate painting and pointer hit coordinates, maintain a local hit
   list, and forward Run keys to the model. Give Browse/history/help panels their
   own bounded popup/surface ownership rather than painting beyond the window.
   Correct the outer 347×163 geometry against both sealed references. Avoid copying
   model logic or implementing a general window manager.
5. Make Start→Run an explicit ownership transfer. Release/hide Start without first
   restoring focus to the previous app; map/focus only RunSurface. Do not allow a
   queued taskbar FocusOut/sync to bounce focus to Calculator or clear Run state.
   Sync the X11/GDK focus request before queued virtual FocusIn notifications test it.
6. On Run Escape/Cancel/caption Close, hide/destroy that surface, clear Run state
   and give keyboard focus to the desktop **without changing its stacking**. Use
   a focus-only operation whose actual XQueryTree result is verified, rather than
   relying on `.present()` or a window-manager activation request that may raise.
   Set logical desktop focus consistently. Calculator must remain visible, gray,
   unmoved and non-minimized. Run's nested dialogs return focus to Run while it exists.
7. On successful execution, close Run and let the actual target consumer activate
   its own window. A native accessory can present that target. Invalid commands
   preserve Run text/selection and focus. Add an open-generation token to async
   paste callbacks so a response from a closed Run cannot edit a later reopening.

Do not extend the normal Run dialog into the always-above TaskbarLayer merely
because that layer is already shaped: the measured Run is not topmost and has
its own owner/lifetime. Likewise, do not fix this by raising Shell for every
virtual command. The separately observed virtual-folder canvas covering native
accessories is a distinct namespace/window-surface problem. It is not solved by
this focus change; commands that activate such folders cannot inherit this path's
acceptance until that consumer receives an appropriately scoped surface.

## Acceptance and regression matrix

| Trigger | Required input owner | Visibility/stacking and effects |
| --- | --- | --- |
| Active Calculator, Ctrl+Esc |Taskbar/Start layer|Start opens; Calc remains mapped, unchanged and visible; backing desktop stays below Calc|
| Start → Escape |Taskbar|No Calculator input or arithmetic change; menu closes without full-screen raise|
| Start → Run |Run surface|Only Run appears/receives text; no intervening Calculator focus bounce|
| Run → Escape/Cancel/Close |Desktop focus only|Calc remains in place/inactive; subsequent numeric input does not enter Calc; desktop is not raised|
| Run submits native `calc` |Target Calculator|Real target activates and no Run/menu grab remains|
| Run invalid command |Run|Error/selection/typed value remain; no state loss or background raise|
| Outside activation / owner destruction |Actual clicked app or safe surviving owner|No stale XID focus, stranded popup or duplicate callback|

Use real XTest keyboard/pointer events through the accessory's capture controller,
not direct Shell.key calls. Assert authoritative XGetInputFocus, logical focus
role and mapped windows separately. At each checkpoint compare XQueryTree order:
backing desktop below Calculator before/after, unchanged Calc bounds and map state,
Start above the app only in its own shaped regions, and Run's scoped window.
Record restack counts and reject focus/restack storms. Also test held input,
repeated Ctrl+Esc, rapid open/cancel/reopen, clipboard responses after close,
Tab/Shift+Tab/default buttons, Browse cancellation and closing an origin app.

Run both prepared profiles and both implementation resolutions. Compare the full
Run window and focus/selection states against the corresponding original, keeping
text/profile differences distinct. Add taskbar auto-hide/always-on-top cases as
separate scenarios; the observed tray has TOPMOST set, while auto-hide settings
were not independently queried. Test internal-Cairo Explorer separately from native
GTK accessories rather than treating one successful app as all-window acceptance.

Before guest validation, pin the complete installed tree and use
`tools/candidate_scope.py` with an exact allowlist including the new Run surface,
not a selected-file comparison. The actual development guest must pass the GDK
input-source contract (MOUSE rather than the former Virtio TOUCHSCREEN), then the
same physical Ctrl+Esc/Run/cancel sequence and visible stacking checks. Keep prior
working snapshots; only accept the named states/effects, not full Run, Start,
WinHelp, namespace or window-management completeness.

Trace collection is bounded and followed by checkpoint restoration. Complete JSON
samples cover the requested transitions, including the final foreground states;
several observer logs were extracted before their optional terminal `done` record.
`summary.json` records sample counts and terminal-marker status explicitly rather
than claiming every observer naturally exited. This does not substitute for the
independent successful snapshot/media restoration receipts. Input, screenshot,
observer source/binary and receipt hashes are indexed in the private `manifest.json`.
