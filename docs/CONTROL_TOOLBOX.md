# Win95LX control toolbox

The working target is Windows 95 OSR 2.5 with IE4 Desktop Update. The Visual Basic names are useful for identifying controls. The toolbox below is an implementation inventory and a work list. Availability across VB4, VB5, and VB6 and the precise version of each optional OCX still need verification.

For Control Panel, keep classic, IE4 and Plus reference captures separate and record actual CPL versions. See the fidelity engineer instructions and `dev/capture_control_panel.py`. Raw automated tab labels are hypotheses until the images are reviewed. Static original artwork does not establish working controls; every changed setting needs a backend-effect, Apply/Cancel, failure and persistence check. Disabled features must explain their actual limitation, including when implementation is merely unfinished.

## Reuse the controls we have

| Control | Implementation and usage | Evidence to check |
| --- | --- | --- |
| CommandButton | Use `draw_command_button`, `metrics`, `parse_label`, and `resolve_default` in `src/win95lx/shell/command_button.py`. Pass original raw ampersand labels and actual HWND bounds. PropertySheet.button defers painting to resolve one enabled default command; it registers command Enter and Alt mnemonics. | `dev/check_command_buttons.py`: 88 original Win32/CPL cases, eight states, two widths, exact pixels at800×600 and1280×720. `dev/check_control_panel.py --buttons-only`: integrated GTK focus/default transfer, pointer bounds, mnemonic routing and true Add Language HWND geometry. See `reports/COMMAND_BUTTONS_2026-11-26.md`; standard-color96dpi text commands only. |
| Caption buttons | Use `Painter.caption_button` in `src/win95lx/shell/widgets.py`; keep the hit rectangle aligned with the drawn button. | Caption controls are separate from the measured CommandButton states; capture their own normal, pressed, disabled and focus behavior. |
| VScrollBar | Use `VerticalScrollbar` in `src/win95lx/shell/scrollbar.py`. Pass the viewport height and maximum value, then use `thumb_top` and `value_at` for drawing and dragging. The Background tab supplies native scrollbar sprites and C: reuses the control for its icon grid. | Verify both arrows, page-up/down, the thumb at both endpoints, and the same control size at a larger display mode. |
| Slider (TrackBar) | Display Settings uses shared slider geometry in `control_panel/display_settings.py`. The two Windows 95 sliders select the same mode on the single guest display. | Compare the native idle frame, test dragging and keyboard bounds, and exercise Apply, confirmation, and rollback. |
| Menu bar and popup | Use `menu_layout.py` for the Explorer headings, popup dimensions, and hitboxes. GTK accessories use the scoped styling in `accessories.py`. Keep an intentional content bevel with the pane that owns it. | Check heading origins, popup label gutters, accelerator visibility, row spacing, Escape, and mouse/keyboard selection. |
| Task button | Use `draw_task_button` and `button_width` from `taskbar.py`. Give the renderer a small icon, title, width, and active state. | Verify inactive and pressed frames, title clipping, task order, and switching between internal and GTK windows. |
| ComboBox | Use `ComboBox` in `src/win95lx/shell/combo_box.py` for selection state, row hit testing, and the popup renderer. Display Properties supplies the native field artwork and uses the shared list for wallpaper placement, color palette, and font size. | Compare open rows and closed focus against the original. Exercise pointer, keyboard, disabled state, dismissal, and Apply/Cancel. |
| ListBox and TabStrip | The Background tab uses native layout, with separate rendering for list selection and scrollbar. | Compare focused and unfocused selection, tabs, and the entire scrollbar track, including exposed track pixels after the selection changes. |
| System menu | Use `system_menu.py` for command order, enabled states, and Move/Size bounds. The shell and GTK accessories share those profiles. | Test caption-icon click, Alt+Space, Restore/Move/Size/Minimize/Maximize/Close, and disabled commands on fixed-size windows. Compare native profiles by app. |
| TextBox, OptionButton, and CommonDialog | See Run, Shut Down, and the shared file dialogs in `apps/dialogs.py` for current working states. | Verify caret, selection, default button, Cancel, focus return, and validation. The file dialogs still need full reference comparisons. |

## Inventory for the next passes

| Family | Candidates |
| --- | --- |
| Basic form controls | Label, TextBox, CommandButton, CheckBox, OptionButton, Frame, ComboBox, ListBox, HScrollBar, VScrollBar |
| Graphics and layout | PictureBox, Image, Shape, Line, menu and form chrome |
| File navigation | DriveListBox, DirListBox, FileListBox, Open and Save CommonDialog |
| Common Controls and other add-ins | TabStrip, Toolbar, StatusBar, ProgressBar, Slider, TreeView, ListView, ImageList, UpDown, RichTextBox, MaskedEdit |
| Runtime or data controls | Timer, Data, OLE container. Inventory these for completeness. Prioritize visual work where an app needs it. |

