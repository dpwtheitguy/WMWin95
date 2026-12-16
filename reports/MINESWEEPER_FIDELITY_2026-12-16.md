# Minesweeper bounded fidelity gate — 16 December 2026

The bounded native artwork/menu and physical-input gate passed in the deployed test VM; **the entire application is not accepted as complete**.

## Changes

`src/win95lx/apps/minesweeper.py` now paints unchanged original extracted cell, digit and face strips at native dimensions. It uses native board geometry, monochrome bevel colors, original menu labels/command IDs/accelerators/separators and small checkmarks rather than GTK radio circles. Menu items retain their original GtkAccelLabel child and GTK input routing; Cairo paints only the visible artwork. Outside held-release cancellation does not intercept releases within any popup or heading. Sprite surfaces are loaded once; redraw no longer encodes/decodes an intermediate PNG.

Custom dimensions are bounded to the measured native limits (8–30 columns,8–24 rows,10–(columns−1)*(rows−1) mines). Options, custom dimensions and high scores persist atomically. Failed writes revert option/custom/score changes. Marks off clears question marks while retaining flags; changing Color preserves board and timer.

Requires the root-owned clean accessories wrapper with assets passed to `build_window(assets=None)`, native frame opt-ins and caption x20. Exact wrapper is preserved in `private/game-menus-20261212/accessories-frame-only.py`; host candidate uses actual installed source plus only this wrapper and Minesweeper.

## Independent original evidence

Original executable: `private/cabsets/windows95/winmine.exe`, SHA256 `2bf854d0e50d13f4cb8b28be2f44a7888d376e6bf49e50be53eb3cf764c3a3dc`.

NE MENU500 decoded independently in `private/game-menus-20261212/winmine-resources.json`; runtime gate checks every label,command ID,accelerator and separator against that inventory. Art provenance: `private/shell-assets/winmine-art-provenance.json`. No recoloring or scaling of extracted strips.

Classic raw reference captures: `private/minesweeper-fidelity-20261212/native-{normal,game,help,mono,custom,best-times,custom-clamped-max}.png`. IE4 captures: `private/game-menus-20261212/ie4-portable-winmine-{normal,game,help}.png`. Both are prepared OSR2.5 configurations,800×600,classic fonts and English UI; these do not establish RTM/OSR1 or Plus-themed acceptance. Classic native button swap is0. The trusted extracted executable was run temporarily from a controlled floppy, not installed.

## Passing automated gates

-13 pure unittest methods: first-click safety across12 seeds, exact mine count, mark cycle, flag safety, chord win/loss, finished-state guards, bounds, sprite index mapping, native custom limits and separator structure.
- Two owned X11 physical-input and integration runs at800×600 and1280×960: original menu inventory; Game→Help hover; held cross-heading tracking; release New exactly once; outside click and held-outside-release dismissal; physical F2 exactly once; Color/Marks state preservation; Custom cancellation and native clamp; failed persistence rollback; actual nested modal Escape; persisted difficulty.
- Each run asserts six exact image comparisons, with no tolerance,resampling or masks:

| Reference profile | State | Native rectangle x,y,w,h | Actual rectangle | Different pixels |
|---|---|---|---|---|
| Classic OSR2.5 | Whole default window |76,36,160,239 |0,0,160,239 |0 |
| Classic OSR2.5 | Game popup |79,76,127,195 |3,40,127,195 |0 |
| Classic OSR2.5 | Help popup |119,76,142,49 |43,40,142,49 |0 |
| IE4 OSR2.5 | Whole default window |76,36,160,239 |0,0,160,239 |0 |
| IE4 OSR2.5 | Game popup |79,76,127,195 |3,40,127,195 |0 |
| IE4 OSR2.5 | Help popup |119,76,142,49 |43,40,142,49 |0 |

Reports and actual screenshots: `private/minesweeper-fidelity-20261212/final-pinned-complete-{800,1280}/report.json`. Reports include original frame hashes. Window origins are aligned explicitly; placement itself is not accepted from an Xvfb run. Earlier guessed IE4 coordinates were corrected by actual border/pixel comparison.

