# Themes preview keyboard discovery — 19 December 2026

The prepared Plus95 reference demonstrates a remaining input discrepancy: Space on the focused **Close** command button leaves the preview alive during key-down and hold, then closes it on key release. Win95LX `ThemePreviews.key` currently calls `destroy()` on key-down. This is a discovered defect, not a completed fix.

## Independent evidence

Private packet: `private/theme-preview-button-native-20261219`. The reference is the prepared OSR2.5 Plus configuration; these observations do not establish RTM/OSR1 behavior or new binary-version qualification. Its initial Desktop Themes selection is **Inside your Computer (high color)**. No theme is applied.

`probe.py` first opens Pointers, Sounds, etc. from the already open Themes sheet and switches to Sounds. The subsequent `space/probe.py` selects Start Windows, sends two Tabs, and captures focus before Space-down, held, released and settled. Visual inspection shows **Close**, not Play, owns focus. The preview remains visible on down/held and is absent after release. Captures are800×600 guest framebuffers without scaling. `space/play-focused.png` is a misleading original filename retained unchanged: it actually shows Close focused.

`space-play/probe.py` uses one Tab instead. Visual inspection shows the filename edit selected; it is not a Play test either. Space on the edit does not close the preview. This suggests the native Play control is skipped in this observed traversal, but does not establish every tab-order path, disabled-state behavior or button styles. Both failed Play-target assumptions are preserved and excluded from Play acceptance.

Each sequence saves a new checkpoint, restores it in `finally`, compares the raw restored framebuffer and mounted media, and restores the original paused execution state. Each restoration has0 differing pixels and identical media. No sound device is configured in this reference process. The packet includes executable probe inputs, before/after screenshots, checkpoint metadata and SHA256 capture inventories in `evidence.json`.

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
