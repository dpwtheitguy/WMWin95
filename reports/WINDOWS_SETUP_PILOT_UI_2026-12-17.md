# Windows Setup Diagnostics tools pilot — UI inventory and wiring plan

**Planning only; applet incomplete.** No source, VM, package or reference changes. Read-only inventory receipt: `private/windows-setup-pilot-ui-20261217/inventory.json`. The installed snapshot `private/small-wins-2-20261217/guest-src` matches the inspected working bytes of Add/Remove, its setup backend, Event Viewer and the core event producer. `apps/addremove.py` is treated as owned/dirty shared work and is not edited.

## Actual starting point

The delivered Install/Uninstall package service is separate from Windows Setup. `default_backend()` loads the design-only functional catalogue and optionally merges managed programmes from PackageClient, but creates SetupBackend without a mutable component service. ReadOnlyPackages reports every component state as unknown. No Diagnostics tools entry exists. The present catalogue contains43 design/compatibility entries, not43 delivered optional features. The separate functional_profile backend report is not proof of deployed Setup UI integration and must not be substituted for this pilot.

Event Viewer currently ships and is reachable through eventvwr and System → Performance → Diagnostics. Core producers/storage are separate under win95lx/logging, /var/log/win95lx, journald and win95lx-log-reader. The pilot may remove/reinstall the viewer/tools payload and its reachable launchers; it must not remove those producers, logs, reader policy/service or shared Python/GTK/systemd dependencies. A checked preference alone is not installation acceptance.

Recommended minimal UI data: one new **Diagnostics Tools** group with one accepted **Event Viewer** leaf; final IDs belong to the typed backend contract. This is a Linux integration component label, not a claim that original Win95 shipped Event Viewer. Initial installed state must be authoritative, adopting the currently delivered viewer when its real payload is present. Never default it absent because a new state file is missing. Core logging is explanatory protected functionality, not a removable checkbox child.

## Native control inventory

All three prepared references are OSR2.5 configurations. Main APPWIZ is367×443; Windows Setup page341×349 at(13,51), 96dpi,8-bit. Main list is SETUPX's owner-drawn ListBox, **not a TreeView**; rows18px, checklist glyph11×11.

| Main Windows Setup control | Original local rectangle / behavior |
|---|---|
| Three tabs; caption context Help and Close | Original shared sheet; Ctrl+Tab/Shift+Ctrl+Tab and Escape/Alt+F4 |
| Instructions and Components label | (24,62,320,46), (24,106,77,15) |
| Components ListBox1016 | (24,123,320,94); one Tab stop, selection, scrollbar, checkbox/partial state |
| Space required / available | (231,227,84,13), (231,243,84,13); queried values, not invented MB |
| Description group/text and selection count | (24,261,318,98), (33,279,302,39), (33,332,194,15) |
| Details1097 | (253,327,80,23), Alt+D |
| Have Disk104 | (261,366,80,23); native available, this app's unregistered-media workflow remains disabled with reason |
| OK / Cancel / Apply | (121,410,75,23), (202,410,75,23), (283,410,75,23); initial native Apply disabled |

The enumerated footer Help exists but is **not visible**; do not add it. Details is347×379, no caption Help: instructions(14,33,318,46), Components label(14,77,77,15), ListBox1016(14,92,318,94), space values(221,196/212,84,13), description(23,251,299,42), count(23,303,206,15), nested Details1097(246,298,75,23), OK(177,342,75,23), Cancel(258,342,75,23). The captured Accessibility Details nested button is disabled; do not invent another level for a one-leaf pilot.

## Exact Add/Remove wiring points — do not edit shared file yet