Commands:

```
PYTHONPATH=src /usr/bin/python3 -m unittest discover -s tests -p test_minesweeper.py -v
```

Owned-X11 check: `dev/check_minesweeper_fidelity.py --source-root private/minesweeper-fidelity-20261212/installed-candidate/src --output <fresh directory>`, with project's existing python-ui runtime and xvfb-run. The check refuses host displays :0/:1.

## Genuine defects found and corrected

Wrong digit/face strip ordering; incorrect bevel diagonal corners and monochrome shadow; centered beginner board; approximate face border; native caption/menu origins; GTK toggle gutters; hidden accelerator reserving width; popup borders not allocating inset; wrong F2 column; menu top-right/bottom-left corner pixels; checked-menu signal recursion; held outside-release retaining an open menu. Failed intermediate artifacts remain preserved for audit.

## Limits and next gate

Actual deployed guest physical input passed after the USB absolute device was verified as GDK **MOUSE** following a cold boot. The earlier QEMU Virtio Tablet had been classified as **TOUCHSCREEN**, changing GTK hover behavior; owned XTest MOUSE results were therefore kept separate until this actual guest gate. See the delivery addendum below.

Custom Field,Best Times,winning-name prompt,About and Help are not accepted as pixel-identical: Custom Escape was physically tested and custom controls/state are functional, but full modal screenshots and every keyboard/pointer state require further native comparison. Help currently provides game instructions rather than original WinHelp. Full won/lost/pressed/chord screenshot states and high-score name workflows remain unaccepted. Plus,RTM,OSR1 and alternate native color depths are not tested. No latency percentile/performance acceptance is claimed; removal of per-redraw PNG conversion is an implementation improvement only.

Classic QA recovery: ejected controlled floppy, restored `before-minesweeper-qa-20261212`; `restored-final.png` differs by **0 pixels** from `before.png`. No development VM input was taken by this agent. Parent owns final guest deployment,feature ledger/sprint integration and commit.


## Actual guest delivery addendum

Root tested deployed release `28bd134a34d26b90` at800×600 after a cold boot with USB input classified as GDK MOUSE. Evidence is retained under `private/minesweeper-delivery-20261216/`.

`guest-native-comparison.json` records zero differing pixels for the whole default normal window,Game popup and Help popup against their native reference regions. `guest-effects-comparison.json` records zero differences for the default whole-window state after F2 reset,Color restoration,Custom cancellation,held New activation and outside held-release dismissal. The full monochrome window also matches the classic native reference with zero differing pixels. The actual right-click flag tile matches the original16×16 sprite exactly at client rectangle(15,96,16,16); the rejected alternative tile origin is retained separately rather than accepted.

Actual physical Game→Help hover works (`guest-hover-help.png`). Custom and Best Times both open and close with Escape (`guest-custom.png`,`guest-best-times.png`); this accepts those dismissal workflows only. Their modal pixel states remain unaccepted. No1280×960 actual-guest claim is made:1280 evidence above is the independently aligned owned-X11 gate. Root owns the recovery snapshot,consolidated acceptance record and Git delivery.


## Window movement integration correction

Independent review found a real integration defect: the game action method named `move` shadowed `Gtk.Window.move`. Caption dragging and generic window-manager movement therefore called game logic instead of changing window position. Renamed the game action method and both callers to `play_move`, preserving inherited GTK movement.

The final owned-X11 gate explicitly calls `window.move(350,20)`, verifies that position, physically presses/drags/releases the caption to(430,80), verifies unchanged game identity,revealed cells,flags,questions,state and elapsed time, then moves back to(0,0) before all six exact comparisons. Runs at800×600 and1280×960 are retained in `private/minesweeper-fidelity-20261212/final-movement-{800,1280}/report.json`; all13 pure tests also pass. This is newer source than release28bd134a34d26b90 and requires parent guest deployment/recheck before inheriting delivery acceptance.
