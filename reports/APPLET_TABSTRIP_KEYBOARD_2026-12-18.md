# Keyboard Properties tabstrip — original input gate and private prototype

Private only, not delivered. The candidate is based on current installed99a09 source `private/applet-keyboard-delivery-20261218/src` (a773 plus already-delivered Accessibility/DateTime changes). `private/applet-tabstrip-20261218/final-scope.json` admits only apps/property_sheet.py and apps/keyboard.py. Shared navigation is explicitly opt-in, enabled only for KeyboardWindow; other applets retain prior behavior until independent consumer gates. Add/Remove is untouched.

## Original facts

Coordinated classic, IE4 Desktop Update and Plus95 references are the prepared OSR2.5 configurations. Each was snapshotted under a unique name, floppy absence checked, privately built i386 CRT-free probe mounted, and restored afterward. All restore-diff.json receipts are zero; media-after.json records the ejected probe floppy. Failed first harness paths restored before any input and are retained under *-harness-path-failure. These do not count as native tests.

At800×600, each Keyboard Properties sheet is404×448, independently observed at classic0,0 / IE444,44 / Plus110,110. Every recorded state includes dialog/focus bounds, focused HWND/class/control ID, selected and focused tab index, GetVersion=3221225476 and SM_SWAPBUTTON=0. Existing prepared-profile identity is reused; exact MAIN.CPL file-version and display color-depth/font API metadata were not freshly measured by this bounded probe. No RTM/OSR1 inference.

Fresh focus is repeat-delay slider100. Successive Tab keys visit repeat-rate slider101, test Edit102, cursor-blink slider105, OK1, Cancel2, SysTabControl3212320, then delay100. Disabled Apply is excluded. Reverse traversal returns through the same stops. Focused Right selects Language and keeps actual tabstrip focus; Left returns Speed. Right at General remains General rather than wrapping, independently recorded in all three extra sequences. Ctrl+Tab from focused tabstrip changes selected tab and keeps tab focus. From a page control it changes page and focuses that page's control (Language ListBox4202 / Speed slider100).

One unpaced classic Ctrl+Tab injection produced plain-Tab behavior. It is excluded from the accepted control-origin result: a paced scan-code repeat records the same correct page/focus transition as IE4 and Plus. Raw anomalous capture remains; no product workaround was built around the harness anomaly. Probe keybd_event is explicitly native injected input, not human input. No focus was forced with SetFocus; GetFocus was read with temporary AttachThreadInput.

Focused outlines are solid black in these independently captured prepared default resource states. Measured local rectangles: Speed(12,32,41,16), Language(55,32,58,16), General(115,32,47,16). A generic inset assumption was one pixel wrong for Language and was corrected with explicit consumer metrics. These measurements do not justify applying the same rectangles to another applet.

## Private implementation and tests

PropertySheet accepts opt-in native_tab_navigation and consumer tab_focus_rects. Tab appends one current tabstrip stop without duplicating specialized orders; Left/Right clamp and preserve tab focus; Ctrl+Tab retains tab focus only when originally on the tabstrip. Existing tab_changed chooses page-control focus otherwise. Focus artwork is drawn only with active caption and current-tab focus. Keyboard supplies the three measured rectangles. No asset, dependency or backend changes.

Owned Xvfb XTest checks in check_tabs.py reproduce baseline missing tabstop and verify the candidate at800×600 and1280×720: six forward tabs, Left/Right, General, Ctrl+Tab/Shift+Ctrl+Tab, return into page, Shift+Tab back, clamped edges, actual slider edit preserved across page changes, Escape cancels. Fake backend disallows real backend mutation. final-800.json and final-1280.json pass. Initial baseline failure remains before.json; no guest test is claimed.

final-visual-comparisons.json has42 exact matches: seven named160×27 tabstrip states × three native profiles × two candidate viewports. This is tabstrip regional acceptance, not whole-window/app completeness; source initial whole sheet, language details, Apply effects and runtime device changes remain separate existing work. No full-window or real guest acceptance is claimed here.

