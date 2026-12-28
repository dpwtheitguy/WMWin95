# Win95LX control toolbox

GTK scrollbars use `style_scrollbars(scroller)` and the shared
`shell/scrollbar_colors.py` appearance CSS. Call the helper for each actual
ScrolledWindow; application-specific CSS alone does not supply no-range
tracking or stepper behavior. The shared provider refreshes colors on live
changes and return to stock. Palette-filtered windows also need a qualified
region collector: thumb/stepper role operations are bounded to their actual
GtkRange allocations, leaving the trough and document outside that ownership.
Do not exempt whole widgets from conversion or infer roles from RGB values.
See [scrollbar fixes](../reports/SCROLLBAR_THEME_FIXES_2026-12-26.md) for scoped
color/input evidence and remaining native geometry checks.

Date/Time static theme frames reuse `control_panel/property_frames.py`,with
independent classic/IE4/Plus keys bound to the original two bitmap files.
`stage_property_sheet_roles.py` validates pinned native Date/Time JSON and
explicit bounded dynamic/quarantined regions. Keep the runtime overpaint
consumer in `asset-stage-dependencies.json` so geometry changes invalidate
setup reuse. These regions are incomplete work,not fixed-art acceptance.
The weekday header is separately compared including glyphs and bevel;the
legacy combos and clock remain unqualified. See
`reports/DATETIME_THEME_COLORS_2026-12-20.md` for the current scoped evidence.

For Date/Time read-only dropdowns,use `apps/property_choice.py`,which adapts a
small selection protocol to the existing owned `ComboPopup` loop. It uses shared
`ComboList` with an explicit precomputed focus pattern;editable WordPad retains
its existing default without that border. Native read-only row focus uses
WindowText/Window DC colors,not the closed ComboBox's HilightText/Hilight pair.
Do not infer its brush from Plus alone. Native Date/Time keyboard changes commit
immediately and Escape retains them;pointer hover is pending until release.
Field press opens while held,and the first outside tab click is consumed.
Only Date/Time's12/15-row use is qualified here;measure other consumers before
migrating them. See `reports/DATETIME_READONLY_POPUPS_2026-12-20.md`.

Compile generated GUI actors before upload,and check input files before starting
a matrix. Match actual displayed control values and identities;system time or
the first same-titled window alone cannot establish a fresh dialog preview.
Keep harness failures separate from feature acceptance. A derived `ComboPopup`
window also requires its own entry in the theme-consumer audit.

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

Date/Time's year edit now uses `control_panel/year_edit.py` with the shared
classic selection model. `control_panel/held_repeat.py` owns a cancellable
500/100ms pointer-repeat timer;its callback stages values rather than performing
privileged writes. The year consumer previews the final date on release,matching
native tracking-loop evidence. Preserve generation guards and teardown;ignore
GTK supplemental double-press notifications on spinner arrows. The year adapter
uses elapsed monotonic hold time for its measured five-year acceleration and
alignment;leaving resets acceleration without restarting the repeat delay.
Pressed-arrow artwork and exact timing remain incomplete,so this is not a
universally accepted spinner. Qualify other consumers independently. See
`reports/DATETIME_YEAR_ACCELERATION_2026-12-20.md` for native/guest evidence and limits.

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

For Calculator and Minesweeper, audit the original executable's MENU resource
with `tools/menu_resources.py` (private output only). This supplies independent
labels, mnemonic markers, accelerators, order and separators; runtime enabled
and checked states still need original-VM observations. A GTK RadioMenuItem does
not establish native indicator art: both original selected difficulty and
Calculator Standard use a checkmark in the measured states. Reserve keyboard
ownership while a menubar is selected so a window-level game/calculator handler
cannot consume Escape, Enter, Space or arrows before GTK processes the menu.
Verify click→hover switching and held-button release physically; handler-only
tests are a preliminary gate, not physical routing acceptance.

Minesweeper art is staged from original BITMAP410/411,420/421,430/431 with
`tools/stage_minesweeper_assets.py`. Keep all six color/monochrome strips at1:1
and confirm semantic sprite indices against native states. Visual guesses from
a tall contact sheet can reverse digit/face indices; extracted bytes alone do
not accept their runtime assignment. Preparation belongs to setup, not drawing
or a click handler.

Calculator's keypad uses original System10pt (`VGASYS.FON` FONT31), while its
menus/readout use MS Sans Serif8. Use the measured native font for each role;
substituting one font across all controls can preserve geometry while changing
every key's artwork. `tools/stage_calculator_assets.py` preserves the full FNT
glyph set rather than embedding finite key-label screenshots.

After direct model/widget changes, settle the GTK frame clock before reading a
framebuffer. Assert intended model and live label text independently, then inspect
the captured pixels. The Calculator audit caught stale5. frames captured before
negative/decimal updates; those artifacts were retained and rejected instead of
changing product rendering to match an invalid comparison.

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


## Taskbar Properties and cursor context placement

Taskbar Options uses native OSR2.5 IE4 frames/tab strips with live checkboxes,
preview choice and footer controls. `apps/taskbar.py` keeps selected tab and
keyboard focus independent. Only controls in the page/footer band enter Tab
order: the caption Close target shares Cancel's action and must not move footer
Cancel ahead of checkboxes. Native checkbox HWNDs are183×16 at y225+31n;
painting starts one pixel lower. Test full focus outlines and labels together.
`dev/check_taskbar_tabs.py` compares full default/tab-focused Options sheets and
all compact root-menu states, and tests physical tab input and preference effects.

