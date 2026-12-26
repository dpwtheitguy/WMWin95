# Classic Explorer spacing comparison

User screenshot: Screenshot_2026-12-26_15-22-17.png. Compared the prepared classic
configuration, without Desktop Update or Plus Themes, against the IE4-off/Plus-off
candidate. The prepared classic is an OSR2.5 configuration: Explorer4.0.0.950,
Shell324.0.0.1111. It does not establish retail RTM/OSR1 acceptance.

## Native views inspected

Fresh800×600 captures include C: with large icons, Windows folder in List mode,
My Computer in Details and Large Icons modes, Control Panel, and open File/View
menus. Original captures retain their actual contents, selection and focus. No
clock, pointer, font or border mask was used for the accepted menu region.

The first reference launch failed because its old ISO path no longer exists.
The installed reference boots without that CD. A visible disposable `-snapshot`
launch leaves its original disk unchanged. Initial captures taken before normal
Explorer readiness showed only the desktop and are rejected as window evidence.
An attempted close sequence reached native shutdown; the disposable guest was
reopened and the My Computer capture obtained through Explorer's /select route.
These failures remain in the private packet, not silently relabeled as passes.

## Measured findings

| Area | Native classic | Previous Win95LX | Result |
| --- | --- | --- | --- |
| Bitmap glyph shapes | MS Sans Serif8,13px cell | Same glyph points | Passed: exact glyph match |
| Heading origins, window-relative | 10,38,68,103 | 12,40,70,105 | Corrected2px horizontal displacement |
| Menu text draw origin Y | 25 | 29 | Corrected4px vertical displacement |
| Menu band height | 20 | 30 | Removed10px surplus |
| Folder client white origin Y | 44 | 54 | Corrected; drawing, scrolling and drop coordinates share it |
| Open popup top | 42 | 45 | Corrected anchor; contents remain separately incomplete |
| Namespace icon pitch | 75px in captured large-icon states | 102px defaults | Failed: remains open |
| Classic View contents | Toolbar,Status Bar,view modes,Arrange Icons,Line up Icons,Refresh,Options | Reduced view/Auto Arrange/Refresh list | Failed: remains open |
| Classic View state marks | Radio dot for selected view; checks for toggles | Checkmark for view mode | Failed: remains open |
| Status presentation | Multiple contextual sections and sizing grip | Simplified status | Failed: remains open |

Classic Explorer has its own optional toolbar. Hiding IE4's Standard Buttons
must not be mistaken for complete classic Toolbar implementation. My Computer
also has different available device entries in the reference; real guest device
availability should drive those entries rather than pretending a CD/floppy exists.

## Passed

The entire332×22 menu-and-adjacent-border region improved from1057 wrong pixels
to0/7304. Actual isolated guest crops in My Computer,Control Panel and filesystem
folders also match at800×600 and1280×720. These are region claims, not whole-window
parity. Whole screenshots deliberately retain differing files/device contents.

Five new layout units cover native text/hit origins, font-based advances, classic
content height, namespace agreement and separate unchanged IE4 band allocation.
Existing control-layout and Explorer suites pass. Normal pointer opening and
Escape dismissal are exercised for File/Edit/View in all three window kinds,
alongside the existing functional-level matrix. Final counts and exact-source
receipts are in the private packet.

## Delivery and remaining scope

Changes are under isolated QA; the main user VM has not been restarted for this
comparison. Native popup text/order/states, icon grid, status sections, maximized
classic geometry and additional fonts/DPI/releases remain open. Menu font asset
replacement was unnecessary: this was a geometry and control-role measurement bug.

Evidence: `private/classic-explorer-menu-20261226/` in the main project. Includes
raw native frames, rejected captures, source manifests, guest full screenshots,
per-region unmasked difference reports, unit results and input logs.

Final V2:110 actual guest checks pass,0 fail. Six unmasked regions are exact,
with223 source files matching the checkout and the unchanged sealed guest-built
accelerator pinned separately. Final unit/regression methods:142 pass,3 skip,
0 fail across145 methods. An initial drag-suite invocation lacked PYTHONPATH;
the preserved corrected invocation passes. Review caught a drop-target path
using another window variable during the pane-offset migration; it was fixed
before V2 staging and the final full guest runs were repeated. V1 is intermediate.
