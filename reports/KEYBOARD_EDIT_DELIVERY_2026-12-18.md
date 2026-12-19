# Keyboard Speed input delivery — 18 December 2026

Guest `9bd3ece629d6dacf` delivers the bounded Keyboard Speed edit and access-key
corrections. All163 deployed file content hashes match the frozen candidate, with installed
file modes normalized to0644;
working checkpoint `keyboard-edit-validated-20261218` is verified. Recovery remains
the verified Fonts release/checkpoint. No packages, services or original assets
were added. **The whole Keyboard applet and whole-product parity remain incomplete.**

## Changed behavior

Alt+D/R/T/B targets Repeat delay, Repeat rate, the test edit and Cursor blink rate.
Alt+D retains the edit caret; Alt+T selects its text. These are page-local access
keys, independent of tab navigation and command-button mnemonics. Caret, text and
selection origins now match the measured native Y257. The backward selected caret
uses the native yellow XOR color.

The test edit uses the shared opt-in SingleLineEdit model, with measured30,000
character capacity, classic word/navigation behavior, Ctrl+A no-op, clipboard cut/
copy/paste and their Insert/Delete aliases. Plain paste preserves LF, Tab, SOH and
DEL, stops at CR, and clips a replacement to remaining capacity. Strict Regional
symbol-field paste policy remains unchanged. Clipboard requests are asynchronous
and invalidated by intervening input, focus/tab changes and destruction. Raw UTF8
and STRING preserve line endings; unavailable selection targets use negative
length rather than a None-only assumption. Text fallback remains available.

The painter measures cumulative advances once and paints visible complete glyphs.
Its viewport retains the measured scroll position. Negative native selected-text
extents affect paint only: the selected data and Clipboard content remain intact.
The measured compatibility calculation considers the first8192 selected characters
and a signed16-bit width; independent long-i predictions distinguish this from a
special case for30,000 characters. Acceptance is limited to the recorded fonts and
prepared OSR2.5 profiles, not a universal GDI implementation.

## Acceptance evidence

`private/keyboard-speed-public-20261218/README-v8.md`, `freeze-v8.json` and
`run-v8/accepted.json` retain the complete source, script and original-state hashes.
All18 retained Control Panel suite runs pass on the same unchanged163-file source,
as do seven receipt-validation unit methods. Eight plain-edit model tests, two
older TextEntry tests and ten strict ClassicEdit tests also pass.

All246 primary full404×448 **actual GDK window** comparisons match independently
across classic, IE4 and Plus OSR2.5 at800×600 and1280×720. Another42 predictive
full-window comparisons match. Natural caret phase is observed, not painted by
the harness. Physical input covers control clicks, mnemonics, arrows, typing,
reverse selection, clipboard aliases, maximum capacity, clipping, cancellation
and unrelated-page routing. An independent clipboard client verifies copied text.
Eight delayed-reply/race cases per viewport and actual one-target GTK providers
exercise UTF8_STRING, STRING, COMPOUND_TEXT and text/plain;charset=utf-8; malformed
UTF8 and failed cuts preserve the entry. Failed prior implementations are retained.

Native evidence is split among `private/keyboard-speed-mnemonics-20261218/`,
`keyboard-edit-native-20261218/`, `keyboard-paste-native-20261218/`,
`keyboard-final-native-20261218/`, `keyboard-selection-width-native-20261218/`
and `keyboard-selection-predictive-native-20261218/`. Each profile has its own
captures and restoration receipts. The width probe's initial classic restore had
12 clock pixels different; that result is retained, alongside verified paused and
immediate-running zero-difference reloads. It is not relabeled as an initial zero.
RTM/SP1/OSR1 and nondefault-font/palette/DPI states remain not tested here.

Actual non-admin guest evidence is under
`private/keyboard-speed-keys-20261218/combined-v8/`. The normal Run route opens the
sheet; access keys reach the controls, slider edits remain pending, and copied
`win95lx` is read by an independent guest client. Cut makes the visible edit empty;
paste and Shift+Delete/Shift+Insert restore the text. Clipboard content survives
closing the sheet. Cancel preserves the originally absent Keyboard preference
and the exact Regional preference bytes. An initial immediate copy read did not
match; later observed readback with no source change succeeds. That first response
is preserved and is not counted as acceptance. Full source export and working
checkpoint are independently verified.

Paint-method timings in README-v6.md belong to v6, not this release:30k samples
on the host i9-14900HX/owned Xvfb were approximately15–17ms. They exclude framework
waits and do not establish v8 VM/T480 or whole-desktop latency. The current source
retains the linear algorithm; no inherited timing improvement claim is made.

## Explicit unresolved discrepancies and work

A separate seven-length native selection history still fails **42/42 full-frame
comparisons**. Beginning with5000 a, the reference overpaints beyond the edit box
to absolute8-pixel boundaries and retains those exterior pixels in later states.
This differs from the separately captured clean30k state, which matches. Cause
is unproven; it is neither assigned to hardware nor silently exempted from parity.
No masking, image patching, averaging or test omission converted those failures
to passes. All84 width/predictive scalar extents, logical ranges and copied values
match; that does not accept the42 raster failures.

`exterior-v8.json` proves this exterior rendering boundary is inherited: the old
and new implementations use the same field clip/frame, and all175430 pixels
outside it remain identical in130 inspected images. The release accepts named
input/caret/clipboard corrections and their measured frames. It does not accept
history-dependent border overpaint. Follow-up must reproduce the exact original
paint history and distinguish text-extent/paint effects before adding a general
compatibility rule; a special-case snapshot workaround is not acceptable.

Other remaining Keyboard work includes actual pointer caret placement/drag/word
selection and I-beam behavior in the test field, Undo/context-menu parity,
selection visibility during focus transfer, calibrated native repeat-rate/blink
and language-application effects, nondefault font/DPI profiles and task/caller
integration. General driver limitations remain explained through the existing
capability help. These are explicit incomplete workflows, not hardware excuses.