Source SHA256:
- property_sheet.py:8f106a05fb438f4804ec4a0e6f16212f5795898b90df055d2a1b59536509125a
- keyboard.py:3a87f143295fdf5b3063dfc6a41ad5ceef31fca299c17992fbaf625b9a5a6f10

Patch: private/applet-tabstrip-20261218/keyboard-tabstrip.patch. affected-consumers.json inventories direct PropertySheet consumers and custom focus_order overrides. Mouse, Fonts, legacy Display and namespace Printers need separate adapters; wizards without actual tabs must not acquire a fabricated tab stop. Specialized Taskbar currently has different CtrlTab/focus rules and is deliberately not changed by this prototype.

## Remaining gate

Before release, independently review key/mouse-tab interaction and frame lifecycle, run the current native guest through normal Control Panel opening, and verify full-window art/pending edits. Before enabling another applet, capture its tab order, focused geometry, disabled controls and custom key-handler interactions in all applicable profiles. ALL hotkeys on ALL tabs remains incomplete.

## Component/display/font metadata closure

Read-only API evidence is `private/applet-tabstrip-metadata-20261218/summary.json`, with each profile's raw JSON, matching raw PNG, unique checkpoint receipts and media/frame restoration. All three new404×448 Keyboard windows match their prior native initial windows with zero pixel differences, and their160×27 strips likewise match exactly. The retained first classic attempt copied a FAT directory entry before data settled (zero-filled JSON); it is excluded. Final capture readiness requires valid JSON, not file presence.

| Actual configuration | MAIN.CPL | SHELL32.DLL | COMCTL32.DLL |
|---|---|---|---|
| classic |4.0.0.1111|4.0.0.1111|4.70.0.1146|
| IE4 Desktop Update |4.0.0.1111|4.72.2106.4|4.72.2106.4|
| IE4 plus Plus95 |4.0.0.1111|4.72.2106.4|4.72.2106.4|

All report Windows4.0, raw build67109975 (low build1111), platform1, service string ` C`;800×600, BITSPIXEL8/PLANES1,96×96dpi, English (United States). Actual tab-control HFONT is MS Sans Serif height−11 weight400; measured text height13, ascent11, descent2, average width5, maximum width11. NCM menu/message fonts match this family/height/weight; caption weight700. The actual tab font is queried from the native SysTabControl32, not inferred from theme names.

Metadata captures report SM_SWAPBUTTON classic0/IE40/Plus1. Earlier keyboard-only captures recorded Plus0; the change is retained as a condition discrepancy, not silently normalized or attributed to this read-only helper. New pointer tests query the current mapping before injecting logical-primary clicks. Keyboard-only regional evidence does not depend on that mapping. No fresh settings were written by these helpers.

## Native pointer/keyboard coupling closure

`private/applet-tabstrip-20261218/{classic,ie4,plus}-pointer` records actual HWND focus after logical-primary native Win32 mouse_event clicks. In every profile ClickLanguage selects Language and focuses ListBox4202, **not** the tabstrip; Left then remains on Language. ClickSpeed focuses delay slider100; Right stays on Speed and belongs to the slider. Thus mouse selection and keyboard tabstrip focus are deliberately different, and the frozen prototype needs no pointer-preservation patch.

`check_pointer.py` uses actual owned-Xvfb XTest clicks followed by Left/Right, passing at800×600 and1280×720 in pointer-800.json/pointer-1280.json. All original pointer probes restore with zero framebuffer differences and eject their floppy. Original reference leases are released. Candidate runtime hashes remain exactly the frozen hashes above.

The earlier missing-version/font-metadata and mouse-tab-coupling release holds are closed by these named cases. Full guest validation, full-window implementation comparison and per-consumer propagation gates remain outstanding; this does not accept all applet keys.
