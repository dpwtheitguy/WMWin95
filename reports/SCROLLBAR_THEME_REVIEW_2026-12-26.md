# Scrollbar color inheritance review

The findings below describe the pre-fix baseline. Subsequent fixes and passed/failed
results are recorded in [the fix report](SCROLLBAR_THEME_FIXES_2026-12-26.md).

## Validation result — 26 December 2026

**Not accepted as a complete scrollbar pass.** Current targeted tests pass:
12 scrollbar/preview-scroll methods and19 combo-list methods,31 total.
Logs and exact source hashes:
`/home/dwilson/Documents/Windows95/private/scrollbar-validation-20261226/`.
The12 include two unrelated mnemonic tests; do not interpret31 as31 distinct
scrollbar visual scenarios. The contrasting Cairo test exercises two custom
role vectors at three positions plus Window-track exceptions.

Existing guest evidence has two passing default Notepad thumb samples and
seven failing Sports thumb samples. It is reused negative evidence, not a new
guest capture or evidence for every bevel, arrow, track or consumer. Confirmed
source defects remain unchanged. No repair was requested or deployed here.

A fresh isolated QA preflight stopped before GUI mutation: its guarded
maintenance command exited1 without diagnostics. Unprivileged SSH independently
confirmed hostname `win95lx-clockqa` and KVM; it did not establish the failed
guard's cause. No fresh guest acceptance is claimed. The user's visible VM was
not controlled. Fresh physical input, live GTK color refresh, and full native
pixel comparisons remain outstanding.

Scope: quick implementation-family audit, not full scrollbar pixel/input acceptance.
The user requested representative palettes instead of repeating every theme.
No visible VM session was interrupted and no UI fix was deployed in this review.

## Findings

* Shared Cairo `shell/scrollbar.py` resolves Face, bevel, arrow and track roles
  through the appearance runtime. A new regression renders two contrasting
  custom role combinations at top/middle/end, including the Window-track
  exception. All eight methods in `test_scrollbar_rendering.py` pass under
  `/usr/bin/python3`. This is renderer evidence, not full consumer acceptance.
* GTK `shell/accessories.py::_scrollbar_style` hardcodes stock gray thumbs,
  buttons, bevels and track artwork. `control_panel/system_colors.py::css_colors`
  supplies no scrollbar overrides. Shared metadata does not repair those CSS
  literals. Existing actual guest evidence confirms Sports thumb failures in
  live/fresh Notepad (both orientations), WordPad and both file-dialog paths:
  observed192,192,192 versus expected176,224,160 (seven failed samples).
* Event Viewer calls the same GTK styling helper; its inheritance is at risk
  from the shared CSS, but no new Event Viewer framebuffer pass is claimed.
* System Information constructs two Gtk.ScrolledWindows without calling the
  shared helper. Both require explicit coverage; they are not automatically
  accepted by a shared-renderer pass.
* Cairo artwork callbacks and the Themes miniature preview remain separate
  paths: cached/native artwork needs its own role identity and refresh check.
  Source reuse is not enough to infer all consumer pixels.

Existing negative guest evidence:
`/home/dwilson/Documents/Windows95/private/clock-vm-20261220/scrollbar-color-audit1-result.json`.
Saved independent classic/IE4/Plus native role-vector captures:
`/home/dwilson/Documents/Windows95/private/wordpad-current-20261220/native-notepad-scroll-color1/`.
Those captures still need role analysis before changing GTK track/arrow roles.

## Focused follow-up

Analyze saved native vectors, correct shared GTK roles, then exercise each GTK
consumer with default, Sports and a contrasting custom palette, live and fresh.
Include arrows/thumb/trough/corner, no-overflow and pressed/disabled states,
horizontal/vertical directions and actual scrolling. Preserve native white-track
exceptions. Expand theme coverage only for theme-specific artwork, metrics or
failures. This representative color gate does not establish all-theme native
pixel parity or RTM/OSR1 acceptance.
