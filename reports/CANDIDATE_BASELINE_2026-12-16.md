# Complete baseline identity correction

Actual Calculator guest input exposed a heading-hover defect not reproduced by
the initial isolated host candidate. A read-only complete source export from
installed release57de2e3529bcb865 revealed that the host package contained newer
draft Shell/Start-menu/namespace modules, added applets and different/missing
native artifacts. Comparing only seven inspected modules or intersecting Python
filenames did not establish complete runtime identity. This was a test-baseline
mistake, not evidence that an unchanged guest had passed the gesture.

The exported tree is private at
`private/calculator-delivery-20261216/installed-source/src`; the archive is retained.
`tools/candidate_scope.py` now compares every non-cache file's SHA256 and mode,
including additions/removals and native.so files, against exact allowed relative
paths. Symlinks, unstable reads and receipts inside either input tree are refused.
It re-inventories both trees before publishing the receipt. Five unit tests pass,
including a matching applet hiding an unrelated Shell change. The old candidate
correctly fails this new gate; the failed receipt is preserved at
`private/calculator-delivery-20261216/rejected-old-host-scope.json`.

This does not invalidate independently captured original pixels or actual Mouse
guest Save/Delete effects. It narrows earlier host acceptance to its pinned
candidate, and withdraws blanket assertions that the host package was the full
installed counterpart. Calculator, Minesweeper and Network owners are rebuilding
affected input candidates from the full exported baseline. Final genuine guest
input remains mandatory even after a matching source audit. Host and guest GTK
versions, environment and native compiled dependencies still need separate
identification; a source audit is not behavior or pixel acceptance.
