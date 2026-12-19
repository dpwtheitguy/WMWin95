# Desktop Themes: native desktop versus window icon ownership

The original Plus95 gate disproves the preceding address-icon candidate. **Do not promote bcf4fdc's address replacement or treat its selected-icon oracle as native acceptance.** Nature's Icons-only Apply changes the desktop My Computer/Recycle Bin icons, while existing and newly opened My Computer windows retain their application icons. Address, caption and the complete right-hand status panel remain unchanged in the native before/after captures. The native task button also remains stock.

## Native evidence and discovery

`private/theme-address-native-20261219/plus-icon3` preserves the authored Win32 probe, deterministic i386 builder/binary, actual chooser selection `Nature (high color)`, native checkbox readback `[0,0,0,0,1,0,0,0]`, desktop butterfly/bin effects and a newly opened My Computer window. Main/window-control rectangles and the swapped-button setting are recorded. This is actual original Themes Apply, not a registry-only or simulated provider test. The fresh recovery checkpoint restored with0 differing pixels, equal media and running state. `plus-icon2` independently restored0 as well.

The first attempt is rejected: its `BEFORE` PNG filename collided with checkpoint `before.png`, destroying its baseline and producing a false restore mismatch. Subsequent state files use a `state-` prefix, and the later full-width color capture helper refuses existing output paths. The first failed packet stays intact. No native restore defect is claimed.

Native Icons-only before→after differences are0 in caption `[105,70,15,16]`, address `[160,158,20,17]`, and right status panel `[390,503,216,19]`, despite a visibly changed desktop. These are named state-transition regions, not whole-window equality; selection/content and surrounding windows differ. The task icon's stock appearance is observed, without a separate exact task-region claim.

## Corrected implementation and tests

The address band returns to its original stock behavior. `theme_icons.window_icon` resolves My Computer's caption/task/status artwork from the pre-theme defaults, while `shell.images`/`small_images` continue supplying the selected desktop/namespace artwork. Other application keys retain their current mappings. This uses existing decoded objects and no painting-time file access, package, service or new private artwork.

The selected unit suite passes124 tests. The public real-input preset fixture now compares four rendered cells (caption/task/address/status) to their expected stock window composition and keeps desktop icon provider checks independent. It supports a seven-component pass and an Icons-only pass. Unselected component preservation is checked in the final fixture. This corrects an earlier test which incorrectly expected a desktop icon in the address bar.

Initial real guest results:13 presets × two resolutions × two component scopes =52 runs, with208 expected-composition icon-cell checks. Seven-provider workload durations20.735/23.597s and Icons-only14.863/15.164s include artificial pointer/key/pump waits; they are not UI latency measurements. Both sizes use owned Xvfb under UID1001/cgroup supervision. Final stronger-fixture results and hashes are recorded separately below after completion. No complete Themes acceptance is implied.

## Pixel limits and next work

Independent stock IE4 screenshots match the corrected caption15×16 and address20×17 crops exactly. The prepared Plus reference's stock icons are one pixel to the right: current-caption86/address100 pixel differences remain. The cause is not established as a Plus feature; do not silently average these references or shift all profiles. This pre-existing stock-art/anchor discrepancy remains a Plus pixel-promotion hold. The visible VM remains V27; no candidate in this report has been activated.

Full-width My Computer color calibrations are now captured separately for classic, IE4 and Plus (`private/explorer-role-cal-20261219`). Each completed and restored its checkpoint with0 pixel difference/equal media/running state. The eighteen IE4 toolbar/address artwork pieces match their original staged stock source exactly; Plus differs in the fixed address icon only. Two unique calibration signatures classify all pixels of all18 parts with zero unexplained pixels in IE4 and Plus. This prepares semantic color binding, not a delivered binding or native theme-color acceptance. Classic's different chrome is kept separate.

Continue with toolbar/address role planes and native theme-color held-out captures, then applied fonts/metrics and final full-applet workflows. Screen saver preview remains deferred by user request. RTM/SP1/OSR1 and unprepared release evidence remain not_tested. This applet is incomplete.


## Final stronger-fixture evidence

The final fixture passes all52 runs and208 window-cell composition checks, now also verifying that unselected components retain their actual captured state. Each successful scope/size records143 captures (572 total); these are13 presets × four scopes/sizes, not52 distinct presets. The actual V27 negative run fails on the caption cell, demonstrating the pre-existing desktop-to-window icon leak. It is not the withdrawn address oracle's negative run. Durable terminal exits are0 for all four successful services and1 for that deliberate old-source run.

Evidence: `private/theme-window-icons-20261219/evidence-final-v2.tar`, SHA256 `66edc16eeb1b3ff87afe31f728dc473f8eb085525a62c396d064c75d98be454a`; candidate source manifest SHA256 `95ba378067975e020ce2735cf96a7dc624e86883e2e3aef8a8aeca82dd7fb517`. This is193 files, exactly three changed from V27: theme_icons.py, shell/app.py and shell/computer_view.py. Four-workload durations are20.733/23.495/14.827/15.076s. Active release and all12 normal-user preference hashes/modes remain unchanged; the candidate has not been activated.

The private color-preparation script `private/explorer-role-cal-20261219/prepare_roles.py` produces18 bounded coordinate planes and a source/reference-hashed index under `planes/`. All18 stock source pieces match IE4 exactly;17 have identical default pixels and role coordinates in Plus. Address-left differs by100 stock pixels/28 role coordinates around the fixed icon, and must not receive an averaged map. These outputs are candidate asset preparation only: no installer registration or runtime binding is claimed. Runtime work must preserve qualified palette coverage when repeating one-pixel address-middle/toolbar-end strips; existing LiveContext.fill does not propagate a registered image mask as paint does. Qualify any shared coverage change and use a held-out native theme-color state to establish brush phase.
