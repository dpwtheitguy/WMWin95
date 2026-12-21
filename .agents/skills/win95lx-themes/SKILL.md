---
name: win95lx-themes
description: Build or review Win95LX apps, applets and controls that must follow system theme colors, fonts, metrics and live changes. Use for new UI and themed artwork fixes, alongside the shared control and visual regression workflows.
---

# Win95LX theme inheritance

Apply this workflow to new or changed visible UI in the active Win95LX checkout. Read `docs/CONTROL_TOOLBOX.md` and `docs/VISUAL_REGRESSION.md` for the current APIs and captures. `config/theme-consumer-audit.json` tracks work; it does not establish acceptance.

## Implementation decisions

- Treat theme inheritance as colors, fonts, geometry, hit targets and lifetime together. Use `control_panel/theme_appearance.py` and shared Painter/control APIs for logical system roles. A correctly colored caption does not accept the body, menus, toolbar, editor, scrollbar or child dialogs.
- Inventory every surface before editing. Include fixed artwork, CSS backgrounds/borders/shadows, text selections, disabled ink, tooltips, menus, open lists and popup ownership. Use contrasting Window and ButtonFace colors to expose baked white rectangles and stock-gray islands.
- Identify each role from native evidence. Coordinate planes need independent native color vectors and source-art identity; matching an RGB value is insufficient. Preserve fixed icon/ruler/document colors only when the original shows that behavior. Native Notepad white scrollbar tracks are an explicit exception to blanket gray-track assumptions.
- Resolve fonts per control. Preserve style flags, glyph placement and measured cell heights; caption, menu, toolbar, address and status need not use the same font. Enlarging only a caption or changing only glyphs leaves layout and hit maps wrong. Qualify missing requests rather than silently using a visually similar font.
- Prepare and validate a complete candidate outside painting, then publish it coherently. Cache by source artwork, role values, physical palette, fonts and metrics as applicable. Invalidate affected surfaces on changes. Applet clicks do not install packages or extract assets; record setup inputs in the installer inventory.
- A closed field and its separate popup can have different metric lifetimes. Measured WordPad fields retain their birth arrow width while their open list follows current scrollbar metrics. Compare real mouse/F4 opening as well as API opening: native focus/selection cues can differ. Use `config/combo-list-reference.json` and `tools/check_combo_list.py` for the measured standard numeric list; consumer input and full-window gates remain separate.
- Separate editable-combo input modes in native checks. WordPad mouse hover is pending; Up/Down updates the field immediately and survives Escape. Home/End edit the caret, and unmatched custom text opens without a selected row or text highlight. Test typed text, prefix completion and cancellation independently. An exact caret-off frame does not accept caret animation; preserve both phases without masks. See `reports/WORDPAD_COMBO_POPUP_2026-12-20.md`.
- Record the actual palette engine ABI/path/hash before performance claims, including setup-generated binaries in the frozen inventory. A Python-only bundle cannot accept the installed accelerated profile. Check partial redraws at large window sizes; cropped conversions must preserve whole-window color-count semantics and sampling coordinates. Inactive field carets need no timer or coverage allocation. See `reports/WORDPAD_CARET_PERFORMANCE_2026-12-20.md`.
- Test an already-open window and a fresh/reopened one. Live refresh must preserve pending edits, selection and focus. Apply/Cancel, failed application, rollback and next-session persistence need actual effects, not only saved JSON. Preserve native lifetime differences instead of averaging them.

## Required evidence for a changed consumer

Use sealed original captures when their inputs still match. Check the prepared classic and IE4 references independently, adding Plus for theme-sensitive work; unavailable release/profile evidence remains not_tested. Record the actual versions, depth, DPI, fonts, theme components, focus and selection. Event Viewer uses its separate period design reference; do not invent original Win95 Event Viewer screenshots.

Run stock and all13 shipped presets through the changed consumer at800×600 and a larger supported size. Include a custom contrasting role combination and relevant normal/focused/disabled/pressed/open states. Compare whole windows and named native regions, including adjacent padding and bevels. A reused font or color-region pass cannot establish an entire app or another profile. Keep remaining failures visible.

Use normal guest entry points plus keyboard/pointer input for the affected controls, and read back the changed session behavior. Keep source/assets and user settings identified. Warm repaint must not perform font/asset preparation or disk reads; measure startup/preparation separately from click/frame latency.

For GTK focus captures, read unobscured root-window pixels and record actual focus. Parent-window readback can retain stale child pixels. Activating the full-screen shell can cover the accessory; use a separate small focus owner outside the measured window for inactive-state captures and confirm the caption remains visible.

