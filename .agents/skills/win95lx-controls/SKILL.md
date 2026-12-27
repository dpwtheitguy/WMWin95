---
name: win95lx-controls
description: Build, reuse, or audit classic Windows 95 controls in Win95LX, including VB-era buttons, menus, scrollbars, list boxes, dialogs, and task buttons. Use for visual fidelity, pixel alignment, control state, and regression checks.
---

# Win95LX controls

Use the active Win95LX checkout. Read `docs/CONTROL_TOOLBOX.md` for the current control APIs, per-control guidance, and the inventory of candidates. For shortcut placement, consult the Win95LX Start menu skill.

- Name the target Windows version, update level, and screen state. The project baseline is its local Windows 95 OSR 2.5 reference with IE4 Desktop Update. Control availability and appearance can vary by Visual Basic version and installed OCX.
- Capture original control states before changing layout. Measure guest pixels for geometry, text and icon origins, colors, and edges. Record the region and its owner, including which adjacent control draws an intentional border. Use authorized local source assets and keep those assets private.
- Reuse the existing Cairo painter for shell controls and scoped GTK styling for built-in app controls. Keep geometry and hit targets in the same implementation. Add an isolated primitive when a new measured control has no suitable existing implementation.
- Test the behavior with a unit test and run `make check-ui` for rendered checks. Add a reference region and an interaction case for each new control. Verify default, focused, pressed, disabled, and selected states where relevant, including mouse and keyboard. Test the same guest-pixel sizes at 800×600 and a larger viewport.
- Report exact matches by region and state. Check host viewer scaling separately when the reported issue is visible only at a particular zoom or monitor scale.
- Compare a field with its adjacent padding and full bevel, not only its text. Clear and clip dynamic labels inside the measured client region; test long labels cannot overwrite the arrow or borders. A dropdown list and an editable combo can have different text offsets and child geometry.
- For namespace icon views, resize narrow and wide in each implemented view mode. Verify wrapping or native scrolling, every item reachable by pointer and keyboard, hit targets after scrolling, and wrapped Web View descriptions. Preserve manual positions only where the reference supports them.
- For a ComboBox, exercise opening, selecting, closing, and applying from both mouse and keyboard. Compare the full open list and the closed focused field. For a scrollbar, compare the exposed track as well as the buttons and thumb in the same selected state.
- Scrollbar regressions must sample the exposed trough above and below the thumb at top, middle and bottom positions, including focused/unfocused, disabled/no-overflow and selected-list states. A correct thumb or border alone cannot establish the control's color. Check actual RGB values and stipple phase at 1:1, with a contrasting parent background to detect inheritance. The shared default is classic gray/white stipple. A white native TreeView/ListBox track requires an explicit style and independent reference evidence; record version-specific exceptions instead of assuming every white track is a defect.
- Measure scrollbar range, page, position, client bounds and thumb outer edges from the original (GetScrollInfo where possible). Use page-aware geometry for a viewport; a fixed thumb from a different item count can make an otherwise correct native white track look wrong. Compare the full bar at top/middle/end, not just its interior color.
- Audit both Cairo consumers and GTK `scrollbar`, `contents`, `trough`, `slider` and stepper nodes. Scoped GTK CSS must override theme gradients/transparency in relevant states. After changing a shared scrollbar, run every affected consumer, including Device Manager, Fonts/preview, combo popups, file lists, pointer schemes, Sounds and Display lists. Add new consumers to the track audit under `make check-ui`.
- For any popup using a GTK or device grab, use real pointer events to open it and click another tab/control/window. Verify dismissal releases its grab and the initiating click reaches its target exactly once. Check Escape, Tab, commit, focus transfer, broken grab, direct destroy and parent destroy while a pointer button is held. Never validate outside-click behavior only by calling the child DrawingArea handler: GTK can redirect it to the popup Window.
- For a window system menu, use the shared command profile. Check caption-icon click and Alt+Space, and verify which commands the original app enables at normal and maximized sizes.

## Checklist for screenshot fixes

1. Reproduce the reported state in the real original VM and Win95LX. Capture both guest framebuffers with QMP. Record resolution, theme, color depth, focus, selection, scroll position, pointer position, and the input sequence that matters.
2. Compare the control and its adjacent edges using the region mode in `tools/compare.py`. See `docs/VISUAL_REGRESSION.md` for the config. Measure dimensions, first text pixels or baseline, icon and arrow origins, bevel thickness, and exact RGB values. Check row and column counts before deciding whether a difference is spacing, clipping, or color.
3. For that control, capture relevant idle, hover, pressed, focused, selected, disabled, and open states. Check keyboard and pointer input, including cancellation where the original supports it. Sample the actual defect region in every state where the bug can occur.
4. Compare at 800×600 and at a larger guest size. For viewer scaling issues, separately verify host zoom at 1:1 and a fractional size, including pointer alignment at the control edges and away from the window origin.
5. Add the failing state to `make check-ui` and any needed geometry or input unit test. Report each matched region, state, and resolution and name any remaining differences. Keep the original capture separate and add each reproducible lesson as a regression case.

