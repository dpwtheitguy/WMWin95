# Themes preview keyboard discovery — 19 December 2026

The prepared Plus95 reference demonstrates a remaining input discrepancy: Space on the focused **Close** command button leaves the preview alive during key-down and hold, then closes it on key release. Win95LX `ThemePreviews.key` currently calls `destroy()` on key-down. This is a discovered defect, not a completed fix.

## Independent evidence

Private packet: `private/theme-preview-button-native-20261219`. The reference is the prepared OSR2.5 Plus configuration; these observations do not establish RTM/OSR1 behavior or new binary-version qualification. Its initial Desktop Themes selection is **Inside your Computer (high color)**. No theme is applied.

`probe.py` first opens Pointers, Sounds, etc. from the already open Themes sheet and switches to Sounds. The subsequent `space/probe.py` selects Start Windows, sends two Tabs, and captures focus before Space-down, held, released and settled. Visual inspection shows **Close**, not Play, owns focus. The preview remains visible on down/held and is absent after release. Captures are800×600 guest framebuffers without scaling. `space/play-focused.png` is a misleading original filename retained unchanged: it actually shows Close focused.

`space-play/probe.py` uses one Tab instead. Visual inspection shows the filename edit selected; it is not a Play test either. Space on the edit does not close the preview. This suggests the native Play control is skipped in this observed traversal, but does not establish every tab-order path, disabled-state behavior or button styles. Both failed Play-target assumptions are preserved and excluded from Play acceptance.

Each sequence saves a new checkpoint, restores it in `finally`, compares the raw restored framebuffer and mounted media, and restores the original running execution state. Each restoration has0 differing pixels and identical media. No sound device is configured in this reference process. The packet includes executable probe inputs, before/after screenshots, checkpoint metadata and SHA256 capture inventories in `evidence.json`.

## Required next implementation/validation

1. Establish exact native Close pressed pixels and explicit Play button styles/focus with a native child-control probe; do not infer Play behavior from these mislabeled attempts.
2. Add a failing actual GTK Space-down/hold/release regression for Close. Compare with the unmodified runtime before correcting it.
3. Implement release activation, repeat suppression and cancellation on focus transfer/teardown through existing control conventions. Preserve Return's independently measured behavior; do not change Play semantics speculatively.
4. Validate at800×600 and1280×720, including repeated key-down, owner destruction with Space held, focus loss, pointer/key overlap, Cancel/reopen and sound child cleanup.
5. Complete the other applicable reference gates before propagating a shared control change. These captures alone do not accept a new release or the whole Themes applet.

No runtime patch or user VM reset is delivered in this discovery pass. The tested V26 release remains active. No dependency was added. A host measurement attempt lacked Pillow; the existing project's raw PNG reader supplied the actual capture inventory instead.

## Candidate correction and regression

A scoped candidate in branch `codex/theme-audio-gui` now arms Close on unmodified Space-down and activates once on Space-release. It clears the arm on focus loss, local focus transfer, Escape, pointer press and destruction. Return and Play retain their previous action paths. The candidate does not add a speculative keyboard pressed raster.

Seven handler contract tests pass, alongside twelve audio fixture/dependency tests (19 selected tests total). The initial test helper needed AST source locations corrected before useful baseline results; that helper error is not counted as a product defect. After correction, the old handler fails key-down/repeat and modified-space expectations and lacks the new release handler. Only Close's ordinary Space timing is established by native evidence; modified-key cancellation is defensive and requires native follow-up.

`private/theme-close-key-20261219/check.py` exercises actual GTK/XTest key delivery with the real class's handlers and reserved shortcut binder in a minimal window on an owned Xvfb. Baseline closes on Space-down and fails; candidate stays alive on down/hold, closes on release, and survives release after local focus moves to the list. These are actual input results, not full Themes launches. A complete-tree scope receipt proves only `win95lx/apps/theme_previews.py` changed from the pinned baseline. No source assets or dependencies change.

**Delivery remains held.** Full non-admin guest Themes launches at both viewport sizes, real window focus transfer, auto-repeat (including X11 synthesized release/press), owner teardown while held, pointer/key overlap, native pressed pixels and applicable reference-profile gates remain to be completed. User VM remains V26. Evidence files preserve the baseline failure and candidate success; this does not close the applet acceptance requirement.