## Run the checks

Run `make test` for layout and interaction logic, then `make check-ui` for the rendered menu boundaries and reference-region comparisons at 800×600 and 1280×720. These checks use the staged assets and local screenshots in `private/`. See `docs/VISUAL_REGRESSION.md` for the capture workflow. For each newly implemented state, add the original capture, render the matching implementation state, and compare the smallest region that establishes the claim.

## Explorer namespace controls

`computer_view.py` renders the IE4 My Computer bands and Web View using independently sourced original control artwork, live address text, namespace icons, and matching pointer targets. `explorer_menu.py` owns My Computer's File profile and measured popup. Resolve command capability from the current selection and item type; an empty-selection screenshot must never become an always-disabled menu. Filesystem folder menus continue to use their own file-operation selection model.

`text_entry.py` supplies shared caret, selection, replacement, arrows, Home/End, Delete/Backspace and Ctrl+A behavior for single-line edit controls. Its first consumer is the address field. Reuse it instead of clearing the field merely because Ctrl+A was pressed.

Run `dev/check_computer_view.py` under Xvfb at 800×600 and 1280×720 (or `make check-computer-view`). It saves complete menus, selected-item states, band toggles, original hashes, and pixel rectangles. Namespace shortcut serialization is in `explorer/namespace.py`; unknown links must never execute arbitrary commands.

## Mouse property sheet and animation

`apps/mouse.py` owns the native 404×448 sheet, pending edits, pointer/keyboard hit targets and original AVI test playback. Reuse `MouseController` in `control_panel/mouse_preferences.py` for Apply/Cancel/persistence/rollback. Read actual backend state before applying unrelated settings; applying an artwork choice must not reset existing button mapping or acceleration. X11 acceleration readback does not prove an effect on an absolute tablet or a libinput device.

`assets/rle8.py` decodes bounded BI_RLE8 key/delta frames and preserves the prior image. `tools/stage_mouse_animation.py` stages the original private MAIN.CPL AVI and transparency. New animation consumers need independent input tests as well as a resource-derived frame; never substitute a static picture for a working control.

Run `make check-mouse` for both viewport sizes. See `reports/MOUSE_PROPERTIES_2026-11-26.md` for exactly accepted regions and the still-unimplemented trails, scheme management and theming paths.

## Native property-sheet measurements

Build `tools/native/w95probe.c` using `dev/build_reference_probe.py` for an i386-compatible reference tool. Run it inside a reference (for example `W95PROBE.EXE keyboard 0`) to collect child HWND geometry, fonts, combo choices, enabled states, trackbar ranges and a matching BMP in C:\W95PROBE. Keep captures private. Do not infer a page origin from the painted top of a GroupBox: its text and border do not coincide with its HWND bounds. `pixel_rect` requires explicit measured origin and font base. Verify VM checkpoints with `dev/snapshot_vm.py`; raw writable floppy media can prevent a complete save.

## Scrollbar track ownership and audit

`VerticalScrollbar.draw` defaults to classic system gray/white one-pixel stipple.
It owns the entire trough, independent of the containing white file/list pane.
`track="window"` is an explicit exception for independently measured native
Device Manager, Mouse pointer, Sounds tree and Display wallpaper-list tracks. Preserve a native
exception's reference/version record; do not use it as a general default.
Device Manager explicitly preserves the white exposed track measured in the
classic native TreeView. It is not inherited from GTK or the parent background.

`dev/check_scrollbar_tracks.py` samples exposed troughs in real Device Manager,
Fonts, Font Preview and ChoicePopup consumers. It verifies independent native
white exceptions as well. Primitive tests cover top/middle/bottom, no overflow,
parent-color isolation and movement phase. GTK audit covers the trough node as
well as the scrollbar background; a correct thumb alone is insufficient.

For a page-aware viewport, use `VerticalScrollbar.for_page(height, maximum, page)`. Do not use a fixed thumb from a reference with a different item count. Device Manager uses native page 16 and a 263px bar; its main HWND is 410×448. Full native strip comparisons and actual drag/wheel tests are in `dev/check_scrollbar_tracks.py`.

Custom GTK popups use shared coordinate translation/outside replay from `apps/popup_events.py`. Grabbed outside events can arrive on the Window, not its DrawingArea. Handle parent/direct destruction and focus changes explicitly; test the initiating outside click reaches the intended control once.

### Shortcut versus shared-folder overlays

In the project's original `shell32.dll` GROUP_ICON resources, **29 is the shared
hand; 30 is the shortcut arrow**. Resource IDs are not zero-based icon indexes.
Desktop and Explorer shortcuts use the target's base icon plus GROUP_ICON30.
Keep share overlays separate. Inspect the extracted artwork independently and
exercise both actual renderers; a test repeating the implementation's incorrect
resource choice cannot establish fidelity. `check_printers_shell.py` checks both
renderer identities, and `check_selection_details.py` compares the composed
shortcut pixels against the original arrow resource.

