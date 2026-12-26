# Classic menu correction: additional modes and user release

Passed:294 checks,0 failures at800×600 and1280×720, with110 retained full-screen
captures. Exact candidate is the prior classic-menu V2 source, commit d9a3a59.
Cases extend the prior classic/default matrix with IE4-only/Windows Default,
classic Plus/Sports, IE4 Plus/Nature and IE4 Plus/Windows Default. In each case
My Computer,Control Panel and folder windows exercise heading visibility, band
height, real pointer File/View opening, Escape dismissal and component availability.
Plus colors are read back against the selected preset. Representative windows
and popups were visually reviewed at both sizes.

IE4 chrome rasters are unchanged from the previous source under the stock and
selected themed roles. This is regression evidence; it is not new original-VM
full-window pixel-parity acceptance for those presets. Known classic View contents,
icon pitch and status-bar discrepancies remain in the linked classic report.

## Main deployment

Passed: the visible user VM now runs `/opt/win95lx/releases/classic-menu-d9a3a59`.
Complete224-member source inventory matches the tested candidate; all3110 inherited
asset members match the previous validated release. Browser hooks are preserved.
The prior `desktop-levels-9164f77-v7` release is retained. User IE4/Plus settings
remain byte-identical, both off. The graphical session restarted successfully;
normal Start/Run `explorer` opens My Computer. Its final menu crop is preserved.

The first staging verification stopped on source file modes: five transferred
files had0664 instead of the tested0644. All content hashes already matched.
Permissions were normalized to the independently pinned QA manifest, then full
verification passed before the atomic release switch. The failed staging packet
is retained; it did not change the active VM release.

No runtime dependency or boot-helper change was required. User keeps control of
the main VM for visual testing. Evidence: private/mode-release-20261226/ and
private/desktop-levels-main-20261226/classic-menu-*.log in the main project.