## Full guest follow-up and visual hold

The candidate passes seven full Themes preview workflows at each800×600 and1280×720 as actual desktop UID1001: release activation, held-key repeat, Tab cancellation, Ctrl+Tab cancellation, Escape cancellation, actual X11 window-focus transfer and direct owner destruction while Space is held. The held-key case records10 Space key-down events without early activation. There are14 executed flows/7 distinct workflows,36 screenshots. Each durable `systemd-run --wait --pipe` terminal receipt exits0. Run durations8.695/8.749seconds are workload durations, not response latency. Source/art inventories are verified before and after; no Apply or playback occurs. Unit scope is now9 Close handler tests plus12 audio fixture/dependency tests,21 passing.

Private evidence: `private/theme-close-key-20261219/qualified-v4`, archive SHA256 f79f0e170158256e40c1d963806fb8ec9457da5d9080469e810e65a71c8cd26e. Earlier v1 staging fails before GUI because one source mode0664 was normalized to0644; v2/v3 retain original modes and pass their stated input scopes. No app defect is inferred from the packaging failure. Full source differs only in theme_previews.py; runtime V26 is unchanged.

The first full-window candidate revealed missing keyboard pressed feedback. Binding Close's armed Space state into the existing pressed painter reduces the exact75×23 native button difference from461 to80 pixels at both tested guest sizes. The remaining80 pixels are the focus rectangle: native uses alternate black/system-face pixels, while the current shared painter draws a solid outline. The native normal→Space-down button itself changes381 pixels. `pressed-comparison.json` and raw captures preserve these measurements. Current settings and the native Inside your Computer pending selection differ outside this named stock-gray button; this is no whole-window or full-theme claim.

**The visual gate remains held.** Do not promote the candidate as pixel perfect. Next: correct the scoped dotted focus raster using independent native states and verify normal/focused/pressed/cancel at both sizes. Do not change the shared default across consumers until its applicable classic/IE4/Plus gates are satisfied. Full user-device and remaining theme-sensitive state checks remain.

Restoration correction: earlier prose called the reference originally paused. Its checkpoint JSON actually records **running** for all three sequences. Each script pauses to verify exact restored pixels/media, then resumes when the saved `running` field is true. The paused `restored.json` is an intermediate readback, not the final execution state. The checkpoint metadata takes precedence over the earlier prose.


## Dotted focus correction — V6 QA packet

The applet now clears the even-phase pixels of its Close focus perimeter to ButtonFace, retaining the existing command-button geometry, text and pressed painter. This measured exception is scoped to Themes Close; the shared default and other applets are unchanged. Two raster contracts cover the80 cleared perimeter pixels and unfocused no-op. Eleven Close handler/raster tests and the full selected245-test Themes suite pass;3 audio dependency tests also pass. These are scoped suites, not whole-project totals.

V6 full guest testing passes the same7 workflows at each800×600/1280×720 as UID1001, now preserving26 captures per size (52 total). The held case records12 Space key-down events and captures the actual button after repeated input. Durable terminal exit0 is recorded at each size; workload durations9.456/9.452seconds do not measure per-action latency. The fixture's private HOME/settings remain unchanged; no Apply or audio playback is performed. Visible V26 has not been replaced.

Eight sealed region comparisons through tools/compare.py pass with **0 differing pixels out of1725**, no masks: normal, keyboard-focused, Space-pressed, and held after repeat at each Linux viewport. These compare the native800×600 stock-gray Plus reference's exact75×23 Close region [299,443,75,23] with [179,367,75,23] in the cropped Linux preview. They do not establish a native1280 reference, whole-window equivalence, other theme roles/colors, mixed pointer/key input, other profiles or arbitrary viewer scaling. The native pending theme and Linux Current settings differ outside the named button.

Private packet: `private/theme-close-key-20261219/qualified-v6`, archive SHA256 dc8db6eda720f029ce29ab6c3763a527f33b9711be1913166ba812633f47c544. `compare-v6` contains exact reference-hashed configs, reports and triptych images; `comparison-summary-v6.json` indexes all eight. The earlier80-pixel hold is resolved for these named states. The candidate remains off the visible VM pending remaining applicable reference/full-window/physical-input delivery gates. RTM/OSR1 acceptance is not inferred. Missing profile evidence remains untested.
