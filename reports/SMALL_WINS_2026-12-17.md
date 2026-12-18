# Small wins — 17 December 2026

Development VM release **ed0d368b13f71f72** contains eleven new bounded fixes plus the previously committed window-identity correction, now delivered. This is twelve delivered improvements, not twelve newly discovered defects. Control Panel and Explorer as a whole remain incomplete.

| Item | Correction | Acceptance scope |
| --- | --- | --- |
| 1 | Damaged Recycle Bin INI/UTF-8 metadata and invalid original paths no longer abort the listing | Valid neighbours stay visible; damaged data retained |
| 2 | An inaccessible stored Trash item no longer aborts other entries | Per-entry failure and recovery |
| 3 | Recycle Bin respects an absolute XDG data directory | Default, explicit override and invalid-relative fallback |
| 4 | Restoring an already removed entry gives a useful file error | Existing error handler receives FileNotFoundError instead of empty StopIteration |
| 5 | Recycling Trash or its ancestor is rejected before moving/writing metadata | Clear error replaces kernel EINVAL; final symlinks remain ordinary recyclable links |
| 6 | Invalid NUL paths are excluded from Recent Documents | Good history entries preserved |
| 7 | An inaccessible recent document does not break the Documents menu | Other entries remain available |
| 8 | Recording a cyclic or stale document link does not propagate a resolver exception | No history mutation for unsuccessful document access |
| 9 | Fractional Move/Size input accumulates rather than discarding every subpixel event | Positive/negative motion; equivalent coalesced input; original bounds retained |
| 10 | Copying a folder through a symlink alias cannot copy it into itself | Reject before destination creation or recursive copy |
| 11 | A replaced folder-tree node can load again | Clear stale expansion state; ignore old load request |
| 12 | Distinct windows with identical values retain separate identities | Previously committed 4a82029; newly deployed in this release |

## Evidence

The installed-baseline candidate passes **79 relevant unit tests**, including **14 new test methods** in this batch. Before-failure receipts are retained for the recovery, fractional-motion and Explorer cases. Explicit self-recycling was already rejected by the kernel; item5 improves the rejection point and error, and is not claimed as a newly discovered successful destructive operation.

Owned Xvfb/XTest checks at800×600 and1280×720 exercise actual desktop Recycle Bin double-click, Close, Start and Escape with corrupt metadata present. The production Documents catalog is queried directly; submenu navigation is not claimed by that check. Screenshots and source fingerprints: `private/small-wins-20261217/release-ui-{800x600,1280x720}/`. The previous identity Close/Alt+Tab fixture remains separately documented.

Actual UID1001 guest checks pass ten disposable workflows: XDG location, damaged Trash metadata, restore/readback, stale restore error, recent invalid path, recent cyclic link, alias self-copy rejection, refreshed tree loading, fractional movement and window identity. These are actual installed Python/backend checks, not ten GUI workflows. `private/small-wins-20261217/guest-effects-final.json` records them. QMP mouse double-click opens Recycle Bin, Alt+F4 closes it, pointer opens Start and Escape dismisses it; full guest captures are `guest-recycle.png`, `guest-start-pointer.png` and `guest-after-smoke.png`.

Complete installed source equals the reviewed candidate: `installed-normalized-exact.json` has no changed files. Initial comparison reported only local0664 versus extraction0644 modes; source bytes already matched. Candidate modes were normalized to the existing installed0644 policy and the full comparison repeated. The failed receipt remains preserved. An initial guest fixture failed because UID1001 cannot traverse the developer home; the corrected harness stages only the reviewed fixture in a temporary readable directory and cleans it afterward. Neither failed setup is counted as acceptance.

Host-only metadata timings over100 samples: Recent Documents15 entries median0.064ms/p950.073ms; Trash15 valid+5 corrupt entries median0.965ms/p951.006ms. These are not guest response or boot measurements. No runtime packages, services or assets were added. No laptop volume changes.

Recovery and working checkpoints are verified: `before-small-wins-20261217` and `small-wins-validated-20261217`.

## Limits and next work

No painter, icon, font, control dimensions or menu artwork changed. Captures show the retained layout; this batch does not establish new original-Windows pixel acceptance or native120dpi appearance. Fractional-motion and tree tests are functional model tests; actual fractional guest pointer movement remains to be qualified.

During guest smoke, Ctrl+Escape after closing Recycle Bin did not visibly open Start; pointer opening worked. The capture is retained as `guest-start.png`. Do not infer full shell keyboard/focus acceptance from the pointer smoke. Follow up with the bounded folder/focus work rather than claiming that pre-existing area complete.

Two additional focus defects are being corrected only in the private folder candidate: Taskbar Properties Help ownership and Advanced raising the backing desktop over its newly opened folder. They are not included in this VM or the twelve delivered count. The full folder migration remains held for its remaining input, ownership and120dpi rendering gates.