For Open, Save As, rename, new-folder, and file prompts, use the shared helpers in `win95lx/apps/dialogs.py`. Compare the file list inset, caption, toolbar, default button, and error/confirmation state. Run the CommonDialog check under `make check-ui` for both viewport sizes. Keep the filesystem fixture disposable and test Cancel and overwrite rejection before accepting a new implementation.

## Control Panel variants and capabilities

For applets, compare the prepared classic pre-IE4, IE4 Desktop Update and Plus! references independently. These three configurations do not establish every retail/OSR version. Record CPL/shell versions and tab/state with each original screenshot. Use `dev/capture_control_panel.py` for raw capture; inspect the actual window and tab before accepting automatic labels. Preserve variant differences rather than mixing their controls into one unverified sheet.

Test each applet through Control Panel, including keyboard access, pending edits, Apply, Cancel, failed backend rollback, reopening and the actual affected behavior. Saving a preference alone does not establish functionality. Disabled controls need an accessible reason and a consolidated capability report that distinguishes hardware absence, permission limits, incompatible Windows drivers and unfinished implementation. Keep guest-pixel acceptance separate from the resolution/host-viewer input matrix. Save a VM recovery checkpoint before changes and a working checkpoint after guest validation.

For native CPL geometry, use the private Win32 probe built by `dev/build_reference_probe.py` where available. Record HWND rectangles and the page font separately from painted borders; resource dialog units need an explicit measured client origin and font base. Build for the reference CPU (i386 baseline), not the cross-compiler default. Verify checkpoint creation rather than trusting an empty tool response; writable raw media can block QEMU snapshots.

Win95LX settings must not expose sudo, terminals, polkit password prompts or UAC-like elevation. Implement authorized privileged guest operations through scoped helpers and validate them from the active non-admin desktop. A development maintenance command is not evidence that the normal UI succeeds. Keep host privileges outside these helpers. Native access-denied errors and disabled controls with specific capability reasons are appropriate; do not add an elevation flow.

## Full scrollbar acceptance gate

Track-only samples do not accept a scrollbar. Capture the full control, including
both arrow buttons, exposed trough, thumb bevel and scroll corner, at empty,
one-page, first-overflow, top, middle and end states. Compare actual allocations
and arrow rasterization to the native control; include horizontal/vertical
intersection, Word Wrap toggles, resize and empty→populated→empty transitions.
Use physical pointer press/drag/release and keyboard/wheel input. Check minimum
thumb, full-range thumb absence, disabled arrows, pressed lighting, clipping and
live resize. A passing narrow RGB patch must never be reported as a full fix.

When assigning original icons/overlays, inspect the extracted artwork before
selecting a numeric ID. Resource IDs and zero-based icon indexes differ. In this
project's shell32 source GROUP_ICON29 is the share hand, GROUP_ICON30 the shortcut
arrow. Verify desktop and folder renderers independently; never treat a test that
copies the implementation's chosen ID as historical proof.

Namespace drag validation must distinguish rearranging an icon from transferring
an ordinary file and from creating a shortcut to a virtual object. Test drives,
Control Panel folders and applets against desktop, filesystem folder background,
folder icon, another namespace, title/menu bands and Recycle Bin. Capture native
left/right drags, modifier keys, default response, Escape/close, duplicate names,
and failed writes. Render before release: the global drag ghost must remain
visible outside the source pane without changing its stored position. Never move
or copy Linux '/' in response to a C: namespace icon drag. Treat reference shell
configurations as separate evidence; three configurations of OSR2.5 do not prove
RTM/OSR1 behavior.

Before comparing drag/drop between reference profiles, record SM_SWAPBUTTON or
equivalent logical button mapping. Physical-left may be logical-right in a saved
reference. Log modifier/key state at release, clear previous modal dialogs with
an explicit observed response, and wait for the OLE drop to finish. Exclude
captures contaminated by inactive residual modals. A native Yes/No prompt may
ignore Escape/Alt+F4; test actual delete-event/class behavior, not only a custom
key handler. Do not invent a Cancel button or infer variant differences from
swapped button settings.

