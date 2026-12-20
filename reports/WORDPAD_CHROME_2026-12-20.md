# WordPad chrome inheritance — 20 December 2026

**Incomplete draft; visible V38 is unchanged.** Caption/menu typography, restored-frame roles and the status band now have reusable renderers and pinned original-VM regression inputs. The complete settled Dangerous Creatures window still differs50 pixels with no masks at800×600 and1280×720. Other themes, DPI and whole-app behavior remain open.

## Original behavior and corrections

The three prepared OSR2.5 configurations were independently captured with the original WordPad4.0.950.0/RichEd32 4.0.834.839. A safe USER/GDI probe records actual menu rectangles and control fonts before a NCM change, after the change, and after reopening WordPad. All three probes completed; framebuffer restoration is exact and media unchanged. RTM/OSR1/other unavailable release evidence remains not_tested.

Caption and menu typography follow system requests. WordPad's actual status HWND59393 and font/size fields retain MS Sans Serif,-11,400 even in a freshly opened Dangerous-font window; applying NCM's Arial-bold status request indiscriminately would be wrong. Native empty, typed and selected/centered captures also show the same status help text; the caption gains no asterisk after typing. Dirty state and discard prompting remain independent of caption/status presentation.

- `shell/window_caption.py` shares caption text positioning without double bolding and paints the four-pixel restored frame. Its third ring uses ActiveBorder/InactiveBorder. Independent vectors expose the distinction from ButtonFace; native opposite corner pixels use ButtonDkShadow.
- `control_panel/menu_typography.py` retains each original sole GtkAccelLabel and its mnemonic/input ownership. Measured glyph advances determine heading widths; the font's cell height determines text origin. Native heading height18 plus two band rows is preserved. The trailing rows use ButtonFace then ButtonShadow, not Menu.
- `control_panel/status_bar.py` uses the original bitmap control font and measured pane/grip pixels. WordPad keeps native help text instead of a synthetic Modified status. Pane-indicator states, menu-help text and physical resize-grip behavior are still separate unfinished workflows.
- WordPad's editor bottom border now lets the client reach the native row and gives the surrounding frame its ButtonFace bottom. Two corner blends and the marker fringe remain in the50-pixel full-window failure.
- `assets/live_regions.py` now mirrors inherited and explicitly set Cairo fill rules. The previous even-odd clip incorrectly tagged the entire client for palette preservation. Reproduction shows old client coverage255 versus corrected0. Four regressions cover clip holes, inherited rule, save/restore and actual frame-client exclusion.

## Native gates and evidence

`config/wordpad-typography-reference.json` binds18 native states and source/build/restoration inputs by hash. `tools/check_wordpad_typography.py` verifies those inputs and the complete frozen asset bundle, renders the actual shared primitives, checks native menu rectangles and writes a new evidence directory. Existing directories are refused.

The expanded first run caught a genuine hidden row-role defect: six contrast-vector menu states each differed592 pixels because Menu had been extended into the toolbar seam. `typography-gate1` is retained. After correcting the role, **72 comparisons/717192 pixels/zero differences** pass in `typography-gate2`. Scope is caption text, full menu band, status band and the named four-pixel restored-frame ring, not an entire app. Prior882 bitmap-lifetime comparisons are separate evidence, not newly recounted here.

Evidence root: `/home/dwilson/Documents/Windows95/private/wordpad-theme-colors-20261219`.

Frozen candidate9:204 source files,3099 asset files, complete local/guest inventories and provenance verified. ArchiveSHA256 `99e718c1ee800d4e592c22152b700eb751127e674dc8ac3da09be5443709dac1`; assets manifest remains `d7c47e0e2f98eb20ad1364fb29fad95bbacde004b0394c04e05fc25d645c0107`.

Ordinary Shell launch and actual XTest File click→Edit hover→Escape pass at800 and1280. Original GTK label ownership remains intact. Editor typing/Ctrl+A/C, clipboard readback and text/selection/focus/pending-style/undo-entry preservation across a theme change pass at both sizes. This is an isolated non-admin guest display, not host automation or a claim of full Save/Cancel/session persistence.

