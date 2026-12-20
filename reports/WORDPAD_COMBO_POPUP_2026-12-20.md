# WordPad numeric dropdown checkpoint — 20 December 2026

Incomplete; no visible VM promotion or whole-app/theme acceptance. Visible test VM remains V38. This change replaces only WordPad's numeric size popup; font-family and other GTK combos are separate consumers.

The original GTK popup differed by 26,031 pixels in the full 600×411 comparison. The replacement reuses the shared ComboBox selection model and VerticalScrollbar geometry, with independently measured native colors, fonts and 13/16-pixel metrics. Field arrow width retains its creation metrics while the popup follows current system metrics. Mouse opening, unlike API opening, selects/focuses the field. Cancellation returns focus to the document. Pending hover does not format text until release/Enter.

Defect discovery corrected text origin, selection height, owner caption activation, Window-versus-child grabbed motion routing, F4 routing from the editable child, duplicate GTK double-click notifications, outside-click replay, authoritative X11 focus-loss handling, popup teardown and inherited palette conversion. The expanded type/undo/retype sequence found another defect: typing the already-current standard size left active row -1. It now restores the matching row without reformatting the document. Candidate23's failed sequence is preserved; candidate24 passes it.

## Reference and guest evidence

All private paths below are under `private/wordpad-theme-colors-20261219/` in the primary checkout. They contain original-derived evidence and are not public assets.

- `config/combo-list-reference.json` seals independent classic, IE4 and Plus OSR2.5 references. `combo-gate2/result.json`: 24 renderer comparisons, 205,200 pixels, zero differences. This is renderer evidence, not input acceptance.
- `native-combo-input3/{classic,ie4,plus}-input3`: real native mouse/key input, 800×600, 8-bit color, 96 DPI, en-US. A temporary transparent normal system cursor preserves the held drag while removing the cursor overlay; it is restored before the saved VM state is restored. An earlier ShowCursor attempt did not remove the visible cursor and is not accepted evidence.
- Native pointer selection, hover cancellation, held release, and custom 18.5 entry were measured. Plus cancellation focus readback identifies RICHEDIT. Prepared references are OSR2.5 configurations; RTM/OSR1 evidence remains unavailable.
- `evidence24/capture` and `evidence24-large/capture`: ordinary non-admin owned-display guest sequences pass at 800×600 and 1280×720. They cover hover/Escape, held selection/release, scrollbar arrows/thumb, F4/Enter/Home/End, second-arrow toggle, replayed outside File click, actual peer focus loss, Ctrl+Esc, parent destruction/grab release, typing/font-tag effect, custom size/Ctrl+A, clipboard and live-theme edit preservation. They do not establish physical USB input or viewer scaling.
- `official24-summary.json` and `official24-large-summary.json`: 22 of 24 full-window comparisons exact, 246,600 pixels each, no masks. Both remaining comparisons are classic hover: 13 pixels at field-local caret column (full-window x271,y80–92). Native caret phase is visible while the candidate phase is off. This remains a failed exact gate; it has not been masked or silently accepted.
- `popup-palettes.json` in both final capture directories passes all four configured palette modes. Popup/document background readbacks agree; the 16-color popup is constrained to the VGA set. This is Linux palette propagation evidence, not new cross-depth native parity.

Frozen candidate24: 207 source files; complete assets6 inventory 3,101 files/3,100 provenance records validated before guest launch. Archive SHA256 `7c5a66c8920fef8ad4987f4345642312b09560ef3f06b3c0db326452332bbd41`. Assets manifest SHA256 `576f59fd55893aeed4ae9ef2269b9182e8024e48f7b997384a9054412ab4301d`.

Export SHA256: evidence24 `676c37aef8a6e827a3e014d4a8aad6034d031393097560e9a9e89d551f7ae704`; evidence24-large `42016bf7aca46530d859995a407d72f52ebab014e5acc9293c9cbd2205ecb95a`. Source/runtime inventories and terminal receipts accompany the private jobs. No new runtime package/service is required; native measurement inputs are recorded in installer-dependencies.

## Performance and remaining work

Five 100-draw warm callback batches at 800×600 have median 0.163 ms per draw. Across 17 popup openings, construction median/max is 1.20/3.54 ms at 800 and 1.25/2.68 ms at 1280. Constructor-start-to-first-draw median/max is 11.24/48.43 ms and 11.49/82.95 ms. These are instrumented owned-display measurements, not screen-present latency or proof of no performance cost. Tail delays remain visible. No boot-speed claim is made. Painting introduces no asset/font reads; focus checks reuse the existing X11 connection and run on focus events.

Next: align and record caret phases for the two held exact gates; measure native custom-size list opening; test drag-outside autoscroll and scrollbar autorepeat before implementing them; qualify untested Alt+Space/Alt+F4 and editable clipboard paths; complete all 13 presets, font/metric variants, persistence and physical scaling. Family-combo migration and applet-wide theme gates remain incomplete. Do not propagate this control to more consumers or promote it on these partial results.