The independent `shell/taskbar_layer.py` surface is bounded to bar/open-menu
extents and translates physical pointer coordinates back to shell coordinates.
Ordinary applications stay below an enabled dock; native popups remain above it.
`dock_stacking.py` observes root stacking changes without redirecting window
management. The dedicated session starts `xcompmgr -a` for automatic server-side
compositing, without effects; runtime requirements belong to setup. Do not infer
VM scanout acceptance from an X11 pixel read alone: the QEMU framebuffer also
needs to retain the desktop when an independent native popup/window is mapped.

Taskbar popup placement opts into `StartContext(cursor_anchor=True)`: use the
actual pointer and **full screen** bounds, not a taskbar-excluding work area.
Overflow at the right flips left of the pointer; bottom overflow clamps to the
screen bottom and may overlap the taskbar. A Properties-only popup still ends
at the same row as the full native menu. The IE4 row has24px text origin,
P&roperties mnemonic and ordinary weight. Preserve other contexts' placement
until independently reviewed. Six geometry cases and physical stacking/placement
regressions cover this; see `config/taskbar-context-reference-profiles.json`.
Reject native captures that clicked a task button and opened its system menu.
Native menu content and dimensions differ between classic and IE4; placement
acceptance does not establish the full context command list.

Native-reference review must confirm the selected page visually, not merely trust
a filename. Prefer actual GetWindowRect over estimating a frame's outer edge:
the classic Taskbar Properties origin was78,65, and a one-pixel assumed-origin
error created false variant differences. Keep rejected captures/comparisons.
For menu focus, GDK can report a virtual FocusIn without transferring keyboard
focus; validate X11's actual focus before dismissing. Dock ordering must ignore
peer docks and be tested with two desktop instances; strict adjacency can cause
an infinite restack storm. Cover open-menu teardown and guard closed X handles.


For a small focus gate, use `make check-focus PYTHON=/usr/bin/python3` with the
optional focus-qa dependencies and private assets prepared. It runs three
isolated fixtures and stops on failure. `check-focus-extended` adds larger and
125% pointer cases. Each child has a deadline; the runner terminates only its
owned process group and records timeout/unrun states. Reports pin source/test
hashes and invalidate a run if tracked inputs change. This is taskbar plus
Explorer-menu coverage, not an all-applet focus certification. The reusable
skill is `skills/win95lx-focus/SKILL.md`; the bounded reviewer is
`docs/agents/focus-reviewer.md`.


Taskbar follow-up: `shell/taskbar_commands.py` separates native-measured geometry
from shell effects. Skip-taskbar metadata excludes Taskbar Properties from task
buttons without hiding ordinary applications. The fresh native initial position
has a3px work-area gap; do not infer placement from moved asset crops. The scoped
Taskbar context commits commands on release, supports drag-out cancellation and
unique mnemonics. Original API geometry has independent classic/IE4/Plus records
in `config/taskbar-arrangement-reference.json`; other metrics remain unmeasured.
`dev/check_taskbar_commands.py` tests effects, undo, native/internal windows,
physical input, document arguments and unsaved-editor cancellation.

## Hit-list ownership and native keyboard variants

A rendered surface's hit list must travel with every index used to interpret it.
TaskbarLayer owns its Start-menu prefix boundary independently of Root's desktop
icons. Save, install and restore both hits and boundary during drawing and input,
including exceptions. Regressions must include a populated desktop: an empty
fixture can leave an invalid Root index accidentally inside the layer's list.
See `tests/test_taskbar_hit_ownership.py` and `dev/check_run_edit.py --desktop-files 10`.

Do not assume Ctrl+A establishes the same native edit selection in every shell
version. Verify selection direction and resulting text in each original before
accepting an arrow-key expectation. Prepared classic and IE4 Run differ; the
universal arrow change was rejected. See
`reports/RUN_KEYBOARD_VARIANTS_2026-12-17.md`. This is bounded research, not full
Run or global hotkey acceptance.


## Internal Explorer control menu gate

`SystemContext` uses the measured127×117 default-font popup. Keep its width
separate from GTK's unqualified host layout. Use the shared command registry for
mnemonic underlines and enabled command dispatch. Caption-icon opening starts
unselected; Alt+Space selects Restore even when gray. Arrow navigation may
select disabled commands; dispatch must still reject them. The maximized anchor
is0,18 for a window at0,0; the restored anchor is window+4,+22.

`make check-system-menu` checks sealed native whole-popup states and runs owned
X11 physical input at two viewport sizes. `config/system-menu-reference.json`
contains only accepted states; missing IE4 mouse/RTM/OSR1 states do not inherit
acceptance. See reports/EXPLORER_SYSTEM_MENU_2026-12-18.md for actual guest evidence
and the scoped bold underline, emboss and corner-pixel exceptions.


## Native keyboard and selection lessons — 18 December 2026

Command eligibility must come from current page/selection/controller state, not the last paint. Queue page change plus Alt mnemonic without a rendering barrier; also test leaving the page plus its old mnemonic. Do not force a repaint to make input work. System's queued Alt+T/C and Properties cases provide the regression pattern.

Keep tabstrip keyboard focus separate from active page and from pointer tab selection. Measure modifiers independently: Keyboard arrows clamp, Ctrl+Tab/Page keys wrap, Alt arrows do nothing. Native pointers can select a tab while moving focus into its page. Other applets can differ; Keyboard's opt-in does not accept every PropertySheet consumer.

Captured frames can retain a focus border or caret. Remove that state when focus moves and render the measured replacement; a correct initial frame does not accept radio/tree transitions. Preserve raw native label text and trailing spaces. A four-space optical-device label changed its selected rectangle by12 pixels; correcting the independently verified fixture resolved the mismatch without a per-label runtime exception.