800 evidence archiveSHA256 `07e7d7b2a8b24983467a450e1f6ad12bc324aa16c99f95d3827b6e761f79511f`;1280 archiveSHA256 `862f053c00a4032e08bdc42b8ddcc21e702d1ee4fa25387b2845567fcc722db8`. Larger captures preserve the full1280×720 framebuffer. The compared600×411 control window uses the matching native800 reference; this does not accept a native1280 desktop.

The full-window result improved from7490 differing pixels before this iteration to50/246600 at both sizes (`compare9.json`, `compare-large1.json`). The50 are24 caption-icon palette pixels,9 editor-marker fringe pixels,15 caret-position pixels whose blink phase remains unaligned, and2 GTK editor-corner blends. No masks were used. Caption/menu/status and outer-ring primitive success does not erase this whole-window failure. Representative comparison: `comparison9/comparison.png`.

Candidate6 failed in the actor because its expected menubar alias was absent; the actor's exception handler also had a late local-import binding error. Both were corrected before candidate7 passed. Candidate8 exposed the shared coverage defect and failed1228 whole-window pixels; its capture remains preserved. Candidate9 corrects coverage and the editor bottom rows. These failed attempts are not accepted tests.

## Unit and performance scope

Current targeted WordPad suite:28 tests after adding9 chrome contracts. Existing11 caption tests,4 GTK palette-boundary tests and6 audit tests pass;4 new clip regressions pass. Native-region comparisons and repeated display runs are not unit tests.

Candidate9 controlled ruler callback medians:2.79µs at800,2.52µs at1280, compared with49.83µs in the previously matched V38 actor. Latest single first-top-level-draw samples85.48ms/87.25ms versus83.50ms baseline800; construction56.87ms/50.02ms versus69.47ms baseline800. Do not claim a general startup improvement or absence of regression from these single samples. Preparation is outside painting; no new runtime package/service or dependency installation from clicks.

## Next gates

Resolve the remaining icon palette, marker fringe, corner and caret-phase differences. Compare fresh full windows with matching icon-font/NCM conditions; then all13 presets, custom contrasting roles, caption/icon/button metrics, popup menus, keyboard mnemonics, inactive/pressed/disabled states, persistence and modern/fractional scaling. Current caption geometry remains18px and therefore does not yet accept larger-metric themes. Do not propagate this partial scope as full applet acceptance or promote it over the visible session.


## Final seam-corrected candidate10

Candidate10 includes the contrast-seam correction: archiveSHA256 `e867aea1895291ed354d4ad1710c8caa7121cb2ad41bdcc56746460ed4afa1eb`,204 source/3099 asset files, complete source/bundle verification repeated on guest. Ordinary UID1001 entry and XTest menu/editor checks pass at BOTH800 and1280 with durable child0. Native settled Dangerous comparisons remain50/246600 pixels at each size (`compare10.json`, `compare-large2.json`), not inherited from candidate9. Default shared-factory full-window comparisons against each prepared native configuration differ35 pixels; this is one Win95LX factory compared with three native references, not proof of three product-level configurations.

Final800 evidence archiveSHA256 `5e7d475176ad07f71d2359df6124751454d51a31d5f6f833d297131b5a414983`;1280 archiveSHA256 `93fb2fc8462c23f4881e4e1db7f0aa70bc397f7c80353ab1f342015c00ec4781`. Candidate10 single800 first-draw sample67.66ms/construction44.25ms and warm ruler median2.73µs; retain the sampling limitations above.

Replay the native primitive gate from the implementation checkout:

```sh
/usr/bin/python3 tools/check_wordpad_typography.py --project-root /home/dwilson/Documents/Windows95 --assets /home/dwilson/Documents/Windows95/private/wordpad-theme-colors-20261219/assets3 --asset-manifest /home/dwilson/Documents/Windows95/private/wordpad-theme-colors-20261219/assets3-manifest.json --output /home/dwilson/Documents/Windows95/private/wordpad-theme-colors-20261219/NEW-UNUSED-GATE-DIRECTORY
```

The unchanged asset bundle and its frozen producers remain independently valid; these runtime chrome changes introduce no asset extraction or new dependency. No visibleVM activation or complete-app acceptance.
