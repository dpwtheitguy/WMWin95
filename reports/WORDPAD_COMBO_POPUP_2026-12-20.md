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

## Native custom/editable behavior follow-up — candidate27

This supersedes candidate24's numeric input assumptions, not the whole-app limitations above. Source27 remains an isolated candidate; visible V38 is unchanged.

Independent `native-combo-custom1/{classic,ie4,plus}-custom1` and `native-combo-custom2/{classic,ie4,plus}-keys1` each capture14 native states. Every job finished and restored its original framebuffer with zero differences and identical media. They use the same recorded OSR2.5 configurations, 800×600/8bpp/96DPI/en-US and Dangerous colors/fonts/metrics; RTM/OSR1 and other releases remain not_tested.

New native facts and corrections:

- Opening18.5 or99 keeps the text, no selected list row, top0 and no text highlight. Opening7 completes the displayed field to72, selects row15 and scrolls to3. Opening10 selects row2/top2. Actual native list HWND selection/top/count and field values are recorded separately. Candidate24 incorrectly highlighted row0 for unmatched custom text.
- Up/Down changes the field immediately, unlike pointer hover. Escape keeps that keyboard selection. Native custom18.5→Up/Down becomes8. Source27 follows the measured field/selection behavior. The earlier actual11-point Gtk text-tag test remains a separate effect check.
- Home/End moves the editable field caret; it does not select the first/last row. The earlier passing guest Home/End list-navigation test encoded an incorrect assumption; the new native test replaces that expectation.
- Typing2 into an open10 field leaves text2, list selection-1/top3. Escape and Enter both close back to10 in the native test. The popup now routes text editing to the existing Entry without moving the X11 grab, distinguishes temporary text from keyboard selection, and restores the last committed value on closing.
- Fresh-window image comparisons caught an additional field-selection defect after the functional fixes: unmatched custom text was still highlighted. Candidate27 removes that highlight and repaints on cursor/selection changes. Native field caret animation remains a separate open issue; exact caret-off frames do not accept both phases or timing.

Source27 ordinary non-admin owned-display sequences pass at800×600 and1280×720 (`evidence27*/capture`, terminal0). The expanded actor includes four custom/prefix cases, Down/Escape retention, editable Home/End positions and typed-popup Escape/Enter, plus prior focus, drag, replay, palette and real font-effect tests. A fresh empty800×600 fixture follows the native custom/key sequence separately (`evidence27-fresh`), avoiding prior typing/Undo state. `evidence24-regression` runs the same expanded actor against frozen source24: it fails at the expected18.5 pending-row0 defect. This is a demonstrated regression detector, not merely a green test of the new implementation.

`combo-gate3/result.json` expands the pure renderer gate from24 to54 independently pinned native states:461,700 pixels, zero differences. Native selection and viewport metadata are now checked by the verifier. The extended fresh-window comparison results are recorded below; renderer success does not accept field pixels or input by itself.

The initial mouse-state full-window gate uses separately recorded native caret-off hover frames selected by their caret RGB alone (`official24-phase-summary.json` records every phase sample). All600×411 pixels are compared without masks; earlier raw phase failures remain preserved. This resolves the two original comparison-state discrepancies without altering or painting over a reference.

Targeted units:37 WordPad,15 combo,5 palette and6 theme-audit tests pass (63 total). Theme GUI coverage remains34/34 entries; coverage metadata is not visual acceptance. Theme/focus skills and Explorer/control guidance now distinguish hover, keyboard selection, edit keys, custom text and caret phases.

Frozen source27 archive SHA256 `73b3854fe509945e6155144b20c46d9a6bbd286f11cca353870d6cffad6bc76f`;207 source files and unchanged complete assets6 inventory revalidated in each guest run. Export SHA256:800 `d029ca0dd94320b5feb9fa8ce2fb4b85f018aff451c3238a70cb6f61d1e5301f`;1280 `ddd861fe1e3a2f4c4c9ad826f0b299acb415cb15ee6e2bffcaf89c3283ebb021`;fresh `a573d40d60c79629131ffae62dcb8dc9bb4abe15f944151b088a4a0dea3f789c`. Native inputs remain private, with new pins in the existing installer dependency inventory. No new package, service or preparation on an applet click.

Performance sample for source26 (before the final selection-only correction):24 instrumented openings per resolution. Constructor median/max1.53/2.06ms at800 and1.24/3.51ms at1280; constructor-start-to-first-draw11.50/46.09ms and11.47/71.92ms. Five100-draw warm batches have median0.177/0.183ms per callback. These are absolute owned-display samples with other VMs running, not an isolated before/after comparison, hardware latency, screen-present timing, boot improvement or proof of zero cost. Source27's800 functional jobs overlapped; their timing is not used for a comparative performance claim. Entry handlers are disconnected on teardown; no extra idle timer, connection or paint I/O was introduced.

Next: finish native field caret phases/timing (including selected-text end caret), preserve user-selected ranges when opening unmatched custom text, measure PageUp/PageDown, repeat/autoscroll and remaining modifier/clipboard paths; then resume the all13-preset and applet-wide inheritance gates. Family combo, typed-document raster, persistence, modern DPI/viewer/physical-pointer scaling and full functional-level/profile acceptance remain incomplete.

Final source27 pixel results: `official27-summary.json` passes24/24 initial full-window comparisons (5,918,400 pixels, zero differences, no masks) across the three native configurations and two Linux resolutions. `official27-fresh-summary.json` passes15/30 expanded full-window comparisons at800; the remaining15 each differ by13 pixels in the selected-field end-caret column (195 total differing pixels). Unmatched18.5/99, Home, End and typed2 states are now exact in all three references. Selected-field caret animation/end-caret drawing is a genuine missing behavior, not accepted by selecting an off-phase native frame. Preserve these failures and hold promotion.


Caret follow-up: source31 resolves the measured selected-field end-caret failures and adds live preference/lifecycle handling.132 targeted tests pass;108 full-window comparisons are exact, split54 matched-native800 and54 fixed-region Linux1280 checks. Both engine identity and large-window repaint costs are explicitly recorded; no app/theme/modern-profile completion or visibleVM promotion. See [WORDPAD_CARET_PERFORMANCE_2026-12-20.md](WORDPAD_CARET_PERFORMANCE_2026-12-20.md).