Use normal Win32 APIs and marshalled standard messages for native introspection. Pointer-bearing custom control messages such as TVM_GETITEM do not marshal across processes and can fault the reference process. The recorded failed probe was restored from its checkpoint. Prefer registry/Properties text, measured raster bounds and safe APIs; keep failures and verify reference restoration.

Evidence and reusable gates: reports/SYSTEM_KEYBOARD_DELIVERY_2026-12-18.md, reports/KEYBOARD_TAB_MODIFIERS_2026-12-18.md, dev/check_keyboard_tabstrip.py and dev/check_system_device_tree.py. These are bounded control checks, not all-applet acceptance.

## Popup origin and boxed GTK geometry

Use `Gdk.Rectangle()` followed by explicit `x`, `y`, `width` and `height`
assignments. Constructor arguments may be silently ignored by PyGObject.
`dev/check_gtk_geometry.py` rejects this recurring hazard. Compare popup origin
relative to its actual visible owner as well as its full raster: a correct crop
can conceal wrong placement. Verify logical owner caption state while the popup
holds input, Escape focus return, and real X11 focus after accessory destruction.
Never raise the desktop merely to restore keyboard focus.

## Font inventory refresh must preserve the session

A Fonts test must start after the normal session has registered its bundled/theme
font collections. Exercise installation and removal, then verify every preexisting
face remains discoverable in the same process as well as checking the new personal
file with external `fc-list`. Fontconfig reinitialization can discard application
font registrations while still reporting successful installation. Empty catalogs
and isolated personal directories cannot detect that failure. Include failed
installation, rollback and repeated refresh; do not accept a fix solely because
the new font appears. Keep fixtures disposable and prove removal preserves the
source of a linked registration.

## Plain Edit and constrained symbol fields

