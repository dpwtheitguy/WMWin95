Bounded delivery update: see reports/KEYBOARD_EDIT_DELIVERY_2026-12-18.md.
The historical holds below remain preserved; full applet parity is unaccepted.

# Keyboard Speed edit-control gate — in progress, not delivered

The verified guest remains Fonts release `96d4b156f53ff1a0`. Temporary Keyboard
candidate `56ce444801cfd99f` was withdrawn after broader tests found missing
Clipboard support and populated text/selection one pixel too low. Pending slider
and test-text changes were cancelled; Keyboard preferences remained absent and
Regional preferences unchanged. The failed external clipboard read is retained,
not reported as a successful copy.

Separate native classic, IE4 and Plus OSR2.5 captures establish Alt+D/R/T/B focus
routes. Alt+D retains the test caret; Alt+T selects all seven characters. The
first comparison caught a caret Y offset (two differing pixels at its ends), then
populated GDK captures exposed the text/selection Y offset. Correcting all three
origins to257 produces42 exact full404×448 actual window states across three
profiles and two viewports. The backwards selected caret uses native yellow XOR.

A subsequent private candidate uses shared ClassicEdit semantics and asynchronous
Clipboard requests, invalidated by input, focus/tab changes and destruction.
Native51-state edit evidence (17 per profile) independently confirms a30,000
character limit, Ctrl+A no-op, word/navigation keys and clipboard aliases. The
private candidate matches144 full actual window captures and passes independent
clipboard-client readback, eight delayed-paste races per viewport, and18 retained
Control Panel suites. This is bounded evidence, not full Keyboard acceptance.

Further native paste cases show CRLF keeps the first line, Tab is literal, and
paste clips to the remaining30,000-character capacity. The existing strict
Regional symbol-edit paste policy is therefore inappropriate for this plain Edit
control. A new opt-in SingleLineEdit model preserves strict-field behavior while
implementing the measured plain-field policy. Additional control-character and
horizontal viewport measurements are in progress.

Inspection also found quadratic prefix-width measurement in the existing test
field painter. Long physical paste tests are held until the renderer measures
advances once and paints only visible glyphs. This is a real responsiveness gap;
it is not a reason to lower the native text limit or skip the long-input tests.

Evidence is private:

- `private/keyboard-speed-mnemonics-20261218/accepted.json`: focus/selection.
- `private/keyboard-edit-native-20261218/accepted.json`:51 input states.
- `private/keyboard-paste-native-20261218/accepted.json`:12 paste-edge states.
- `private/keyboard-speed-public-20261218/README-v3.md`:144 GDK comparisons,
 18-suite run, independent Clipboard and late-callback checks.
- `private/keyboard-speed-keys-20261218/combined163/`: withdrawn guest evidence,
 Cancel/hash readback and explicit restoration receipt.

The preliminary fixture's serialized-preference comparison and Language-page
Alt+R modal timeout were harness mistakes, excluded from product-defect counts.
RTM/SP1/OSR1, full pointer editing, broader clipboard formats and whole-app
capabilities are not accepted by this work. No Keyboard runtime changes have been
promoted to public Git yet.

## Reusable model increment

The opt-in `SingleLineEdit` backend and eight independent native-vector unit
methods are now retained publicly. Existing `TextEntry` and strict `ClassicEdit`
behavior is unchanged. This is a reusable model increment, with no Keyboard UI
adoption or new guest release. Four additional native paste inputs confirm LF,
SOH and DEL remain literal while CR terminates; no generic splitlines conversion
is valid. Existing entry-model regression tests also pass.

Private v6 now matches240/246 actual full-window cases, with all18 partial-glyph
edge differences corrected. Real one-target X11 Clipboard owners found and
verified a further negative-length fallback fix that a None-only stub missed.
Only six max-length selected-state frames remain different; independent native
API measurements produce negative extents at the observed highlight threshold.
The implementation remains held pending a justified general rule, rather than
an arbitrary text-length special case. Actual paint-method timing on the host's
i9-14900HX/owned24-bit Xvfb, Python3.12.3/GTK3.24.41/Cairo1.18 shows30k medians
15.49–17.11ms and worst observed17.86ms across start/end/selection states. This
excludes harness waits and is not a VM/T480 or whole-desktop latency claim.
