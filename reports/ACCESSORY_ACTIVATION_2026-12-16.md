# Accessory click activation —16December2026

Current delivery scope is mouse activation only. CtrlEsc/Start/Run is not accepted; the earlier keyboard acceptance below is withdrawn after actual guest foreground testing. Final wrapper56f0754e contains only the capture Gesture on baseline817, with no new CtrlEsc forwarding.

Private wrapper-only candidate: `private/accessory-start-focus-20261216/src`. Baseline is the complete installed package `private/current-baseline-20261216/src`; final full-tree scope receipt passes only `win95lx/shell/accessories.py`. Final wrapper SHA256 `9170e835d1edb5932ebc7fa85a3b546ec790f846a3b0a9a5a58c9ae005924abe`; standalone reviewable hunk `accessory-start.patch` is adjacent. Network payload and live source were unchanged; no VM input/writes occurred.

The existing accessory Gtk.EventControllerKey CAPTURE handler intercepts Ctrl+Esc before Calculator consumes Escape or Mines treats it as a game command. It presents/focuses the Shell and passes the actual current key event to its existing key handler. A focus-only transfer could open Start/Run but leave foreground/final Escape inconsistent; `shell.present()` is required in the accepted owned-X11 path. Existing window-move keyboard operations still take precedence. No global X11 key grab or focus polling was introduced.

A separate Gtk.GestureMultiPress CAPTURE controller on the accessory window focuses its GdkWindow on a real press. It listens to all buttons and does not claim sequences or invoke widget actions, so caption handlers and body controls retain their existing callbacks. The controller is retained on the owning window for its lifetime.

Physical owned-Xvfb800tests pass:

- Focused Calculator with entry7, Ctrl+Esc →Start →physicalr →Run →Escape; entry and application preserved.
- Focused Mines, same sequence preserves minefield state/reveals/flags.
- Separate Calculator and Mines title clicks independently verify actual X11 input focus, then arithmetic and flag keys execute once.
- Calculator body7button focuses and appends7once; subsequent key2 produces472from4. An inert Mines body click changes focus; Right/f creates the second flag once, leaving Calculator unchanged.

Evidence scripts, final logs, `report.json`, `activation-report.json` and `scope-final.json` are under the candidate directory. This is behavioral validation, not new screenshot parity. Open GTK menu grabs, modal child dialogs and keyboard move operations are outside this acceptance slice. No claim is made that Ctrl+Esc works while an active GtkMenu owns its grab; that requires a separately coordinated tracking contract.

Rejected harness runs are retained: initial Calc route used an internal Shell namespace key incorrectly; an early assertion used4instead of the actual raw4.; and Mines' gameplay `move(cell,action)` shadowed Gtk.Window.move so attempted positioning left overlapping windows. Tests now qualify Gtk.Window.move for this old baseline. That last issue is a real production method collision reported to root/Mines owner; the owner is renaming gameplay move. Final integration should repeat the activation checks using the corrected inherited move rather than treating fixture qualification as its fix. Root owns the actual guest gate and integration with the separately held Network constructor patch.

## Overlapping back-window activation

The same frozen9170wrapper passed an additional known-stack physical test without further runtime changes. `overlap.py` explicitly raises/focuses Mines above overlapping Calculator, verifies the initial XQueryTree root-child order, then physically clicks the visible Calculator caption. Actual X11 input focus and root-child stacking both show Calculator above Mines afterward; key4 changes its entry once. `overlap-before.png`, `overlap-after.png`, `overlap-report.json` and `overlap-final.log` preserve the result. The actual after-frame was visually inspected: Calculator is foreground and the desktop taskbar remains visible/unobscured along the bottom. This normal-work-area test does not establish maximized-over-taskbar policy or open-menu/modal behavior. No added present/raise call was required on the click callback; it remains the original focus-only Gesture callback, with no event polling or repeated activation. The CtrlEsc path still deliberately presents Shell as recorded above.

## Permanent regression hook

`dev/check_accessory_activation.py` promotes the accepted scenarios into a reusable owned-Xvfb harness. Options are `--source-root`, fresh private `--output`, `--size 800x600|1280x720` and `--assets`. It refuses an unowned display in its child, creates disposable HOME/XDG directories, fingerprints actual loaded modules and the harness, reports `input_mode:XTEST`, independently reads X11 input focus/stacking, captures real desktop frames, and never connects to the VM. A source package must contain the inherited Mines `Gtk.Window.move`; gameplay-shadowing versions fail explicitly.

Final source candidate `private/accessory-activation-final-20261216/src` overlays exactly three files onto root's complete current-baseline: Calculator4d897356, Mines7578e95b and wrapper9170e835. Full-tree `scope.json` passes only those three with no unexpected files. Both `ui-800/report.json` and `ui-1280/report.json` pass all four grouped scenarios. They cover both apps' CtrlEsc/Start/Run/Escape, title/body actual focus with single execution, and known back-window stacking. The harness now uses normal `mine.move(...)` directly, confirming the method collision is resolved in this tested source. No runtime, Network payload, VM or service was edited by this promotion.

Example with the already provisioned private UI runtime: `PATH="$PWD/private/addremove-qa-tools/runtime/usr/bin:$PATH" private/taskbar-suite-tools/bin/python-ui dev/check_accessory_activation.py --source-root private/accessory-activation-final-20261216/src --output private/new-activation-check --size 800x600`. Open GTK menu grabs, modal controls, keyboard Move and maximized taskbar overlap remain explicit separate gates.

## Guest-discovered foreground defect — gate withdrawn

Root's actual guest capture showed that wrapper917CtrlEsc used `shell.present()` to raise the full desktop over open apps. Earlier checks established app survival and final keyboard commands, but did not assert accessories remained above the desktop during Start/Run; that CtrlEsc acceptance is withdrawn. The click-activation cases remain independent evidence. The permanent fixture now asserts foreground stacking at Start, Run and cancellation rather than merely checking live app state.

A private focus-only experiment in `private/accessory-start-layer-20261216` replaces present with `shell.area.grab_focus()` plus existing GdkWindow.focus. Owned-X11 input-focus readback remains on the accessory, so this experiment fails before acceptance and must not be delivered. No VM changes were attempted. Root may retain only the independently accepted click Gesture while the explicit Start/Run keyboard ownership contract is resolved. The rejected runtime and logs remain private evidence; the old917CtrlEsc branch must not be called complete.

## Final mouse-only delivery

Frozen wrapper `private/accessory-mouse-activation-20261216/src/win95lx/shell/accessories.py` SHA256 `56f0754ebad30c281eeb1922c1c23f87c322ccc0903ff6223c0109a566005285` removes the rejected CtrlEsc branch entirely. Exactly the Gesture click-focus addition differs from817; `mouse-activation.patch` and full-tree `scope.json` preserve that boundary against the same Calc4d89/Mines7578 baseline. Default permanent fixture runs at800and1280pass two grouped scenarios each: caption/body focus with single actions, and known back-window overlap activation. The omitted CtrlEsc cases are recorded `not accepted` in each report and are not counted as passes.

`--require-start-shortcut` opts into the explicit foreground/Start/Run gate and is expected to fail until a proper keyboard/popup ownership design is implemented. Next bounded design should route Start keyboard ownership directly through Shell.key while keeping desktop stacking below apps, with Run implemented as a separate or appropriately shaped transient layer so foreground desktop pixels do not obscure accessory windows. Open GTK menu/modal ownership requires its own acceptance. No larger implementation was added. Root owns replacement of the rejected guest917wrapper before commit.