`SingleLineEdit` in `shell/text_entry.py` is an opt-in plain Edit model. Pass the
measured consumer limit (Keyboard's test field is30,000). It preserves pasted
Tab/LF/control characters, stops at CR and clips a replacement to remaining
capacity. Existing `ClassicEdit` remains strict for constrained Regional symbol
fields; do not relax its paste validation globally. Both retain the measured
classic navigation/clipboard aliases, including Ctrl+A no-op. The older
`TextEntry` has different semantics and must not be substituted silently.

The model does not establish a complete widget. Its consumer still needs native
padding, caret/selection raster, actual pointer editing, scrolling, independent
clipboard readback and lifecycle checks. GTK text conversion can normalize CR/LF:
prefer raw UTF8_STRING/STRING targets where preservation matters, treating a
negative SelectionData length as unavailable and a valid zero length as empty.
A reported QMP click or an injected None-only clipboard stub is insufficient
acceptance. Long-input rendering must measure advances once and draw only the
visible glyphs; never measure every growing prefix inside the paint loop.

## Theme roles and existing property sheets

Stock gray aliases several roles. Qualify theme-sensitive controls with distinct
native role colors and an independent held-out vector, including disabled text
and inner bevels. In the measured IE4 Display sheet, dynamic resolution labels
use WindowText; the grooves use ButtonShadow, ButtonDkShadow, ButtonLight and
ButtonHilight. Do not extrapolate these roles to unrelated controls. Shared
command colors remain opt-in until their consumers have native evidence.

Use `display_body.warm` for atomic source-bound asset validation and cache
preparation, then `display_body.begin` once per newly created Display sheet.
Reactivation preserves the existing tab, pending edits and monitor snapshot.
Background page entry and Settings/Screen Saver creation have different native
bitmap lifetimes. Dynamic bitmap clips must use `display_body.image`, including
moved slider thumbs; copying the original RGB source bypasses semantic colors.
Painting performs no asset I/O or decompression.

Test existing-window reactivation after a real color Apply, close/new, all input
failure/retry paths and tray activation while Display is already active. Check
both X11 focus and the desktop keyboard-selection model. A failed preflight must
not fall through to a tab change. After original-VM Apply, close nested applets
and inspect a fresh instance: existing Sounds property windows can be stale.

RunSurface uses Shell.hit flat five-field records; property-sheet nested rectangle/action records are a different contract. Exercise actual pointer OK/Cancel, not only keyboard submit. A reused hidden Run window needs measured server input ownership and timestamp-safe handoff, with external-client race tests.

For audio previews that own child processes, replay `dev/check_theme_audio.py` in its required service scope. Test completion, pointer/keyboard Stop, row/tab changes, Ctrl+Tab, child Close, owner teardown with held input, disabled/no-file state and actual backend failure/retry. Observe process exit, timer removal, GTK grab release and actual X11 focus independently; a normal-looking button is not teardown evidence. Use the private audio fixture rather than routing validation through host speakers. Recorded audio needs a source-identity oracle; its correctness has dedicated tests. The fixture does not supply native visual acceptance or replace actual device input checks.

Themes preview Close regression: Space must arm on key-down and activate on release, suppress repeated activation, and clear on focus transfer/teardown. Verify actual repeat-event counts and capture after repeat, not only the first down frame. Its measured Plus stock-gray focus perimeter alternates system face/black; a solid rectangle leaves80 excess pixels in75x23. The correction is scoped to this applet until other consumers/profiles receive independent gates. See reports/THEME_PREVIEW_KEYBOARD_NATIVE_2026-12-19.md.

Embedded native previews: an HWND/class/rectangle proves that a child exists,
not that its content has painted. The legacy Nature monitor capture is black;
a new settled capture proves its static bitmap. Check two settled frames before
choosing animation versus static acceptance. Keep the real Win32 HWND distinct
from its X11 socket/parent IDs, and record live IDs before child removal clears
the socket. Direct foreign windows bypass our palette renderer; the isolated
Wine/XComposite/Cairo prototype fixes the named Nature device-color case using
the existing VGA6 conversion, with independent native evidence. See
reports/SCREENSAVER_EMBEDDING_2026-12-19.md for its ownership and delivery gates.

Preview companion ownership: `WineScreenSaverRuntime.launch(identity,'preview',
companion=parent)` owns one prefix lease before `parent.start(env)` and retains
it until renderer, parent and Wine-server cleanup succeed. Parent controllers
are fresh, internal worker objects with process/start/stop, and must publish
an owned process before startup can raise. Stop failure is not permission to
forget the parent or release the lease. Keep direct HWND and XID separate and
use atomic ready-file publication. See SCREENSAVER_PREVIEW_SESSION_2026-12-19.md;
the fixed-name QA helper is not the product controller.

`WinePreviewParent` is the candidate worker controller for unique preview IPC.
Its ready `pid` is Win32, not Unix; use the owned Popen process for Unix lifetime.
Assign focus before launching when testing NOACTIVATE—restoring it afterward
can hide a startup defect. Compare before-start and before-embed framebuffers,
then check the actual taskbar/compositor separately. Heartbeat expiry is not the
same as a literal process-crash test. See SCREENSAVER_PARENT_CONTROLLER_2026-12-19.md.


Themes' desktop icon mapping and My Computer application icons have separate ownership. Use `control_panel.theme_icons.window_icon` for caption/task/status application icons; keep desktop and namespace providers on their live maps. Native Plus95 Icons-only Nature Apply changes desktop artwork but leaves existing and fresh My Computer window icons stock. The prepared IE4 and Plus stock icon anchors differ; keep named profile evidence separate and resolve the cause before declaring global pixel parity. Do not accept a test that merely routes the selected desktop PNG into every small-icon consumer.

Explorer band artwork uses `shell/explorer_colors.surface` with source-bound coordinate planes staged by `stage_explorer_roles.py`. Cache parsed/source-verified masks and palette surfaces; repeat color and qualification coverage together. Do not rely on LiveContext.fill to inherit a registered image mask. Preserve fixed artwork and original in-memory images. The measured toolbar child ink occupies band rows3..42 and can overlay the right bevel when a command is clipped; use the cached foreground layer, not an opaque button-face repaint. Run the new native color gate plus real Apply, resize, Up/Back and unselected-component checks. Keep the Plus address-icon exception and unsupported profiles explicit.

## Caption geometry and theme metrics

`shell/window_caption.py` owns immutable `CaptionMetrics` and `CaptionLayout` rectangles used by both drawing and pointer targets. Pass realized frame, caption and small-icon sizes; do not infer small-icon size from the HICON bitmap or theme name. The prepared Golden Era state reports20px system small icons while its actual WM_GETICON bitmap remains16px. Supplied artwork must already have the requested size. Variable command glyphs use the existing prepared source-API catalog; missing glyphs return an explicit unqualified result.

The shell currently binds the measured stock18px command rectangles; normal and maximized windows share the same formula, removing the old one-pixel normal-window error and maximized special adjustment. Full theme-dependent nonclient/client layout is still incomplete. A passing larger caption primitive is not permission to enlarge only the caption over an unchanged menu/client. Reflow menu fonts, address label, status band and hit maps as one qualified migration. Pressed commands, long-title clipping, other DPI and icon resampling need separate evidence.

## Indexed icon planes and20px captions

`assets/icon_stretch.py` prepares original16px icon-DIB AND/XOR data at16 or20px for the measured Win95 GDI8-bit context. The color and mask row maps differ; source alpha alone cannot model background-dependent raster-operation pixels. Nonbinary masks, other sizes and non-stock source palettes are rejected instead of silently interpolated.

Prepare outside painting: `prepare(decoded_icon_dib_pixels, size=20).resolve(actual_background_index, actual_physical_palette256)`. Pass the returned `ResolvedIcon` to `window_caption.draw`, or call its `paint(p,x,y)` method. This registers opaque indexed coverage with LiveContext so the already realized RGB survives the legacy >256-color filter. Passing its underlying Cairo surface directly drops that provenance. Re-resolve when any destination palette entry or background index changes; source RGB values under transparent AND bits must be preserved.

The caller supplies a verified full physical palette, including hardware DAC realization and current palette ownership. A20-entry logical/preview palette is not sufficient: SRCINVERT can reach otherwise unused entries. Existing live Explorer client layout and runtime palette ownership are not completed by this primitive. Scope/proofs and limitations are in reports/THEME_ICON_PLANES_2026-12-19.md.


## IE4 Explorer band allocation

Use `shell/explorer_layout.py` with explicitly realized caption, header/menu/status font cells and toolbar button height. `computer_view.draw(...,metrics=...)` consumes the candidate layout; defaults preserve stock behavior. The live Themes producer is still pending. Do not connect only the caption or assume toolbar labels retain a stock font: Nature wraps its label and changes native button height40→55. Header, entry, toolbar, menu and status have separate font owners. A matching namespace clip does not accept their raster or input. The native consumer passes6cases; ordinary live allocation remains held. See reports/THEME_EXPLORER_LAYOUT_2026-12-19.md.


## Explorer control font records

The65-record qualified font catalog preserves all53 previous records and adds12 measured logical requests. Use actual FontLibrary/Painter glyphs; do not scale the old MS Sans Serif bitmap to approximate the observed20px cell or let FreeType's13px Century Gothic cell replace the native16px cell. Placement needs independent whole-string and framebuffer proof: GetCharWidth/single-character extents disagreed for normal Lucida Sans; measured GCP advances agree across95characters,32strings and1/32-bit DIBs. The42 actual guest offscreen font regions match, with no Python file reads during warm painting. Preserve per-control styles: Golden Era menu italics and regular header are different. Font availability does not establish role ownership. See reports/THEME_EXPLORER_FONTS_2026-12-19.md.


## Prepared IE4 control font sets and consumer audit

Use `shell/explorer_fonts.prepare` outside painting to resolve/warm immutable role records. The measured header changes caption weight to400 while preserving style; toolbar/address use icon font, menu/status their own records. The66-record atlas adds the italic News Gothic header used by Windows95/More Windows. All13 Plus presets pass130 font and26 button-plan checks; Sports wraps and shrinks to70px, rather than a constant76px cap. Layout is still held at8/26 provisional viewports; this is not permission to connect caption-only geometry. Native pre-Apply theme identity and post-Apply labels are separate readbacks; HWND reuse is legitimate after observed close. See THEME_EXPLORER_FONT_OWNERSHIP_2026-12-19.md.

The33-module `config/theme-consumer-audit.json` is a work index, not acceptance or a runtime dependency. Audit captions, menus, applet bodies, lists/editors, scrollbars, dialogs and states separately. Original icons can contain intentional fixed whites; source-bound independent color vectors must identify dynamic background pixels before a shared change. The current Web View white-backed illustration/title and Add/Remove Programs gray body are reported gaps.


Theme-preview label regression: `dev/check_theme_preview_labels.py` uses `config/theme-preview-label-reference.json` to bind original metadata/captures and exact frozen guest source/assets. It compares labels plus adjacent padding/bevel pixels without masks, including fresh and already-open color/rollback states. See reports/THEME_PREVIEW_LABELS_2026-12-19.md for90 exact scoped regions and limits; this is not whole-applet acceptance. Keep pointer conditions matched and investigate unstable original paint independently before accepting an edge.


Default Visuals full-window gate: `dev/check_theme_default_visuals.py` validates frozen guest source/assets and native metadata,then compares all six rows at both test sizes and initial/reopened states without masks. `tools/stage_theme_default_names.py` prepares display labels only from pinned selected-row readback;DLL extraction indices,PE group IDs and image IDs remain distinct. Use `dev/owned_x11.py` for owned GUI fixtures;its teardown stops only Wine prefixes within that temporary root before deleting it. See reports/THEME_TEST_BUILD_V36_2026-12-19.md for24 exact windows,actual effects and profile limitations.

### Desktop Themes resource preview versus customization

The Plus95 Pointers/Sounds/Visuals resource viewer is read-only. The native
Visuals File Name Edit has ES_READONLY (0x800),verified in78 original captured
row states;the dialog's Cancel command is disabled. Do not turn this preview
into a theme editor to compensate for incomplete customization elsewhere.
Manual sound assignments belong in Sounds Properties,pointer assignments in
Mouse Properties,and wallpaper/screen-saver choices in Display Properties.
Saving the resulting combination belongs to Desktop Themes → Current Windows
settings → Save As. Validate those routes independently,including actual effects,
Cancel/Apply and restart persistence. Dedicated desktop-icon customization needs
its own native Plus/profile inventory;the preview and icon provider do not prove
that UI exists or is complete. See THEME_CURRENT_RESOURCES_2026-12-19.md.

### Prepared property-sheet colors and program-list focus

`control_panel/property_frames.py` loads only explicitly registered, hash-bound frames from `property-sheet-roles.json`. `PropertySheet` prepares complete surface sets during appearance changes, publishes only successful groups and releases them on destruction; painting never decodes/rebuilds these assets. Unknown consumers retain their captured frames and remain unqualified, rather than receiving an RGB-based tint. `tools/stage_property_sheet_roles.py` requires independently pinned native coordinate/color vectors. Native owner-drawn11px Windows Setup checkboxes are a verified fixed-art exception.

`control_panel/list_focus.py` models the measured APPWIZ ListBox device-index XOR operation. Prepared classic/IE4 and Plus reference configurations use different solid/dotted brushes; preserve that distinction without treating it as a general Plus-installation effect. Patterns use Window/WindowText DC colors and invert the actual row background and text indices. They are prepared outside painting and reused. Unsupported middle-palette indices or other modes return no qualified renderer; the legacy fallback must not be called accepted. Dangerous Creatures is a current example. See reports/PROPERTY_SHEET_THEME_COLORS_2026-12-19.md for independent native rows, real guest click/keyboard checks, rejected probes and remaining gates.


WordPad bitmap lifetime: `control_panel/wordpad_art.py` wraps the source-bound shared role frames only for explicitly catalogued lifetime planes. Marker DDB colors retain birth device indices; XOR uses cached birth ButtonText. Prepare on appearance changes, draw cached surfaces, preserve tagged coverage on reuse. Three-profile native fresh/causal gates:882 comparisons,994968pixels exact; see WORDPAD_THEME_COLORS_2026-12-20.md. Do not apply this lifetime policy to unrelated controls or infer truecolor/dither/mode-switch acceptance. Caption/menu/status and whole-window parity remain separate gates.


WordPad chrome typography: reuse `window_caption.draw_text` and opt-in restored `draw_frame_edges`; `control_panel/menu_typography` preserves original GtkAccelLabel ownership and measures per-font heading widths. `status_bar.draw_wordpad_status` uses the independently measured control font, not the NCM status request. `LiveContext.set_fill_rule` mirrors Cairo clip holes into coverage. Native validator: `tools/check_wordpad_typography.py`, pinned `config/wordpad-typography-reference.json`, complete asset inventory required. See WORDPAD_CHROME_2026-12-20.md for72 primitive passes,50 remaining whole-window differences and unfinished larger metrics/workflows.


Prepared fringes use immutable `RenderedSprite` extras published with `RenderedFrame`; never read mutable renderer extras during paint. Bound each blit even for Cairo SOURCE contexts. `palette_icon.PaletteIcon` is source/size/profile-qualified for the measured16px WordPad icon; retain birth device indices,not cached RGB. Native art gate `tools/check_wordpad_art.py` checks source/catalogue identity and original pixel/API evidence. Actual caret buffer/root coordinates and natural blink phase are separate input/visual requirements. See WORDPAD_DDB_LIFETIME_2026-12-20.md;whole app/all-theme acceptance remains incomplete.

WordPad combo artwork uses measured birth scrollbar metrics:16px existing versus13px fresh. `wordpad_art.control_names` selects a source-bound role variant before construction;do not scale arrows or resize existing controls on a live metric update. Source aliases retain exact original PNG identity. Open popup styling/owner focus is separately unaccepted;see the WordPad combo metrics report.

## Numeric combo popup (partial consumer qualification)

`control_panel/combo_list.py` draws the measured native numeric ComboLBox using shared ComboBox/VerticalScrollbar primitives. `apps/combo_popup.py` owns GTK grabs, pending selection, replay and teardown. Its first consumer is WordPad's size field. Pass the field's birth arrow width separately from the popup's current scrollbar metrics, an explicit close-up focus target and the owner's live palette provider. Capture keyboard ownership at the owner, scoped to the editable combo descendant. Supplemental double/triple press notifications must not become a second action. This is not a general accepted combo replacement: see `reports/WORDPAD_COMBO_POPUP_2026-12-20.md` and the sealed reference gate before extending consumers.

Native editable-combo follow-up: WordPad's Up/Down changes commit immediately and survive Escape, while hover remains pending. Home/End edit the field; temporary text typed with its list open is discarded on close in the measured cases. Unmatched custom text has no selected row or text highlight; a prefix such as7 completes to72 on opening. Keep these consumer-specific rules separate from generic ListBox navigation. The expanded ComboLBox gate checks54 states, including unselected and scrolled viewports. Field caret animation is not accepted by a caret-off comparison.

`control_panel/caret.py` supplies an active-only, generation-safe phase clock; `apps/entry_caret.py` binds an existing Entry to focus, owned-popup and live session preferences. It is first qualified for WordPad's numeric field. Compare selected-text end carets as well as plain insertion points in both phases. `frame_damage_visible` conservatively avoids dynamic frame coverage allocation for interior-only GTK damage. Record setup-generated palette libraries when freezing performance candidates; see `reports/WORDPAD_CARET_PERFORMANCE_2026-12-20.md` for exact native states,engine profiles and remaining limits before reuse.


Menu ownership qualification: EntryCaret pauses its phase for a foreign GTK grab, rather than hiding it or polling. WordPad size-list dismissal consumes an owner-menubar click and returns focus to the document; the next click opens the menu. Keep peer clicks from reactivating the old owner. Actual root-cursor inheritance supports live static/animated schemes without a popup override. See reports/WORDPAD_MENU_FOCUS_2026-12-20.md;do not infer full menu/app acceptance from a field crop.

## Date/Time daylight availability and checkbox roles

`draw_unfocused_check_box` in control_panel/check_box.py is measured only for
Date/Time's363×16 control at96dpi. Its enabled/disabled base is integrated;focused
PATINVERT remains held and is not a Plus-name policy. Enabled checkbox ink uses
WindowText;disabled text uses ButtonShadow plus offset ButtonHilight,not GrayText.
Native capability data comes from setup's source-bound52-zone catalog. Disabling
a checkbox must preserve its preference and exclude its action from pointer/key/
Tab routing. Help must expose the reason. See
reports/DATETIME_DAYLIGHT_CONTROLS_2026-12-20.md for exact states and remaining work.

Checked and unchecked states both need complete dynamic repaint. Date/Time's
quarantined8×8 checked bitmap patch remained stock under custom colors until
both states were routed through the shared base renderer. A passing unchecked
state cannot accept the checked state. See
reports/DATETIME_DAYLIGHT_MNEMONIC_AND_CHECKED_THEME_2026-12-20.md for old/new guest
pixels and the separately retained full focused-border failures.

## Shortcut capability must survive a held paint

A paint-built mnemonic table is presentation metadata,not authoritative enabled
state. Test real key input while Gdk window updates are frozen and assert that
no draw occurred between a model/tab change and dispatch. Preserve both old
and fixed runs. Date/Time now resolves Alt+D from its live tab/zone:Date-group
focus and daylight toggling are different actions. Do not implement group focus
by opening the target dropdown. See
reports/DATETIME_LIVE_MNEMONIC_ROUTING_2026-12-20.md.

## Applied Date/Time labels

Use native_zone_configuration once for schema3 names and availability. Pending
zone edits must not replace applied clock zone. Cache full native label at open
and refresh after successful Apply. See DATETIME_APPLIED_ZONE_LABEL_2026-12-20
for remaining clock rollback gaps. Setup catalog generation reads source once
and publishes atomically to avoid modifying an inherited hardlink.

Time-zone Apply uses the applied local wall clock,not UTC preservation;validate
new-zone DST gaps before writes. timedated can reject a write while its previous
NTP service job completes. Retry only that explicit pre-write busy rejection,
bounded by time and attempts;permission and other failures must remain visible.
Use the same writer during rollback. Date-session preview/Cancel-after-Apply is
separate unfinished behavior. See DATETIME_TIMEZONE_CLOCK_EFFECTS_2026-12-20.

## Date/Time transaction domains and reentrant lists

Use DateTimeController.preview_date for calendar previews and edit_time for
pending frozen time fields. Apply must not reset the opening date snapshot;
commit is distinct from Apply. Cancel restores calendar date while preserving
applied time/zone. Failed Cancel must keep the sheet open and retryable. Original
workflow evidence is in DATETIME_DATE_TIME_TRANSACTIONS_2026-12-20;year and full
clock/keyboard parity are still unfinished.

A ComboPopup selection callback can close its list or destroy its owner to show
an error. Check finished after the callback before touching combo/entry objects.
Dismiss the owned list before presenting the error. Exercise both the failing
callback path and a live editable WordPad list with actual X11 focus.

## GTK accessory caption metrics

WordPad opts into shared CaptionMetrics via win95_caption_metrics_role. The
GTK caption height,paint and command targets share CaptionLayout;action_at uses
its command/system/drag rectangles. Other accessories retain their existing
geometry. Native scaled icon planes and Travel16x15 command glyph remain open;
do not treat the variable layout as complete caption acceptance. See
reports/WORDPAD_CAPTION_METRICS_2026-12-20.md for current input/pixel failures.

WordPad headings now use measured font-cell margins and ascent-based mnemonic
underlines. Keep the original GtkAccelLabel/input owner;prepare cell metrics on
appearance changes. Painter.menu_text accepts an explicit underline_y without
changing legacy consumers. The fresh13-preset band gate does not accept live
palette filtering or popup artwork. See WORDPAD_MENU_METRICS_2026-12-20.md.

LiveContext accepts origin=(device_x,device_y) for child-sized semantic masks.
Use explicit proven Painter operations and register their coverage in the
accessory per-frame collector. Ordinary drawing revokes eligibility;overlapping
independent layers need coordinated ordering. Current WordPad menu use is1:1
integer-device coordinates. Do not infer whole-app coverage from these masks.
See reports/WORDPAD_LIVE_PALETTE_2026-12-20.md for the RGB-twin regression,cost
measurements and remaining failures.

`shell.widgets.widget_painter(widget,cr,font,indexed_art=False)` collects bounded
known operations for an accessory-owned child at integer1:1 device translation.
Prepared indexed artwork opts into `indexed_art=True`: birth device colors can
remain nonstandard after returning to stock colors. Unknown pictures are never
qualified by that flag; only registered PreparedFrames masks survive. Use
`wordpad_colors.draw_toolbar_background` for the measured WordPad band roles,
excluding every disjoint child allocation from the parent's independent plane.
Do not paint a parent mask through child artwork or reuse it over later ordinary
overlays. Other transforms/owners retain the existing unqualified path. See
WORDPAD_TOOLBAR_PALETTE_2026-12-20.md for exact scope and measured added cost.

For narrow edges, `widget_painter(...,bounds=(x,y,w,h))` uses local integer
bounds for the eligibility mask and translates its device origin. It does not
change the native Cairo clip. Keep actual paint operations within their measured
ownership;never use a large mask to protect a thin border. WordPad's editor top
art includes a prepared fringe below its two image rows; preserve that qualified
extent. Its inner right edge changes from Face to ButtonLight at editor row5,
distinguished by the native Sports theme. The caption/menu spacer is an opt-in
Face operation;interior caret damage skips its mask. See
WORDPAD_EDITOR_PALETTE_2026-12-20.md for per-band evidence and remaining gaps.


### WordPad toolbar raised edge

Use `control_panel.wordpad_colors.draw_toolbar_button_border` for the measured
23×22 WordPad toolbar canvas. Its raised inner edge uses ButtonFace; the ordinary
command-button bevel uses ButtonLight. Contrast both roles during review: stock
colors hide this distinction, while Sports exposes it. Preserve the pressed
shared bevel and prepared disabled artwork. This consumer-specific evidence does
not establish Explorer or every toolbar style; see
`reports/WORDPAD_TOOLBAR_SOFT_EDGE_2026-12-20.md` for exact scope and remaining gates.


Desktop feature levels are compiled once through
`control_panel/desktop_enhancements.py`. Use `shell.enhancements.ie4` and `.plus`
for cached capability decisions and `shell.control_panel_entries()` for visible
CPL routes. Do not infer IE4 from an installed browser or Plus from asset files.
`window_profile` preserves each window's IE4 view choices while classic is active.
The Add/Remove-hosted options sheet uses existing checkbox/button and property
sheet behavior; it is a Win95LX extension, not an original Microsoft applet.

## Classic Explorer menu profile

Use `classic_explorer_menubar()` for the pre-Desktop Update headings. Resolve
the menu-role font before computing advances or hit targets; the icon/default
font is not a menu measurement. Prepared shell32 4.0.1111 stock evidence gives
label origins10,38,68,103 and a20px band beginning at windowY+22; glyph drawing
begins atY+25. Classic folder client content begins atY+44. IE4 keeps its own
layout. Use `explorer_chrome.pane_y(win)` in drawing,input,scrolling and drop
geometry. Do not remove a separator while keeping its surplus band height.
See reports/CLASSIC_EXPLORER_MENU_2026-12-26.md and the classic layout tests.

## Enforced reuse and GTK mapping

Query `python3 tools/check_control_reuse.py --lookup Gtk.Entry` or a Win95LX
name for forward/reverse lookup in `config/control-map.json`. The map explicitly
separates Cairo painters/models, GTK adapters, layouts and gaps. It catalogues all49 GTK symbols observed in current project code, including
explicit gaps; it is not a complete GTK API implementation or equivalence claim. New raw GTK construction is checked against
the baseline; unchanged legacy calls remain technical debt.

New GTK dialogs use `win95lx.apps.gtk_controls.SystemDialog`. Its constructor
attaches the shared semantic provider, including live colors and teardown, before
children appear. Standard GTK children inside this adapter are mapped separately
from Cairo TextEntry/CommandButton counterparts. Rooting a dialog does not prove
each control's native states, fonts, metrics or pixels. Scrollbars and menus keep
their explicit specialized adapters; do not assume the dialog provider accepts
them. Missing controls require a shared implementation and inventory entry before
consumer use. Exceptions belong to named shared implementation paths, not a
blanket per-app waiver.

`make check-control-reuse` checks worktree changes; the pre-commit hook checks
the staged index, so unstaged fixes cannot mask staged violations. Run
`make install-control-hooks` in each checkout to enable its local hook without
overwriting an existing hook configuration. Actual UI/theme regression gates are
independent. The hook cannot detect every manually drawn primitive or replace
review of a shared implementation.

## Full GTK/color review queue and exception comments

[GTK exception policy](GTK_THEME_EXCEPTIONS.md) defines the scoped
`win95lx-theme-allow[gtk]` and `[color]` comments. They need a specific “because,”
not an unexplained waiver. `make audit-gtk-themes` scans the full authored code
repository; existing undocumented sites keep the full audit failed. The commit
hook and `make check-gtk-theme-new` separately reject new undocumented production
sites or removal of a valid justification. Staged code, not unstaged repairs, is
authoritative. Test/development findings stay separate from runtime findings.
Shared controls remain the default; an exception comment is documentation for
review and never proves native pixels or correct application effects.

Role-painted child surfaces use `apps.gtk_controls.watch_system_appearance` to
request repaint on live changes and detach at widget destruction. Re-registering
the same callback is idempotent; it must not reset pending state. Shared name
entry uses TextPromptDialog with optional accept_label, including Notepad's
Find Next action. These helpers have scoped tests, not automatic native parity.

Use the owned GUI helper with private0700 XDG_RUNTIME_DIR and dbus-run-session,
not merely a temporary HOME. Its actual Xvfb-parent check recognizes the owned
bus wrapper ancestry. Record the resulting environment in acceptance evidence;
legacy fixtures that inherit session runtime/bus need independent requalification.

### Shared GTK console adapter

`apps.gtk_controls.SystemWindow` binds the same appearance/lifetime adapter as
`SystemDialog`. For a diagnostics-style GTK console, use `variant='console'`
on either host. It adds semantic surface classes (`system-bar`, `system-status`,
`system-head`, `system-section`, `system-actions`, `system-inset`) and shared
entry, selection, text-view, notebook, button and combo CSS from
`control_panel.gtk_theme_css`. Consumers own layout and their existing fonts;
they must not copy fixed RGB declarations into local layout CSS. The default
variant retains existing prompt styling. Providers/listeners detach on destroy.

This is a partial GTK adapter, not a complete native-control port. Event Viewer
has True Color theme/input evidence at two sizes; its 256-color final-frame
quantization still changes some role colors. A matching CSS computed style does
not accept framebuffer RGB. Do not exempt whole GTK widgets from palette
conversion or preserve pixels by RGB matching to hide this discrepancy. Native
font/geometry qualification, and scrollbar stipple fidelity, remain separate.
See `reports/EVENT_VIEWER_TEN_FIXES_2026-12-27.md` for scope and failures.

### Operation-owned GTK background gaps in 256-color mode

For a plain Entry or plain read-only TextView in a palette-filtered accessory,
`apps.gtk_background.bind_entry_background` / `bind_text_background` can paint
otherwise empty background gaps with the existing system-role Painter. This is
opt-in; CSS binding alone does not qualify GTK pixels. It is first integrated
with Event Viewer's search and General/Details fields. These helpers do not
accept every GTK control, all text glyphs or whole-app/native pixel parity.

The painter excludes ink/layout/caret rectangles, selected TextView lines and
visible child allocations. Icons, progress, hidden input, tagged/rich text,
embedded pictures/anchors and replaced buffers keep their conservative ordinary
path where ownership is unknown. Buffer content checks run on changes, not warm
painting. Destroying the view disconnects its buffer handler. Damage and device
origins bound each actual fill's coverage allocation; no RGB classification,
whole-widget exemption or disabled palette conversion is used. Other palette
modes and non-qualified transforms keep existing behavior.

Regression fixtures must force greater-than256 source colors before expecting
an ordinary RGB twin to quantize. A source frame with172 colors legitimately
skips conversion; that observation cannot establish mask leakage. Test both the
ordinary image and the role operation, and image insertion/removal across frames.
Record actual source color count and raw/converted/final samples when debugging.

For asynchronous inventory refreshes, distinguish request acknowledgement from
completion. Wireless uses a bounded worker wait for LastScan advancement before
publishing AP results, never an idle GTK scanner. Preserve row identity and row
focus across reordered results, keep prior data on timeout, and test retry and
closing while waiting. Cancelling the local wait does not undo an operation
already accepted by a service. A saved-profile refresh needs no radio scan.
See `reports/WIRELESS_REFRESH_2026-12-28.md` for the scope and real/synthetic gates.
