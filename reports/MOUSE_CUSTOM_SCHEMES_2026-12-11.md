# Mouse custom schemes — implemented subset

Save As and Delete now work for named custom pointer schemes. Definitions retain
the installed base scheme and selected CUR overrides, so actual shell cursor
application continues through the existing validated consumer. Saving, selecting,
replacing and deleting are pending edits; Apply commits runtime and the atomic
preferences file, while Cancel discards them. Deleting a definition preserves the
current pointer combination. Installed schemes cannot be replaced/deleted; names
are bounded and case-insensitive for replacement. Long selected names are clipped.

F1 Help and disabled-control tooltips explain factory deletion, Use Default,
trails and General Change. General Change means Windows driver replacement;
turning it into pointer browsing would change native semantics. The delivered
Pointers Browse already validates CUR and changes the selected pointer role.
Linux driver configuration and pointer trails remain unfinished software work.

Validation: 11 backend unit tests passed. Extended `dev/check_mouse.py` passed in
owned Xvfb at 800×600 and 1280×720 under 60-second per-run limits. Each final run
contains 15 scenario entries and 67 native command/region comparisons with zero
differences. New scenarios exercise focused Enter Save, pending isolation/Cancel,
real cursor Apply, saved selection, No/Yes Delete, current-combination retention,
persisted removal and F1 reasons. Unit cases cover invalid/builtin names,
case-insensitive replacement, independent definitions, Apply/reopen/Cancel and
failed backend restoration. Existing fixture cases retain actual X11 mapping,
acceleration, pointer CUR/hotspot and rollback/persistence checks.

Evidence: `private/mouse-custom-schemes-20261211/accepted-800/report.json`,
`accepted-1280/report.json`, screenshots/logs and `source-manifest.json`. Both runs
use the previously pinned secondary candidate with only the changed Mouse source
modules overlaid; production Shell was not edited. Source digests were checked
unchanged after validation. The report helper's generic checkout digest does not
replace this execution manifest. Two earlier retained failed runs came from a
new fixture block mistakenly placed after window destruction; moving the block
before destruction fixed this test error before final validation.

The existing sealed original IE4 OSR2.5 Mouse 64-state command matrix independently
accepts enabled Save and focused/pressed/leave Delete HWNDs including margins.
The shared command implementation and geometry were not changed. This is no new
primitive propagation or classic/Plus whole-applet acceptance: independent native
Save dialog/open-combo/profile states and physical guest input are still missing.
The reusable name dialog was reused; its full native Mouse Save dialog visual
parity is not claimed. No package, service, architecture or private input added.
