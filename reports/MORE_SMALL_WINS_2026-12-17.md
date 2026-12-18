# Second small-wins batch — 17 December 2026

Development release **a8427feb2aa0fd18** delivers eleven bounded corrections. Ten were selected from reproducible failures; actual guest validation discovered the eleventh. Six runtime modules changed. No painter, font, icon, control dimensions or package dependency changed. This is not complete applet or global keyboard acceptance.

| Item | Fixed behavior |
| --- | --- |
| 1 | A deleted Cut source pasted into its former folder now reports failure and stays on the clipboard instead of falsely succeeding |
| 2 | A regular-file copy that fails during buffered close removes its own partial target; a pre-existing target is preserved |
| 3 | Right-arrow can retry a failed initial folder-tree load instead of getting stuck expanded and empty |
| 4 | Invalid date/time edits are validated before timezone, NTP or clock writes |
| 5 | Clock recovery can derive an existing generated fixed-offset timezone without depending on its optional local TZif file |
| 6 | A date/time rollback failure no longer hides the original apply error |
| 7 | Shared preference recovery still attempts session restoration when backend restoration fails |
| 8 | Shared preference recovery preserves the original apply exception and chains recovery errors for diagnosis |
| 9 | Preference saves use a unique owned temporary file, avoiding stale symlink overwrite and overlapping-save collisions |
| 10 | A delayed clipboard response for a closed Run instance cannot modify a newly opened instance |
| 11 | Start-menu hit filtering uses the taskbar surface's own boundary; extra desktop icons no longer make early menu rows ignore clicks |

## Validation

The final pinned candidate passes **147 related unit tests**, including **22 new test methods**; zero failures, errors or skips. The new methods include countercases and retained-behavior checks, not22 separate defects. Final installed code also passes those22 new methods as UID1001, using disposable files and mocked clock, clipboard and settings services. No system clock, timezone, NTP, laptop volume or real mixer setting was changed by those tests.

Evidence index: `private/small-wins-2-20261217/{scope-delivered,installed-final-exact,unit-summary,guest-tests-final}.json`, `units-final-147.log`; individual before/after receipts are linked by the Explorer and DateTime reports. Existing Audio, Keyboard, Regional and Sound controller tests are included in the related regression run with fake backends. Shared preference tests cover both recovery failures, stale temporary symlink preservation, failed replacement cleanup and two deliberately overlapping saves.

Owned XTest Start→Run typing and Cancel checks pass at800×600 and1280×720 on both sparse and ten-file desktops. The populated baseline failed before the boundary fix: Root's larger desktop hit-prefix index was applied to the shorter taskbar list and filtered out Run. Actual guest mouse input reproduced that failure with the old taskbar module and then passed after the one-module correction. Final guest captures show Run opening, accepting `calc`, closing with Escape and reopening empty: `guest-fixed-run-{open,typed,reopened}.png`. The first Programs→Accessories submenu is also visibly reachable in `guest-fixed-programs.png`. Five additional contracts exercise real TaskbarLayer draw/forward methods with a fake shell, including restoration on exceptions. That bounded unit seam is not represented as physical input.

Existing Start Escape/keyboard/context checks pass at both viewport sizes. The unchanged inactive Calculator comparison remains0 differing pixels against the three prepared classic, IE4 and Plus captures. That result applies to the measured Calculator state, not the entire Start menu, Run dialog or release.

The entire exported final guest source matches the reviewed candidate, including modes. Intermediate release6696a56c15656e6e is superseded; it contained the first five modules but retained the pre-existing populated-desktop Start bug. Final releasea8427feb2aa0fd18 adds the independently tested taskbar boundary correction. Verified checkpoints: `before-small-wins-2-20261217` and `small-wins-2-validated-20261217`.

The142-test intermediate suite and the147-test final suite took approximately0.106s and0.125s respectively on the host test runtime. These are regression-run timings, not guest input-latency or boot benchmarks. The fixes add no applet-click installation step or runtime service.

## Rejected gate and remaining discrepancies

An early proposed universal Run arrow-selection change was rejected and removed after real classic/IE4 VM captures showed different behavior. The original Ctrl+A comparison did not establish equivalent classic selection; subsequent tests used Shift+Home. Both originals were restored with0 framebuffer differences and unchanged media identities. See `RUN_KEYBOARD_VARIANTS_2026-12-17.md`. Existing Win95LX caret behavior is retained; new model checks are not a claim that it matches every release.

Ctrl+Escape from the fresh guest desktop opens Start. The earlier fast post-folder-close smoke failed before the taskbar boundary correction. On the final release, five repeated actual guest Recycle double-click→Alt+F4→Ctrl+Escape→Escape sequences pass with550ms key settling; `final-ctrl-smoke.json` records the visible-menu probes. The isolated reproduction also passes. This is bounded coverage, not a latency measurement, proof of every focus context or an additional separately counted keyboard fix. No speculative focus change is included. Partial selection, profile-aware Run behavior, independent Run layering, known Run geometry/text differences, and full clipboard integration remain incomplete. Date/time and settings recovery failures were injected; live privileged hardware/service failure acceptance is separate. RTM/OSR1 are not tested.

The two additional Taskbar Properties Help/Advanced corrections remain in a private folder candidate and are excluded from this delivered count. That candidate must be deliberately rebased onto the current runtime and pass its remaining gates before release.
