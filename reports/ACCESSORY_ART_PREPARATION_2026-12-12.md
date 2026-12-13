# Original accessory menu and sprite preparation

`tools/menu_resources.py` independently decodes standard PE Unicode and NE ANSI
MENU templates. It preserves IDs, mnemonic labels, tab accelerators, popup order,
separator flags and resource/source hashes. It rejects unsupported extended
templates, truncation, excessive nesting/counts and output outside private.
Five synthetic decoder regressions pass. This is a static inventory, not proof
of enabled/checked state or native behavior. Original inventories are private:
`private/game-menus-20261212/{calc,winmine}-resources.json`.

`tools/stage_minesweeper_assets.py` stages original color/monochrome cell, digit
and face strips from WINMINE.EXE resources410/411,420/421,430/431 respectively.
Six PNGs preserve source pixels without scaling or recoloring. The source and
each resource/output digest are recorded in `winmine-art-provenance.json`.
Four decoder/private-boundary regressions pass. Existing asset-path tests also
pass9cases. No runtime package, service or architecture was added. The new stage
and private input are recorded in the asset-cache and installer manifests.

The native classic measurement corrected an initial visual guess of digit/face
order: runtime sprite assignment must use the matching native states, not the
labels guessed while inspecting the sheet. Staging did not encode that guess
and preserves original top-to-bottom resource ordering. Native semantic mapping
and actual renderer comparison belong to the application gate.

IE4 Calculator normal/Edit/View/Help and before-change deployed app captures
are in `private/game-menus-20261212`, with native capture manifest and failed
Minesweeper-launch captures retained as explicitly rejected evidence. The IE4
reference lacks installed WINMINE; the classic owner runs the authorized original
binary separately for its native comparisons. No modal error is accepted as a
game screenshot. Raw Calculator captures show both View modes, Standard checked,
and a Help separator; source menu inventory independently agrees.

This report accepts preparation and bounded decoder tests only. It does not
claim full Calculator/Minesweeper art, Scientific mode, Game workflows or native
full-window pixel equality. Application owners retain physical and visual gates.