Preflight packaged-app launch prerequisites before a long isolated GUI matrix. Installer status authentication requires the actual active local graphical login; an owned Xvfb or same-UID systemd/runuser process does not establish that identity. A denied status read is not evidence of a service outage. Use an authenticated ordinary desktop entry for that acceptance path, keep isolated rendering evidence separately scoped, and bound unexpected modal waits with diagnostic captures/traces.

Before promoting an incremental release, run `tools/check_asset_bundle.py` against the complete frozen asset tree and its external inventory, including unchanged inherited files. External hashes alone do not validate internal provenance records. A stale digest or missing member holds publication; reconcile only against independently qualified outputs and producer/source receipts, then recheck on the guest. Do not repair a manifest by blindly hashing whichever files happen to exist.

Run `python3 tools/theme_consumer_audit.py` and its unit tests when introducing a GUI entry point. Register new consumers and evidence in the audit/feature ledger. This guard detects missing coverage metadata; native pixels, live effects and input tests are still required. Update sprint evidence with actual results and unresolved discrepancies. A working subset remains incomplete.

Known audit priorities and current evidence live in the repository reports, rather than this skill: Web View illustration/title backgrounds, applet body colors, WordPad, Notepad, Calculator, Event Viewer and the other reproduced apps.

Theme-sensitive popup cursors may inherit the shell's root cursor. Verify actual XFixes pixels, hotspot and animation across a live scheme change before overriding it. For editable fields, compare native menu-loop caret behavior in both phases separately from keyboard focus; a frozen native phase is not a lost-focus hide. Inspect the full window as well as a named field: an exact field crop cannot establish whether the surrounding menu opened or correctly consumed a click.

Owner-drawn controls can use unexpected system roles even when their default colors match a standard list. Native Date/Time uses ActiveTitle/TitleText for its selected calendar day and InactiveTitle/InactiveTitleText for the weekday header. Bind such choices to two independent native color vectors and source identity; do not infer a role from default blue,gray or white. Empty-background region passes do not accept glyphs,fringes,clock hands or whole fields.

Preflight long GUI matrices with actual root dimensions/depth,DPI,locale,focus XID and rendering palette preference in the capture record,plus per-state fonts/metrics/colors. Configured defaults alone do not accept a mode. A live clock can move between metadata and capture; background qualification requires an independently clear background region,while clock geometry/timing stays a separate gate.

## Live palette boundary

When an existing window and a fresh one differ in color,trace raw pixels before
and after final palette conversion,including color count and operation coverage.
Test a greater-than256-color frame with a qualified role pixel and an ordinary
picture pixel of identical RGB. Preserve only proven painter operations,using
bounded masks and explicit device origins;later ordinary paint must revoke
eligibility. Do not use RGB matching,whole-widget exemptions or disable palette
conversion. Check final guest pixels as well as isolated renderers,and measure
added mask memory and draw cost at normal and large control widths.

Independent parent/child coverage planes require explicit ownership boundaries.
Exclude child allocations when repainting a toolbar's known background roles;
otherwise a parent tag can incorrectly protect ordinary child image pixels.
Test that hole with an identical-RGB ordinary image. Prepared indexed artwork
may retain birth device colors after the logical theme returns to stock,so
qualify its registered operation masks separately from the dynamic-theme flag.

Thin edges and legitimate blank caption/menu rows still own theme roles. Bound
their coverage to strips,include prepared image fringes,and test partial damage
without allocating a document-sized plane. Compare themes where Face and
ButtonLight differ (Sports is one prepared case);stock-gray equality cannot
establish that those roles are interchangeable.

For variable caption icons,query the window small/big and class small/big
handles separately. A zero WM_GETICON small result does not mean no icon,and
class/window resources can differ. Bind the actual source bitmap identity and
AND/XOR planes before reusing a qualified scaling path. Nearest/filtered models
that merely reduce differences remain rejected. GetDIBits bitmap identity is
not a substitute for the visible framebuffer color oracle. Restoring native
capture harnesses also need TERM/INT recovery and bounded media reads as
described in docs/VISUAL_REGRESSION.md.


Generated native probes must preserve embedded asset bytes. Check decimal C
arrays against independently pinned resource payloads with
`tools/check_embedded_bytes.py` before compiling the exact checked source. Do not
use broad text replacement after inserting arrays or rehash corrupted output as
its own expectation. Bind source/binary identities separately; this source guard
does not replace framebuffer and restoration gates.
