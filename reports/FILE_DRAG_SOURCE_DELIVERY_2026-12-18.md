# Held file-drag source and repaint delivery —18December2026

Actual guest86e2ebd6772100fb contains165 verified source files, all0644, read back
by SSH. Working QEMU checkpoint `file-drag-source-validated-20261218` is verified.
Recovery remains Edit releasea7ae65ddafb243c4 and its verified checkpoint.
This is a bounded correctness delivery, not a new complete applet or full Explorer
parity. Held independent-window transport stays private.

## Fixed behavior

A file drag now captures its browser, view, directory, selected names and exact
relative source paths on press. Release cancels if the originating window closed,
changed kind, or the browser/view/directory/selection changed. Valid release uses
the frozen paths. Cancellation clears the source/ghost state. Normal completion
also explicitly queues a repaint: previously a released ghost could remain until
a later clock/input redraw.

The old implementation permitted holding Inner/Twin.txt, navigating Backspace,
selecting all, then releasing. It moved an entire Inner folder plus a different
parent Twin.txt and an unselected sibling. Ctrl+A without navigation also added
unselected files to the transferred payload. These were reproduced on the actual
installed-source164 baseline and private172 candidate. Source-window closure
could also leave an armed transfer. No user documents were used in those tests.

## Verification

*8 immutable-payload unit tests and4 physical-check contract tests pass.
*The standalone `dev/check_file_drag.py` passes36 physical XTest cases at each
800×600/1280×720: keyboard changes while held, before-motion changes/owner closure,
valid Ctrl/Shift multi-selection, copy/move, nested destination, Escape and reuse.
The same final hook rejects old164 on path/byte errors and stale repaint; guardV1
fails only repaint, whileV2 passes. Real temporary filesystem bytes/paths,
loaded module paths and complete source inventories are checked.
*Independent broader fixtures additionally verify28 ordinary folder/desktop-origin
gestures across both sizes: destinations, hover, Recycle confirmation cancellation,
source bytes and selection survive. These are separate repeated coverage, not
additional distinct product features. V2 held→released snapshots now repaint.
*Retained filesystem Edit hook passes71 checks and27 native comparisons at each
size on the165 guard source. Its scoped IE4/Plus equality and Classic remaining
cursor/anchor discrepancies are unchanged; this accepts no native drag-key policy.
*Actual QMP guest: held Ctrl+A and held Backspace→Ctrl+A each leave every owned
file intact at its original path and create no desktop files. A subsequent normal
same-window drop moves only the intended file into the owned target directory,
with exact expected bytes. Full frames show changed selection while held and
ghost disappearance after release. Fixture is absent before/after; all14 saved
preference files have identical hashes. Every effect check pins all165 source
hashes/modes and the actual shell process/PYTHONPATH.

Evidence: `private/explorer-dnd-p3-review-20261218/KEYBOARD_HOLD.md`,
`guard165v2-result.json`, `guard-public-verified.json`, `held-release-redraw.json`;
`private/file-drag-source-v2-20261218/guest/{select-proof-v2,navigate-proof,
moved-proof,pre,post,source-verified}.json` and adjacent raw PNGs/source archive.
Frozen source manifest SHAa65ca0a3238f7ecbaf26fdafff3f677341e35f054cefda480d4931d64ed573b4.
The first guest driver was rejected at Python parse time and sent no input;
its script and earlier unchanged-state readback are retained. Only successful
input traces and subsequent readbacks qualify the guest scenarios.

## Remaining work

This locks the UI-selected path set; it is not a content/inode lock or an atomic
filesystem identity guarantee. External same-path replacement is outside this
scope. Exact native keyboard behavior during an OLE drag remains unqualified.
Ghost redraw is correct for the tested96dpi source; no new120dpi/native scaling
acceptance follows. Cross-X11 target geometry, palette/DPI ghost composition,
new surface ownership and complete drag feedback remain separate migration gates.
No assets, runtime packages, privilege rules, host settings or user preferences
were changed by this delivery.
