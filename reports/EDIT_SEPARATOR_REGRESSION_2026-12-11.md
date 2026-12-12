# Explorer Edit separator regression

The Edit row producer returned two consecutive separator entries after Undo.
The shared renderer correctly drew both, producing two bevel lines plus an
extra9-pixel group gap. Removed only the duplicate `None` in
`src/win95lx/explorer/edit_commands.py`. No runtime row normalization or menu
renderer change masks malformed producers.

Independent native capture:
`private/edit-separators-20261211/native-edit-empty.png` and
`native-edit-menu-crop.png`. On the prepared OSR2.5 IE4 reference, Explorer's
Windows folder Edit popup visibly contains one separator after Undo and one
before Select All. The popup rectangle is `[69,67,156,143]`; separator bevels
are absolute Y90/91 and167/168 (gray128 then white255). Pointer is parked away
from the popup; no selection is visible and Cut/Copy are disabled. Input,
source hashes and profile/version provenance are in `input.json` there.
Prepared-reference metadata records Windows4.0 build1111 C,8-bit,96DPI; these
values were previously probed for that VM, not re-read by this input capture.

The `native-edit-selected.png` capture attempted Home to select an item but did
not visibly establish selection. It is excluded from selected-state acceptance.
No classic, Plus, RTM or OSR1 runtime comparison is claimed for this fix.

Added one structural regression across48 EditContext combinations: selection
count, entry count, clipboard presence, destination writability and selection
transferability. It rejects leading/trailing/adjacent separators, preserves
exactly one after Undo and before Select All, and checks neighboring command
identities. All ten Edit test methods pass, including existing availability and
file-operation checks. Log: `private/edit-separators-20261211/unit-tests.log`.

Native capture and unit tests establish the reported duplicate separator defect
and its producer correction. Actual guest full-menu rendering/input comparison
is a separate parent delivery gate; this report does not claim whole-popup
pixel equality or complete Edit command parity.

Parent delivery: final guest release9e2b2071f316e8e8 includes the producer fix.
`private/taskbar-followup-20261211/guest-edit-single-separators.png` is an actual
keyboard-opened Edit menu with one bevel per group. No whole-popup pixel match
is claimed from this screenshot.