Shortcut acceptance compares the actual renderer's full icon/label cell, not
just extracted resources. Startup overrides can replace an image after a correct
resource-ID test. In the measured IE4 desktop profile the folder base is Y−1
with selection phase1, while its arrow stays at nominal Y and untinted. Classic
uses a different folder base at nominal Y. Verify normal, selected, inactive,
long label and wallpaper states. Native unselected text backgrounds are opaque
system-desktop-color unions; selected long-label expansion differs by shell.
Use actual HWND/control rectangles before staging a full dialog: a consistently
wrong crop can falsely produce zero differences and wrong button hit targets.


## Theme colors and applet lifetime

A stock-gray match cannot distinguish aliased system roles. For theme-sensitive
controls, use independently changed native color vectors and a held-out vector;
bind coordinate-role data to the exact source artwork. Identify text roles per
control: the measured Display resolution labels use WindowText, while its
buttons have different roles. See docs/CONTROL_TOOLBOX.md for the scoped API.

Separate validated asset warming from one-time applet initialization. Test
reactivating the same window with pending edits after a real theme change,
closing and creating a new window, and failed tray launches with an already
active applet. Preserve pending values and the measured page-entry versus
CPL-creation bitmap snapshots; a failed open must not switch tabs afterward.

After applying a theme in the original VM, close old nested property windows and
open a fresh target applet before interpreting backend readback. Existing Sounds
windows can retain stale assignments. Keep stale-window captures as failed
controls, not evidence that Apply preserved a setting. Optional missing sections
in original .theme files require measured preview AND Apply behavior; do not
silently reject them or merge them with current settings based on a guess.

## Native icon stretching and palette ownership

For measured Win95 8-bit icon work, retain original AND/XOR planes. The16→20 probes use different image/mask row maps; an ordinary RGBA resize is not equivalent. Record source HICON bitmap size/depth separately from the requested system icon size. Scope new evidence to its actual GDI version, depth and source/destination sizes.

Use the original framebuffer as the color oracle. GetDIBits conversion can disagree with the visible result when raster operations reach nonreserved palette entries. Resolve against the actual complete physical palette, not a20-entry preview palette or RGB-channel XOR. Cache by source, geometry, background index and full palette identity; an otherwise unchanged background can still produce different fringe pixels. Keep resolved pixels qualified through the display filter and let later ordinary overlays remove that qualification.

The checkout’s docs/CONTROL_TOOLBOX.md, docs/VISUAL_REGRESSION.md and reports/THEME_ICON_PLANES_2026-12-19.md describe the measured API, counterexamples and repeatable native/GDK gates. Use those details when migrating icon-bearing controls.

## Reuse before implementation

Before adding a control, query `tools/check_control_reuse.py --lookup Gtk.Entry`
(or the Win95LX class name) in the active checkout. `config/control-map.json` is
the bidirectional index; entries distinguish model/painter, GTK adapter, layout
and missing support. It is not complete and partial mappings are not acceptance.
Use the existing adapter first. For a missing control, implement it in a shared
module, register the mapping and source, test states/colors/input/lifetime, then
use it in the consumer. Do not copy a local CSS patch or add a raw GTK control
to bypass the toolbox. New GTK child dialogs use `apps.gtk_controls.SystemDialog`
so the shared role provider attaches during construction; Cairo sheets continue
to use PropertySheet and the measured painters.

Run `make check-control-reuse` before committing. The staged pre-commit gate
checks new raw GTK construction/subclassing, including aliases/factory methods.
Legacy baseline sites remain debt; this gate does not accept them or detect every
hand-drawn primitive. Consumer input and real theme pixels remain mandatory.

## Document every deliberate GTK/color exception

Run `tools/audit_gtk_usage.py --output /absolute/private/fresh.json` for the full
authored-repo review queue, and `make check-gtk-theme-new` before committing.
Default to the shared control library and global appearance roles. A deliberate
raw GTK or fixed-color exception needs a real adjacent comment:
`# win95lx-theme-allow[color]: because this A8 mask encodes alpha coverage rather than visible system colors.`
Use `[gtk]` for GTK construction and `[color]` for local/fixed color. Explain the
specific reason and reference native/source evidence where relevant. Do not use
TODOs, generic approval text, a marker string, or a broad file-level waiver. A
comment before a CSS constant covers that literal block only. The staged hook
rejects new undocumented sites and loss of a documented exception; unchanged
legacy findings stay visible as debt. The audit covers test/development sources
separately and excludes ignored private/generated trees. Static comments and
shared registration never establish rendered/native acceptance.