### Desktop icon cells and selection masks

Use `draw_icon_label` / `icon_label_metrics` from `shell/icon_labels.py` for
measured desktop text. The IE4 profile uses two unselected lines and expands
active selected text; inactive selection shrinks again. Classic is a separate
unlimited-line profile. Pass the system desktop color rather than sampling
wallpaper; native text unions are opaque. Focus inversion on standard VGA
colors is palette-index XOR15, not RGB inversion. Nonstandard palettes need
independent evidence/overrides. Current user-facing runtime remains IE4.

Desktop new-item pitch and viewport clamp use `DesktopIcons.CELL_SIZE`75×75;
folder-cell geometry remains separate. Preserve manually stored coordinates.
Long labels can extend the item hit rectangle beyond one cell; clip hits to the
desktop client rather than allowing text under the taskbar to act as a target.

`Painter.selected_image(..., phase=0)` keeps existing semantics. The IE4 desktop
folder asset is one pixel above nominal origin and needs phase1; overlay30 stays
nominal/untinted. `selected_icon_mask` caches up to128 strong immutable source
surface/phase keys. Load a new surface for a changed asset; if mutating alpha in
place, explicitly clear the cache. Actual-renderer comparisons belong in
`check-shortcut-visuals`, not only tests repeating resource IDs.

## Applet transactions and real input

Desktop Themes adapts the existing Wallpaper, Mouse and Sounds providers through
`control_panel/theme_preferences.py`. Snapshot both active state and exact saved
bytes; include a provider which mutates then raises in rollback. Refresh the
actual shell image cache, reload authoritative closed-app preferences and guard
conflicting pending Properties windows. Resolve image profile changes at preview
and Apply time. `make check-themes` exercises actual GDK pixels and input at two
viewport sizes in256/TrueColor. Only named Current/control regions are accepted;
selected-photo conversion and global palette realization remain open.

Add Printer separates stable queue identity from its human label. Use the
create-only `PrinterInstallationClient` on a worker, not CUPS discovery or
installation inside drawing/GTK callbacks. Keep Finish single-dispatch while
bounded work is in flight, report partial identity truthfully and reveal the
initial selected manufacturer/model in long lists. `make check-printer-wizard`
checks real input at both sizes; `make check-printer-installation-backend` is
explicitly limited to the owned development guest. See the guest privilege ledger
for the service installer. Never infer write permission from readable inventory.

QMP event acknowledgement is not an input/paint completion barrier. Observe the
expected state before issuing the next action and distinguish transitional
captures from reproducible defects. For exact color claims capture the final
framebuffer after GTK palette filtering; a direct DrawingArea render bypasses it.

## Local package Setup wizard

`apps/setup.py` composes bitmap text, shared command buttons, native radio/check
artwork and the shared vertical scrollbar. `control_panel/setup_wizard.py` owns
navigation; `local_installer.py` shares package jobs/recovery/logging with the
registered installer. Use `open_setup(shell,path,owner=parent)` so Finish/Cancel
restores the originating applet and destroys the blue backdrop. DEB display icons
are staged by `tools/stage_setup_icon.py` with private provenance.

Run `make check-setup-unit` and `make check-setup-ui`. Never infer actual reinstall
from returncode0 plus unchanged installed version: APT --no-upgrade can silently
skip a --reinstall target. Check physical input, repeated Start prevention, Back
plan invalidation, pending Cancel intent, owner focus, actual dpkg unpack/configure,
registry reopening and the event log. Keep profile pixel acceptance separate from
working transactions; the current wizard is not native full-window accepted.

## Taskbar and menu pointer regressions

The Taskbar Properties first slice reuses `PropertySheet.load_frames` for an
in-memory frame and native checkbox/command artwork. Show Clock and Auto hide are
connected; the complete applet and drag/docking behavior remain unfinished. See
`reports/TASKBAR_MENU_PROGRESS_2026-12-10.md` for capability reasons and evidence.

Run `make check-menu-pointer` after menu input changes. Open a heading by click,
hover every other heading without clicking, then hold a button across headings
and release on one enabled command. The command must execute once on release,
menus must close before a modal opens, disabled/separator rows stay inert and an
outside release cancels. Exercise GDK double/triple notifications and96/120dpi;
calling action handlers directly cannot accept this behavior.

Use `shell/file_associations.py` for common-dialog, Explorer and desktop icons.
A generic Notepad image for every file masks missing file-type integration. Check
DEBs and shortcut targets/arrow overlays in the actual Open dialog. Retain native
16px art where available and avoid bilinear scaling of bitmap icons.

When reusing native group/preview artwork, clear complete old control outer bounds
before replacing a baked-in button. Compare adjacent shadow pixels as well as its
live label and bevel; the Taskbar Programs-tab check rejects stale right edges.
