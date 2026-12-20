---
name: win95lx-start-menu
description: Audit Windows 95 shortcut placement in Win95LX. Use when reviewing, adding, renaming, or moving Start menu entries, Programs folders, or Run aliases.
---

# Check Win95LX Start menu placement

Use the active Win95LX checkout. Inspect `src/win95lx/shell/start_menu.py` and trace each action through `src/win95lx/shell/app.py` and, for accessory apps, `src/win95lx/shell/accessories.py`.

## Reference hierarchy

The baseline is the English Windows 95 OSR 2.5 reference VM with IE4 Desktop Update, saved as `desktop-reference-800` in `private/vm/windows95.qcow2`. The installed shortcuts live under `C:\WINDOWS\Start Menu\Programs`. Use the installed snapshot for the selected configuration and the setup INFs for components the snapshot lacks.

Paths below start at **Start → Programs**.

| Folder path | Reference entries |
| --- | --- |
| Programs root | Windows Explorer, MS-DOS Prompt, Microsoft NetMeeting, and the Accessories, Internet Explorer, Online Services, and StartUp folders |
| Accessories | Calculator, HyperTerminal, Imaging, Notepad, Paint, Phone Dialer, WordPad |
| Accessories → Games | FreeCell, Hearts, Minesweeper, Solitaire |
| Accessories → System Tools | Disk Defragmenter, ScanDisk |
| Accessories → Multimedia | ActiveMovie Control, CD Player, Media Player, Sound Recorder, Volume Control |
| Accessories → Internet Tools | Internet Explorer |

Games is optional on this media. It is absent from the installed snapshot. In `private/cabsets/windows95/`, `applets.inf` defines the manual Games component and its shortcuts, and `winver.inf` maps group 6 to `Accessories\Games`. Use `applets.inf`, `setupc.inf`, and `wordpad.inf` to cross-check Calculator, Notepad, and WordPad. The snapshot has an empty StartUp folder. IE4 added shortcuts that can legitimately appear in more than one folder.

## Placement review

Calculator is an accessory, never a default Games component. Audit generated
game/component inventories as well as menu rows; sharing an implementation team
or installer does not make an application a game. The canonical path is
Start → Programs → Accessories → Calculator.

Distinguish defaults from user organization. Inspect the active profile's
`~/.config/win95lx/shortcut-folders.json` alongside `ShortcutFolders` and the
source menu tree before diagnosing a misplaced entry. A saved `calc: games`
override is a persisted user move, not evidence that the default hierarchy is
wrong. Preserve intentional customization; when asked to restore an entry,
change only that override and validate the visible result after reload. Keep
drag/drop experiments in disposable profiles or restore their prior bytes.
Run `tests/test_start_menu_placement.py` for fresh-profile placement checks;
customization persistence is tested separately in `tests/test_shell.py`.

1. Compare the full current path and label with the reference path. Flag flattened shortcuts, missing intermediate folders, and duplicate shortcuts without reference evidence. Flag a top-level Programs → Games folder when checking against this baseline.
2. Report each mismatch with its current path, expected path, source, and launch status. Mark uncertain placements as unverified. For a new Win95LX app with no reference equivalent, use the closest functional folder and record the placement as a project choice.
3. For an implementation request, use the full reference path and keep each shortcut attached to a working action. If the menu needs another cascade level, implement that level before placing the shortcut. Preserve existing allowlisted Run aliases and keep optional or unavailable apps out of the launchable menu unless the user asks for placeholders.
4. Verify the visible path by mouse and keyboard, including opening and backing out of each submenu and launching the app from its final leaf. Run `make test` before deploying. If rendering changes, compare the top-level menu at 800×600 against `private/screenshots/interactive-20261110/original-start-programs-800.png` using x=2, y=237, width=148, height=339. Keep original top-level order and mnemonics unless the request changes them.


## Retro app Run requirement

Every Retro app we build and install must support its traditional Start → Run
command,including the applicable `.exe` alias. Ordinary Linux apps are exempt.
Apply the package and real-Run acceptance gate in
[win95lx-apps](../win95lx-apps/SKILL.md);a shortcut or PATH executable alone is
not proof of Run integration. Preserve existing aliases and user organization.
