# Stock desktop label audit — 19 December 2026

The 168 changed stock pixels are a native-correct centering change, not a regression to revert. A separate preexisting desktop wrap-width defect is reproduced and privately corrected. No public files, index or Win95LX guest were changed.

## Original evidence

Ordinary keyboard/QMP capture only, serial classic, IE4 Desktop Update and IE4+Plus reference configurations of OSR2.5. Fresh checkpoints before every attempt; all three final restores differ by **0 pixels**, media attachment identity is unchanged and each VM is running. `native-matrix/*-v2/{checkpoint,restore}.json` retain the checks. No helpers, injection, new media, font changes or settings Apply. Root's older R10 cursor-only discrepancy remains a separate held restoration; these fresh-checkpoint results do not relabel it.

Created only empty owned folders with Explorer File > New > Folder and its rename editor. Exact labels: `Explorer Target` and `Shortcut to  (C)` (two spaces). IE4 already had the exact shortcut; it was reused unchanged. New folders vanished on restoration. Plus existing completed-DOS warning/AddRemove/Sounds windows obscured the desktop; they were dismissed/closed without Apply before the final unobscured frame, then restored by checkpoint. Classic first attempt's rename timing failed; its original frames are retained and its restore was also 0. Its raw query-block comparison differed only because checkpoint creation updates snapshot/allocation metadata; attachment identity was separately verified in `classic/restore-verified.json`.

Actual 13px original MS Sans Serif glyph masks match all nine measured lines exactly (`native-matrix/glyph-measurements.json`). Classic and IE4 second-column center112: Explorer advance38 starts93; Target advance31 starts96. Independent centering would start Target97. Plus first-column center37: origins18/21. Thus the current shared-union rounding is directly proven for the exact requested default13px label in all three profiles. Exact 71px `Shortcut to  (C)` is one line at origin77 in all three; 72px `Explorer Target` wraps. This establishes desktop text capacity71 for these 75px cells without assuming advances from Linux typography.

Version/profile provenance reuses sealed `private/theme-live-icon-geometry-20261219/windows.json` and prior Plus long-label captures; current matching font ink/13px height, 800x600 framebuffer, default teal desktop and selection are also captured directly. No RTM/retailSP1/OSR1 evidence is claimed. No new version-query helper was permitted or executed.

## Private fix and tests

`candidate/src` is immutable V20 source plus exactly two changes: `shell/icon_labels.py` introduces desktop-only `DESKTOP_LABEL_TEXT_WIDTH=71`; `shell/app.py` passes it to the actual desktop label painter. Folder helper defaults remain70. Centering, glyph rendering, selection and hit geometry algorithms are unchanged. Apply `desktop-width71.patch` by narrow hunks to current source; do not copy the entire V20 tree (its file_operations baseline predates the independently restored HEAD API).

* Eight fresh full label regions, including rectangle bounds, **all 0 pixels** at71: normal Explorer+Shortcut in each profile, selected/focused Explorer in classic+IE4. `matrix-width71/receipt.json`.
* Old70 negative: exact shortcut differs **205 pixels** and wrong bounds in each profile; Explorer remains exact. `matrix-width70-negative/receipt.json`.
* All **32 prior native states remain exact** with desktop71/folder70: 26 original glyph/geometry states (including16px fonts), six historical long/selected/inactive IE4+Plus labels. `prior26-width71/receipt.json`, `prior6-width71/receipt.json`. Loaded candidate module paths and source/assets inventory checked before/after.
* Both changed files compile; full candidate inventory unchanged after tests. Patch and source pins in `handoff.json`.

Capture-name limitations are explicit: Plus `explorer-selected-clear.png` contains a context menu, so it is **excluded** from selected acceptance. IE4 `shortcut-selected.png` did not select the exact target, so it is excluded too. Plus normal label proof and original shared selected renderer regressions are separate facts, not a fabricated fresh selected case.

## User comparison and remaining gate

The user's Target and `(C)` short wrapped lines each moved left1 (102+66=168 pixels), matching the proven shared-union rule. Keep this change. The user's second label currently wraps because the existing desktop cap70 rejects its 71px advance; cap71 will make this exact label single-line as native does, so its new screenshot will intentionally differ from both previous stock captures. Do not label the previous stock desktop 0 pixels.

The fix remains private pending Root review and actual Win95LX desktop guest input/render validation. No whole desktop, folder-width, arbitrary DPI, arbitrary font, RTM or all-applet acceptance is implied. Exact fresh selected Shortcut and Plus selected Explorer are not covered by this matrix; retain the stated limits rather than infer them from filenames.

## Source promotion review

The two source hunks and portable width/geometry/wiring regressions are prepared in the clean `codex/themes-reviewed-20261219` worktree based on main `2bce6f4`. Root must review, commit and deploy separately. Native evidence remains private; no original artwork is added to Git.

Promotion review checks: 67 unit tests run, 66 passed and one private-asset Fontconfig isolation test skipped because its licensed reference is unavailable in the isolated worktree. Totals: label11, namespace layout10, canvas activation12, native font catalog11, font catalog23. Both changed source blobs exactly match the privately pixel-tested candidate. `git diff --check` and compilation pass. Initial test-only failures were a preexisting Painter stub missing the `role` keyword (corrected in this test file) and an invocation missing `PYTHONPATH=src` (rerun passed); neither required runtime changes. The native eight+32 checks above ran on the frozen candidate with these exact two source blobs, not through a newly deployed worktree/guest.