- `default_backend()` (15): inject the typed diagnostics component service and actual catalogue entry; preserve PackageClient programme inventory and the installed snapshot/generation. No feature-ledger or broad compatibility-profile runtime dependency.
- `rows()` (161): current main group rows hardcode enabled=False. Enable only an authoritative, supported diagnostics group. Derive checked/unchecked/partial from pending children without disk/service queries during draw.
- `action()` (191): main page has no toggle branch. Add group-to-child pending edits, validated atomically. Do not pass a group ID directly to set_feature. A normal pointer checkbox and Space must use the same pending operation.
- `draw_content()` (168): replace the blanket compatibility-unavailable description only for the pilot. Show real selected/total count and planned bytes when backend supplies them; otherwise say unavailable. Do not conflate listing count with selected count.
- `ComponentDetails.rows/action` (320/334): expose only actual supported leaf state; child OK merges pending state, child Cancel/Escape discards it. Parent Apply/OK is the sole transaction boundary.
- Parent Apply worker (226–244): retain off-thread work and liveness guards, add authoritative failure readback/progress state. Busy controls cannot accept another transaction; cancellation must disclose whether commit is interruptible. Parent destruction must not report a late success.
- **Capability trap:** main programme Remove currently enables on backend.writable OR PackageClient. Making the component service mutable must not enable unrelated programme removals when PackageClient is offline. Scope programme and component capabilities separately.

## Concrete interaction contract

Initial Windows Setup retains the first-row selection (index0), keeps the list as one Tab stop and OK as default; Apply remains disabled until pending differs. Up/Down/Home/End move selection; Space toggles only an enabled selected group/leaf. Tab moves list → Details → available commands → footer; disabled commands are skipped with Help/tooltip reasons. Alt+D opens Details; Enter activates the focused command or default OK, without silently reinterpreting a list selection as Details. Double-click-to-Details needs its own native/input gate; it is not established by control metadata alone.

One pilot leaf means the shipped diagnostics group is binary. Do not invent a second optional tool or put protected core logging beneath it merely to manufacture a partial state. Preserve existing mixed-state rendering and use an explicitly fake two-supported-leaf control fixture for partial→checked→unchecked keyboard/pointer semantics; that fixture does not accept a second software component. Unknown state is not an unchecked installed state and is not partial.

Child Cancel leaves parent pending unchanged; child OK changes parent pending only. When idle, parent Cancel closes/discards all pending choices and performs no mutation. Apply commits without closing; OK commits then closes only on verified success. On preparation/permission/disk/stale-state failure, clear busy, retain requested pending choice, show an actual error and authoritative installed state, and never optimistically claim installed/removed. If recovery is incomplete, disclose it and require refresh/reopen before retry. Package/version rollback is not promised. Unchecking while the viewer is open must have an explicit close-first/refusal policy; it must never stop core logging.

## Acceptance matrix and evidence reuse

| Gate | Required pilot result | Existing evidence / gap |
|---|---|---|
| Classic / IE4 / Plus initial sheet, tabs, captions, footer | Preserve profile-specific frames/default states | `config/addremove-reference-profiles.json`; Dec10 native frames for each profile; bounded earlier frame/button comparisons reusable only for unchanged inputs |
| Windows Setup list checked/unchecked/partial, selection/focus/disabled/scroll | Physical pointer+keys at800/1280; retain control metrics | Existing Nov26 glyph/geometry and disabled-list evidence; enabled pilot rows and mixed transitions **not accepted** |
| Details | Actual child OK/Cancel/default/focus and owner teardown | IE4 Accessibility metadata/capture establishes compact geometry; no independent classic/Plus Details dynamic acceptance is inherited |
| Install → remove → reinstall | Real payload and launcher reachability change, reopen/restart state agrees | New guest transaction/effect evidence required; not covered by DOSBox/ScummVM APT delivery |
| Core log preservation | Append/read before,during,after; same protected storage/service and retained prior records | Existing core logging implementation only; new removal/reinstall preservation proof required |
| Failed apply, cancellation, destroyed window, external state change | No false success, safe readback/recovery, pending/Cancel semantics | Existing fake SetupController contract tests reusable as unit baseline; real pilot failures still untested |
| RTM / retailSP1 / OSR1 / OSR2 / OSR2.1 | No inherited acceptance | not_tested; prepared profiles above are OSR2.5 only |

Primary native metadata: `private/reference-tools/addremove-native-20261126/metadata/addrem-1.JSN` and `private/reference-tools/addremove-details-native-20261126/metadata/ardetail-0.JSN`. APPWIZ4.0.0.950 is shared; classic COMCTL32/SHELL32 are4.70.0.1146/4.0.0.1111, IE4/Plus4.72.2106.4. Plus mouse buttons are swapped; native pointer evidence must record logical mapping. Existing rejected/occluded Startup Disk captures remain excluded. No original VM changes are needed for this planning inventory.
