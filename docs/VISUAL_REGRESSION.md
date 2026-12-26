# Exact-pixel acceptance workflow

## Interruption of restoring reference captures

For a batch harness that promises to restore its original checkpoint, install
`dev/reference_capture_signals.RestorationSignals` before the first VM mutation.
Keep the existing checkpoint/media/framebuffer verification in `finally`;call
`guard.begin_restore()` first in that block. The guard routes TERM/INT through
unwinding and latches repeated interruptions while recovery runs. Close the
guard afterward to restore the caller's signal handlers. It does not implement
VM recovery or turn a prepared reference into feature acceptance.

Bound external media-copy commands as well as QMP observations. Keep a durable
checkpoint tag,owned-media path and before-state journal. SIGKILL,host failure
and a hung recovery call still require independent journal-based recovery.
If a capture exits without its restoration receipt,inspect the actual VM and
owned process/lease before taking further input;never restart solely because an
observation expired. Verify framebuffer equality,media identity and running
status after recovery. A restored checkpoint is not a completed capture.

The normal interactive `capture_control_panel.py` deliberately leaves its final
sheet visible;this guard does not silently change that workflow into rollback.
See WORDPAD_CAPTION_ICON_RESEARCH_2026-12-20.md for the real interruption,
manual recovery and controlled guarded-recovery evidence.

## Installed baseline and pointing-device identity

Before comparing an isolated input candidate with the user's guest, export the
complete installed source tree and run `tools/candidate_scope.py` with exact
allowed changes. Include added/removed files and native libraries, not only a
sample of Python modules. Preserve the receipt alongside the test source hashes.

For hover/drag/focus tests, record actual GDK device source types in the active
guest desktop using `dev/check_input_source.py`. The former QEMU Virtio Tablet
was TOUCHSCREEN while XTest was MOUSE, causing GTK to suppress hover despite
`gtk-touchscreen-mode=False`. The development launcher now uses USB absolute
mouse input. Its legacy-virtio option exists only to recover matching old VM
snapshots; create new checkpoints with the current hardware configuration.
Retest physical gestures after cold boot. Real touchscreen hardware remains a
separate valid input mode; never force it into mouse semantics globally.

## Native pixel checks

Seven acceptance screens and manual action sequences are in `config/acceptance.json`. Use original VM captures to judge Windows fidelity.

1. Boot the recorded reference disk, restore the same state, resolution, color depth, theme, locale and window positions. Record pointer position and whether the capture includes the cursor. Wait for disk activity and menu animation to settle. Use the same policy for the Linux capture.
2. In QEMU monitor, issue `screendump /absolute/private/path/capture.ppm`. This captures the guest framebuffer, excluding viewer decorations. Whether the pointer is present must be recorded; don't mix framebuffer and host viewer captures.
3. Convert without resizing: `python3 tools/ppm_to_png.py input.ppm output.png`. The converter accepts QEMU's P6, 8-bit format without comments. Other PNG sources must use RGB/RGBA 8-bit noninterlaced encoding; palette and other formats are rejected explicitly.
4. Prepare capture metadata with `iso_sha256`, `vm_version`, `guest_version`, `color_depth`, `capture_method`, `steps` and `pointer_position`. Include actual CPU, machine type, display driver, font settings and scaling as additional fields.
5. Seal the capture: `python3 tools/seal_reference.py capture.png clean-desktop --metadata capture.json`. Sealing copies into a new directory, stores a hash and marks files/directory read-only. These protect against accidental edits, not malicious owner/root access. Keep a separate offline read-only reference backup. Never update a baseline to make a failing implementation pass.
6. Create a comparison JSON (paths relative to its location):

```json
{
  "reference": "../private/screenshots/reference/clean-desktop/reference.png",
  "reference_sha256": "COPY_HASH_FROM_CAPTURE_JSON",
  "actual": "../private/screenshots/implementation/clean-desktop.png",
  "masks": []
}
```

7. Run `python3 tools/compare.py config/clean-desktop.json --output results/clean-desktop-run-001`.

Results contain the exact config, SHA-256 of both images, differing pixel count and percentage, masked/compared count, exclusive XYXY bounding box and magenta difference image. Equality compares decoded RGBA values, including alpha, with no tolerance. Different PNG encodings can represent equal pixels. Size mismatch is an error, never a resize. Exit codes: 0 exact match, 1 mismatch, 2 invalid inputs. Output directories must be new. Reference hash mismatch aborts before producing a result.

Masks are optional rectangles `{ "rect": [x,y,width,height], "reason": "specific dynamic content" }`. They require a reason, valid bounds and a nonempty comparison area. The tool reports excluded pixels. Review each mask; there is no percentage threshold that makes broad masks acceptable. Prefer fixing the clock/time and pointer state instead of masking. Do not mask text, borders, menu geometry or font defects. Only an actual zero-difference run may be described as pixel-equal for its particular screen/configuration.

## Current implementation smoke run

`dev/capture_shell.py` records seven deterministic input sequences against the real guest. `private/screenshots/implementation/run-004/` includes the corrected modular shell, full-size PNGs, source hashes and action histories. The seventh image is explicitly a development “Close Desktop” dialog, not the required authentic shutdown acceptance screen. These runs do not compare to an original reference and cannot pass pixel-accuracy acceptance. New reference captures must be sealed separately; never move these implementation images into the reference baseline.

## Menu-to-content boundary

Run `make check-menu-seams` after changing a built-in app's menu, frame, or content border. The target needs the GTK/Pycairo runtime, `xvfb-run`, and the staged private shell assets. It renders the actual app windows at 800×600 in a disposable X11 display and reports unexpected color rows around each menu's bottom edge.

The expected rows preserve Notepad's gray-and-black inset, WordPad's toolbar edge, Calculator's separator, and Minesweeper's raised board edge. Compare with an original capture before changing an expected boundary.

Run `make check-ui` for the accessory checks plus the rendered Explorer seam, Notepad File menu geometry, and native pixel-region checks for Start, the Background tab, centered wallpaper, and the task button frames. It runs at 800×600 and 1280×720. It also drags the Background scrollbar thumb and switches tasks. Use `dev/check_reference_ui.py --output <new-private-directory>` under the same Xvfb geometry to save implementation screenshots. See `docs/CONTROL_TOOLBOX.md` for reusable controls and the inventory.

## Compare a control at different window origins

Capture lossless guest framebuffers from each VM. Run these commands from the checkout with the guests showing the same state.

```sh
python3 tools/qmp.py --socket private/run/windows95.qmp capture private/screenshots/original-control.png
python3 tools/qmp.py --socket private/run/xubuntu.qmp capture private/screenshots/win95lx-control.png
```

Add a region to the comparison JSON. Use the independently measured top-left origins in the two captures and one shared width and height.

```json
"region": {
  "reference_rect": [66, 66, 404, 415],
  "actual_origin": [100, 65]
}
```

The report shows the exact changed-pixel count, bounding box, affected rows and columns, and the most common reference-to-actual color changes. Coordinates and any masks are relative to the compared region. The region run also writes `comparison.png` with the original crop, implementation crop, and magenta difference map at 1:1. Compare a neighboring row or column when testing seams. A narrow stripe can indicate an extra bevel or a displaced edge. A repeated color pair across a solid region can indicate an incorrect palette value.

Measure three things separately. Check native control pixels at 800×600. Repeat the same regions at a larger guest resolution to catch layout or font scaling. Then resize the host viewer and check the outer control bounds and click targets at native size and at a fractional zoom. Record the host zoom and framebuffer size. A guest pixel match and a viewer input match are separate results.

For every screenshot bug, capture the exact failing state, add a region check that includes the defective pixels, and add an input test when selection, focus, drag, or keyboard input changes that state. Re-run the new check against the old build when practical to prove it detects the defect. The Settings tab currently checks the native idle frame and Apply artwork, plus slider dragging, keyboard endpoints, confirmation, and rollback flow.

Display Settings now also checks the full open Color palette and Font size lists against the original. The interaction check applies Large Fonts, verifies mouse hit testing at 125%, checks the taskbar icon and preference persistence, and verifies Cancel. Color depth choices convert Win95LX wallpaper rendering while X11 remains at its configured depth. Advanced Properties reports guest information.

The Explorer regression uses temporary files for Edit menu commands, Cut, Copy, Paste, folder drag, and Close. Unit coverage verifies that moving into an occupied destination preserves both files and that copying a folder into itself fails without creating a partial folder.

## Common file dialogs

The file dialog check in `make check-ui` runs at both guest sizes. It compares Open and Save As caption, toolbar, list seam, and action rows to the original Notepad captures. It checks the full Untitled close prompt and the static regions of missing-file and overwrite prompts. It exercises directory navigation, filtered lists, extension handling, and both overwrite responses. Dynamic folder contents, the editable filename, and application-specific filters are tested separately from the original artwork.

Notepad Help is checked through the real menu and About action. The check verifies the popup width, row order, separator, hidden F1 accelerator text, dialog size, and native caption, default button, and frame pixels at both guest sizes. The content identifies Win95LX and uses the app's icon.

## Independent folder windows

`dev/check_folder_windows.py` runs through `make check-ui` at 800×600 and 1280×720. It opens separate Source, Target, and Nested windows over a disposable filesystem and drives the real pointer and keyboard handlers.

| Check | Required result |
| --- | --- |
| Switch and reopen | Each path retains its own selection and scroll position. An already open canonical folder regains focus. |
| Move and Ctrl-drag | Folder-to-folder and desktop-to-folder moves update both listings. Ctrl-drag preserves the original, including an already selected source. |
| Folder to desktop | The moved file appears on the desktop and disappears from the source listing. |
| Collision and cancellation | Occupied destinations preserve both files. Escape cancels a drag. |
| Open folder moved | An open child window follows its directory to its new path. |
| Icon placement | Positions persist under a key specific to the folder. Another folder's positions stay independent. |
| Window overlap | Covered windows cannot receive drops through the covering window. |
| Font scaling | At 120 dpi, real pointer coordinates still reach the intended source and destination. |
| Native regions | Compare the compact menu strip and a 32×32 folder icon at its measured origin against original VM captures. |

The large-icon grid is measured at 75×75 pixels, with its first icon image at (27,55) relative to the compact window. Captures `native-independent-folders.png` and `native-independent-folders-compact.png` record the original guest's two-folder state. These are regional comparisons. They do not establish equality for the entire Explorer screen or its other view modes.

For icon rearrangement, redraw the drag preview before delivering the button release. The desktop's moving folder sprite can appear under the pointer in the new hit map. Dragged items are excluded from folder drop targets. The regression verifies that rearranging a desktop folder or ending a short folder-icon drag over itself never calls the filesystem transfer operation. Re-enabling the previous target behavior makes this test fail by attempting to transfer `Desktop/Loose Folder` into itself.

## Complete My Computer profile

`make check-computer-view` checks the full File popup, not a single Close glyph. Exercise empty selection, a drive, Control Panel, and ordinary file/folder selections through their respective profiles. Verify disabled rows have no active hit target, Alt+F chooses the first enabled row, mnemonics only invoke enabled commands, a blank click clears selection, and shortcut creation preserves existing files. Compare pressed headings, full bands, status hints and adjacent edges. Keep device inventory and clock settings separate from drawing defects. See `reports/EXPLORER_PARITY_2026-11-25.md` for the original fifty-observation disposition and remaining functionality.

## Combo field clearing and text bounds

Do not compare only the glyph rectangle after fixing a field alignment defect.
Capture the complete HWND plus adjacent GroupBox padding independently from the
implementation. Check the left/top bevel, client fill, arrow and lower edge
together. A dropdown list has no Edit child: use measured selection text pixels
rather than applying an Edit control's EM_GETRECT offsets. Clip long labels to
the client field and verify that they leave the arrow and borders unchanged.

Sounds native scheme geometry is `(33,332,300,21)` with text origin `(37,336)`;
its editable Name combo uses different geometry. The regression is in
`dev/check_sounds.py`, including a long custom label. Native evidence and
implementation captures remain separate under private screenshots.

## Incremental private asset preparation

`python3 tools/prepare_assets.py` now uses a verified stage cache. Inputs include
source bytes and path inventory, local conversion-code dependencies, declared
font/palette/reference inputs, prior-stage outputs and runtime conditions.
Dependency declarations live in `config/asset-stage-dependencies.json`; update
them when a converter gains another input. Never infer visual acceptance from a
cache hit. Original reference captures remain independent and immutable.

Use `--force` to rebuild stages, or `--no-cache` to bypass cache reads/writes.
`--output` accepts only private build locations. `--report` writes a compact
hit/miss/timing JSON outside the bundle. Optional externally prepared WebView
metadata must be supplied consistently when comparing clean builds.

Cached stage artifacts retain relative output identities, content hashes and
permissions. Hits restore intermediate catalogs before later stages modify them.
Missing/tampered artifacts are restored from verified blobs; corrupt cache
entries rebuild. Failed or changing inputs never publish a valid cache entry;
the orchestrator aborts an unstable build. Build reports do not replace native
pixel, physical input, persistence or rollback checks.

`dev/check_asset_build_equivalence.py --output <new-private-directory>` compares
the pre-cache orchestration at its pinned commit with the same current converters,
a fresh cache build and an all-hit rebuild. It compares every generated path and
file SHA256, and requires all warm stages to hit. This is the refactor acceptance
check; intentionally adding stages/assets later requires an explicitly reviewed
baseline update rather than hiding new output differences.

Initial verified run:2622 files identical;19/19 warm hits; legacy45.48s,
cold67.26s, warm16.46s on the recorded host. The initial cache costs more;
unchanged rebuilds save conversion work. Evidence:
`private/asset-cache-equivalence-20261128-v2/report.json`.

Regression coverage includes source/code/font/palette/reference changes,
renamed/added/removed inputs, corrupt/missing blobs, path redirection, failed
builders, intermediate-catalog replay, profile switches on the same filename,
separate-stage allocation, swapped entry metadata and preserved JSON ordering.
The first comparison rejected two metadata-order differences; deterministic
sound ordering and cache result-order preservation corrected them before reuse
was accepted. Original artwork bytes were not changed by these fixes.

Use `make prepare-assets` for normal preparation with a per-run JSON receipt in
`private/asset-stage-cache/reports/`. These receipts retain stage hits/misses and
measured elapsed time for cumulative review. Run `make check-asset-cache` for the
fast cache/path regression subset. This does not replace final asset-equivalence
or Windows visual acceptance when conversion behavior changes.

The final source, including private-path/input-overlap guards, was rechecked:
all2622 files still match and all19 warm stages hit. That later run measured
89.48s cold and18.54s warm; timings vary with host load. Final source fingerprints
and scope are in `private/asset-cache-equivalence-20261128-v2/final-verification.json`.

## Add/Remove Programs source-capture validity

Run `make check-addremove-unit` and `make check-addremove-ui` in an isolated X11
session with staged private assets. The dynamic fixture uses original application
labels solely to compare the complete 367×443 sheet; these labels are not the
product's installed-program registry. Reference hashes and per-profile origins
are pinned in `config/addremove-dynamic-references.json`. Use `--large` with a
1280×1024 display for the separately captured larger-reference states. Full native
pixel equality in a fixture does not accept real package effects.

Inspect a native frame away from screen edges before reusing it as product art.
The December 10 audit found a 39-pixel blue caption-edge artifact in an older IE4
screen-edge capture. Reusing it in both the renderer and expected capture gave a
misleading exact match. A freshly reopened interior sheet and an independently
redrawn larger native window exposed it. Preserve rejected inputs; use the clean
original captures, with their actual window origins, rather than modifying an
expected screenshot or masking its edge. Record swapped mouse buttons as well:
the Plus reference's SM_SWAPBUTTON was 1, unlike classic and IE4.

`dev/check_addremove_transactions.py` drives pointer/keyboard events through XTest
and checks asynchronous service contracts with a fake backend. Its report states
zero real package changes. Real installation, removal, cancellation and reopening
must additionally run from the active nonadmin guest desktop through the installed
root service, with resolver logs, final package versions and screenshots retained.


## Input enumeration is not event delivery

After a VM/session restart, a GDK device named Mouse can still fail to deliver
real movement. Record QEMU's current pointer adapter as well as GDK source type,
and verify coordinate movement and press/release before diagnosing application
focus. The December18 USB input stall was recovered by selecting the existing
VMware absolute adapter; its cause is not accepted as fixed. A USB autosuspend
experiment had no effect and was reverted. Never compensate by adding fake
application hover or click events. See reports/EXPLORER_SYSTEM_MENU_2026-12-18.md.

## Verify the guest pointer before interpreting click results

A successful QMP `input-send-event` response and current absolute-device flag do
not prove guest delivery. After a session restart or unexpected click, send a
motion-only sample and read actual X11 pointer coordinates. Record the selected
QEMU device and GDK source classification. Do not count stale coordinates as an
application input defect or accept an unobserved click. Re-select an existing
working device only after a measured motion test; do not globally disable touch
or guess driver requirements. Keep failed transport attempts separate from the
accepted physical workflow and verify the resulting setting/file effect.

## Prove the implementation actually imported

A `--source` argument or matching applet hash does not establish the loaded
implementation. Some legacy `dev`/test helpers prepend the working checkout to
`sys.path`. Preload the intended candidate package before importing those helpers,
then assert every loaded `win95lx` module resolves inside that candidate. Record
those paths and a complete `tools/candidate_scope.py` inventory before and after
the run. Reject foreign imports and changed inventories; do not accept a screenshot
whose renderer came from the working tree under a candidate label. Keep a negative
check demonstrating that contaminated imports fail. Imported fixtures and staged
assets also need explicit identities. The P2 Computer check exposed this issue:
corrected candidate imports revealed a real90-pixel popup-backing defect that the
old fixture had hidden. Its old Computer receipts are unqualified.

Distinguish source content identity from installed permission normalization.
Record the full installed readback, including file modes. If setup normalizes
private source files from0664 to0644, say so; content equality does not mean raw
mode equality. Construct later installed baselines from that verified readback,
not from an unqualified assertion that the raw candidate's modes were identical.

Match the actual saved pointer scheme as well as pointer position. A3D pointer
and a basic arrow can produce valid but different full-menu screenshots. Retain
mismatched-condition failures, record the real XFixes cursor/hotspot and source
asset, and run a separately named aligned fixture. If temporarily changing a test
VM preference, preserve and verify the original bytes/ownership/mode and restore
it after the run. Never replace the reference or mask the cursor-edge discrepancy
to make an unaligned comparison pass.

## Live system-color painter gate

Run `make check-theme-colors` (also in `check-ui`) with the usual UI-capable
Python runtime. `dev/check_theme_colors.py --src PATH --output private/UNIQUE`
compares27 pinned Start up/down and disabled-Undo Edit regions across the
prepared classic, IE4 and Plus OSR2.5 configurations, including two distinct
25-role color signatures. Inputs are declared in `config/theme-color-reference.json`.
Changed inputs fail before rendering; preserve and requalify evidence explicitly.
This offline gate does not accept physical menu input, Theme Apply, fonts, DPI,
other releases or whole windows. Exact RGB regions use native PNG decoding and
no rescaling, masking, tolerance or replacement of expected files.

For candidate imports, use a fresh absent `PYTHONPYCACHEPREFIX` together with
`-B`/`PYTHONDONTWRITEBYTECODE`, propagated and asserted in child processes.
`-B` stops writes but can still read old adjacent `__pycache__` files. Preserve
old artifacts, isolate them from the new run and record full source hashes/modes
before and after. A `.py` module filename alone does not prove that its current
source supplied the executed code. The public theme-color gate enforces an
empty read prefix and source-content stability itself.


## Reviewed source-only delivery

Use `tools/release_archive.py --source <frozen-src> --manifest <reviewed-source-manifest.json> --output <new-private-archive.tar>` for a source-only release. This packages exactly the inventory, verifies hashes/modes and refuses overwrite. Never archive the tree recursively after running Python: caches can otherwise accompany a source manifest that intentionally excludes them. Run `python3 -B -m unittest discover -s tests -p test_release_archive.py` with a fresh absent bytecode-cache prefix. Retain guest-side exact-member verification; this builder does not replace it or the guest's visual/input gates.


Validate a schema2 bundled asset manifest with `python3 -B tools/check_asset_bundle.py --assets <frozen-assets> --inventory <external-assets-manifest.json>`. This checks complete member coverage, exact digests, the record count and owner bindings against the whole-tree inventory, including modes. Run `tests/test_asset_bundle_inventory.py` when changing that gate. This does not prove producer reproducibility or reference fidelity; rerun the setup producer and the affected applet checks independently. Incremental publication must run this gate on the full inherited tree too, including source-only releases that reuse all artwork. A correct external inventory can coexist with stale or absent internal provenance records. Missing members or stale bindings hold publication; update them only from independently qualified source/producer receipts, preserve the rejected packet and revalidate the exact guest artifact.


## Selected-component effect coverage

A successful Apply and a saved definition round trip do not prove every selected component changed its consumer. Require an explicit per-component effect oracle and assert that its covered-component set equals the selected set (including documented coupled effects). An empty or partial result map must fail rather than passing an empty assertion loop. Compare independently normalized expected settings with the active consumer, and inspect actual rendered/device behavior where applicable; preference files alone are insufficient.

For each component, use a contrast fixture and inject a no-op Apply to prove the oracle detects failure. A genuine already-matching target may correctly remain unchanged, so a blanket before/after inequality is also insufficient. Record file/CRUD workflow checks separately from effect acceptance, native pixels and real hardware behavior. Stop redundant long checks when review establishes an oracle gap, preserve their results and rerun the corrected gate.

## Durable guest-job status

A collected or nonexistent transient service can report default Result=success
and ExecMainStatus=0. These fields alone do not prove a job ran. Preserve the
actual tested-child return code atomically together with source/assets/input
receipts. Do not convert missing observation into success or restart a job only
because an observation timed out.

For an independent retained service receipt, launch the owned QA job with
RemainAfterExit=yes and capture Id, LoadState, ActiveState, SubState, MainPID,
Result, ExecMainCode, ExecMainStatus, ExecMainStartTimestamp and
ExecMainExitTimestamp. `tools/guest_qa_status.py` verifies loaded identity, a
terminal state, CLD_EXITED/zero status and real timestamps. An unavailable service
record means no independent service corroboration; a separately recorded tested
child exit remains its own evidence. After preserving receipts, stop only the
exact owned QA unit to clean up its cgroup. Never use a global Wine kill.

Palette/control checks must distinguish source RGB from native ownership. Use
separate native color vectors plus a held-out vector, preserve fixed artwork,
and bind any coordinate-role plane to source hashes. Existing-window pending
state, page-entry/CPL-creation snapshots and invalid-input retries are acceptance
states, not just render-cache implementation details. Open a fresh native target
applet for post-Apply readback rather than inspecting a stale nested window.

Partial theme tests need a contrasting applied baseline. Verify omitted fields reset while supplied fields remain, then test Cancel, reopen, actual provider effects and rollback after a post-provider write failure. Selected-component masks and all-components native observations are separate evidence. Omitted sounds must not be preserved merely because an older unit test encoded that assumption.

Before declaring missing/clipped pixels from an image preview, decode the preserved PNG and compare the exact region against the baseline. Identical file hashes or zero region differences falsify that visual interpretation; do not patch a renderer on preview appearance alone. Preserve the rejected interpretation and correction.

Before accepting QMP mouse input, record query-mice, button mapping and actual guest XQueryPointer coordinates. A device can report absolute/current while the guest pointer never moves; the first event after selection can also be missed. Use explicit `tools/qmp.py click --mouse-index INDEX` when appropriate, then independently observe delivery and its UI effect. Never infer target activation from a QMP acknowledgement or screenshot filename.

## Themes audio UI replay

Use `dev/check_theme_audio.py` with a frozen source/art pair and their parent manifests. The original assets and generated screenshots/recordings stay private. Invoke from an owned service so fatal GTK callback failures cannot leave test audio processes running:

```sh
systemd-run --user --wait --pipe --unit=win95lx-audio-qa-800 \
  --property=KillMode=control-group --property=RuntimeMaxSec=120 \
  python3 -B /absolute/repo/dev/check_theme_audio.py \
  --source /opt/win95lx/current/src --assets /opt/win95lx/current/assets \
  --size 800x600 --output /absolute/private/new-audio-800
```

Use a fresh unit/output for1280x720. The optional audio-qa installer profile lists requirements; current provided-tool use and incomplete package-source qualification are separate evidence. The checker validates actual service invocation, non-root identity, whole source/art inventories, private Xvfb/PipeWire endpoints and no bytecode writes. It exercises real players and native error dialogs, never mocked playback. Two owner-destroy cases are direct lifecycle tests and must not be counted as physical pointer flows. QMP/live USB input is a separate device gate.

For audio identity, preserve raw recordings and compare decoded source samples. Do not accept merely nonzero output. Include silence padding and wrong/silent recordings in oracle tests; periodic coarse-alignment peaks can produce false failures. Reanalyse unchanged captures when only the analysis helper changes. Connect/verify both recording channels before playback and record kernel peer PID/UID. Preserve controlled recorder/Stop exits separately from natural player completion. A private sink test does not establish speakers, normal session routing or native pixel parity.


Checkpoint captures and probe-state captures must use disjoint filenames (for example `checkpoint-before.png` and `state-before.png`). Reject an existing destination before every capture. A case-normalized state such as BEFORE can otherwise overwrite the restoration baseline; a successful save/load command does not repair that lost evidence. Preserve the failed packet and repeat with a fresh checkpoint.

`dev/check_explorer_band_colors.py --source <reviewed-src> --assets <prepared-assets> --output <fresh-private-dir>` renders22 pinned native band regions, verifies input hashes/source identity and records named pixel counts. `make check-explorer-band-colors EXPLORER_BAND_SOURCE=... EXPLORER_BAND_ASSETS=...` invokes it; it is also part of check-ui. Calibration and held-out Nature cases remain separate. The Plus whole-address stock icon is a documented unresolved exception, not hidden by claiming the cropped gates accept the entire window. Native and real GDK screenshots/input are both required. Build frozen source trees by manifest membership and use release_archive for publication; recursive copies can carry adjacent bytecode even when an inventory function ignores it. The default source/asset pair needs complete setup; a legacy no-index fallback does not accept themed bands.

### Caption/theme-size gate

Run `make check-window-caption` with a reviewed source/assets pair and original-reference root. The gate uses pinned native rectangles, so moving the renderer cannot move its expected crop. It checks24 named title/normal-command regions across prepared Classic, IE4 and Plus configurations. It does not accept full windows, caption icons, pressed commands, arbitrary title clipping or live variable-size chrome. `dev/window_caption_ui_case.py` supplies owned-X11 desktop launch, normal/maximized command-edge input and task restoration.

Record actual HWND bounds after requested resizing: a native minimum-track limit may change the requested height. Record NONCLIENTMETRICS, SM_CXSMICON/SM_CYSMICON and GetIconInfo dimensions independently; DrawIconEx can realize a different size from the HICON bitmap. Preserve source/build/binary identity for probes. Failed compilation must stop dependent capture commands; do not accept a capture of the previous binary under a new source hash.

### Icon-plane and complete caption regression

`make check-icon-stretch` uses sealed native framebuffer cells from Classic/IE4/Plus, black/white original-API plane patterns and full Golden Era active/inactive caption bands. Override ICON_STRETCH_SOURCE, ICON_STRETCH_ASSETS and ICON_STRETCH_REFERENCE_ROOT for a reviewed frozen pair. Its expected native rectangles are independent of renderer placement. Source/destination depth,96dpi/1033, bitmap and GDI/User versions are checked. Missing plane cases or region counts fail the gate.

`dev/build_icon_stretch_probe.py --output NEW_PRIVATE_DIR --tool-root CHECKOUT_WITH_CROSS_TOOLS` rebuilds the authored API-only native probe; it never starts a VM. Its binary is byte-identical to all three prepared grid captures. VM execution still needs checkpoint/media/framebuffer restoration. `dev/icon_caption_ui_case.py` is the owned-GTK focus/paint payload; it reads verified planes/palettes before drawing, then exercises the actual caption renderer and palette filter on FocusIn/FocusOut/reentry. It does not prove Explorer client layout or larger command dispatch.

Do not substitute an offscreen GetDIBits conversion for visible pixels: four extra palette backgrounds produced black diagnostic-DIB fringe pixels while the real framebuffer used the current palette’s colors. Preserve this failed oracle and compare QMP/GDK final output. The independently mutated mask-row map fails65/158 regions, preventing a seemingly harmless unification of color and mask sampling.


### Native Explorer allocation and probe transport

`make check-explorer-layout-consumer` uses explicit native control metrics and observes the actual renderer's clip against independently pinned DefView bounds. Override EXPLORER_LAYOUT_SOURCE, EXPLORER_LAYOUT_ASSETS and EXPLORER_LAYOUT_REFERENCE_ROOT for a frozen pair. The ordinary checker without `--realized-native` remains the live/default failure gate. Do not report an injected-metric consumer pass as actual Themes Apply or complete window pixels. The Nature hold-out detects a fixed toolbar-height regression.

`dev/build_explorer_band_probe.py` builds the authored read-only metric probe without starting a VM. WM_USER/private control messages do not automatically marshal caller pointers into foreign Explorer. Never send local RECT/REBARBANDINFO pointers through those messages. Use documented scalar queries and normal font APIs; the builder guards known unsafe queries. Compilation must succeed into a fresh directory and receipts must bind the actual compiled source/binary before VM execution. Preserve failed/aborted attempts and finally restore their snapshots. See the Themes band report for the rejected illegal-operation capture and stale-binary attempt; neither is acceptance.


### Control font extension gate

`make check-explorer-control-fonts` exercises the real reader/painter against42 independently captured native font regions; override EXPLORER_FONT_SOURCE, EXPLORER_FONT_ASSETS and EXPLORER_FONT_REFERENCE_ROOT. The old atlas fails38regions. Native vector qualification additionally requires448 complete-string masks, printable-ASCII coverage, consistent GCP steps across strings and both DIB contexts, exact physical8-bit framebuffer regions and verified snapshot restoration. Never replace a failed fixed advance with a label-specific crop or offset. Public probe/stager commands and separate profile, mode-normalization and guest scope limits are in reports/THEME_EXPLORER_FONTS_2026-12-19.md.


## Complete Explorer font ownership matrix

`make check-explorer-font-ownership` replays26 sealed existing/reopened states from the Plus OSR2.5 IE4 reference, verifies130 font identities/cells/Address extents and26 English toolbar plans, and retains the failing next-layout diagnostic. Wrong pre-Apply selection, missing profiles/owners, hidden Favorites toolbars, ambiguous visible owners, changed capture hashes and incomplete restoration must fail. A later changed CPL label must not silently rename an Apply action. The missing italic asset negative and constant-width Sports negative remain under private/theme-explorer-font-ownership-20261219. Original glyphs require the whole-string/framebuffer gates; matching extents alone is insufficient.

For additive font catalogs, preserve old rows/files and explicitly qualify the new catalog before extending a gate input pin. The caption gate now accepts the independently qualified53/65/66 catalogs while retaining unchanged native pixel regions. The legacy font stager reproduces the exact65-record result after its one-request extension was added.

## Host capacity before allocating guest test data

A December19 Current Visuals run was interrupted by a full host filesystem;
QMP confirmed `io-error` and virtio `nospace`. A successful SSH connection or an
available guest filesystem does not establish host capacity. Before starting an
owned guest matrix, check the host filesystem containing its writable disk:

```sh
python3 dev/check_vm_storage.py private/vm/xubuntu.qcow2 --required-free-mib 2048
```

Exit1 holds the allocating operation. The check is read-only and uses available
unprivileged blocks,excluding root-reserved space. It does not reserve capacity;
recheck after unexpected growth or I/O failure. Choose a larger requirement for
snapshots,including the guest RAM state and expected disk growth;the2GiB example
does not qualify a4GiB RAM checkpoint. Do not put this gate in read-only status,
evidence export or recovery commands that may be needed when space is low.
Preserve partial evidence and inspect the original process handle before retrying.
Do not delete VM snapshots or reference assets as an automatic response.

### Current Themes resource windows

Use dev/check_theme_current_visuals.py with the frozen source/assets directory,
actual v7guest evidence,reference root and a new private output. Its two profiles
bind original resource readbacks/source files and78original whole-window image
hashes separately. It checks156Current windows after13Icons-only Apply/reopen
flows at800×600 and1280×720;the larger viewport is compatibility with the native
800reference. The separate dev/check_theme_default_visuals.py gate protects the
named default's24states. A changed/stale source or art inventory must fail before
comparison output. See reports/THEME_TEST_BUILD_V37_2026-12-19.md.

For the first20modern-target driver/input pass,use:

```sh
/usr/bin/python3 -B dev/check_guest_resolutions.py --suite modern --decoder pixbuf --output private/new-resolution-run
```

This controls the visible development VM and restores its original mode. It
requires the development GTK/GdkPixbuf namespace and2GiB host capacity;the driver
checks capacity before VM input. It verifies framebuffer sizes and an absolute
pointer opening Start,then compares fixed menu pixels to the implementation's
800reference. It does not accept original Windows pixels at modern sizes,other
applet windows,DPI/fractional zoom or physical monitors. Worktree runs can pass
--project-root pointing at the actual private VM workspace. All guest-side
maintenance Python imports must disable bytecode to preserve frozen releases.

## Modal-opening input ownership

An in-process test must release the opening key chord before pumping GTK into a modal run loop, unless held-input behavior is the explicit test. Queue key releases before dispatch, query actual X11 modifier state, and assert typed entry text before testing cancellation. Otherwise nested modal loops can leave Alt/Control held and produce false focus or typing failures. Preserve rejected actor evidence separately. See reports/THEME_DIALOG_CLOSE_2026-12-19.md.

A fresh X11 session can legitimately report None or PointerRoot keyboard focus. Record that focus kind explicitly instead of treating its sentinel as a drawable window ID or a product crash. Required modal-owner assertions must still match an actual window title/XID. Park the VM pointer outside future dialog bounds before opening capture states; pointer-away readback after opening alone does not disprove a stale cursor-shaped framebuffer artifact. Preserve and diagnose such differences without masks.


Reviewed guest scripts must have a unique remote path for each invocation. `dev/guest_admin.py --project-root <checkout-with-private-inputs> <reviewed-script>` now stages a UUID-named, owner-readable payload and removes only that invocation's file on exit. Replacing one fixed script while another shell reads it can mix tests and produce a misleading shell syntax error. Preserve the failed harness receipt separately from app failures. When deriving a capture recipe, substitute named paths/parameters rather than globally replacing digits: digest strings are immutable inputs, and a hash guard failure must stop before GUI interaction.

## Focus and monochrome-pattern preflight

For focus/XOR work,record native drawing-operation samples and the exact color-
application/activation history. A stored monochrome bitmap and its on-screen
pattern brush can disagree even when fonts,GetSysColor values and device-palette
bytes match. Qualify the actual state instead of deriving dotted/solid behavior
from a Plus or shell-generation label. Keep failed complete-border comparisons.
See reports/NATIVE_FOCUS_PATTERN_REALIZATION_2026-12-20.md for the measured cases,
including the initial solid and later dotted states of the same Plus reference.
A rejected constructed display-mode request is not proof of missing hardware;
first enumerate native DEVMODE records and record the exact return code.

## Capture context and first-paint readiness

Use dev/gui_capture_context.py outside painting to collect GDK origin/bounds,
GTK position,actual X11 focus,root depth,DPI/scale,locale,system-role requests and
display preferences. Bind the PNG digest and source/asset/helper identities.
This records conditions;it does not prove first paint,actual font resolution or
native equivalence. Resolve per-control font/art identities separately.

A newly visible/mapped modal may still show underlying root pixels. Wait for a
confirmed draw and settled frame before root readback;then assert its actual
GDK bounds and focus. Do not dismiss it immediately upon first visibility. Keep
premature images invalid and recapture. Run52/54 of the Date/Time transaction
report documents the failing/fixed example. Preflight the context schema and a
small painted state before a long matrix. Put new peer-consumer checks first;
checkpoint detailed partial results so a later fixture failure does not erase
finished evidence. GTK grab_focus alone is not X11 input focus.


## Generated native probe asset bytes

Avoid global textual replacements after embedding binary resources in C source.
A geometry edit can silently change a palette while retaining its byte count.
For the narrow decimal array format, run `tools/check_embedded_bytes.py --source
PROBE.c --payload NAME=INDEPENDENT_RESOURCE` before compiling. Pin the original
resource and conversion inputs separately, compile the exact checked source,
and bind source/binary identities in the capture receipt. Expectations derived
from the generated array itself do not establish identity. This guard is not a
C parser or a native visual gate; reject affected captures and preserve them.


For8-bit native icon-plane diagnosis, exported GetDIBits RGB is not automatically
screenRGB: apply the separately qualified reference DAC conversion before an
opaque-pixel comparison. GetBitmapBits device indices plus all256 physical
palette entries are needed to test SRCAND/SRCINVERT fringes. The bounded
`tools/native_bitmap_probe.py` reads the private probe packet, not arbitrary BMPs;
keep the original masks, orientation controls, unique background-index check,
packet/source/framebuffer identities and full restoration receipts. A successful
native reconstruction does not establish the Linux creation/resizing algorithm.


When probing mutable native resource APIs, record actual pre/post argument bytes
and verify them against independently pinned inputs. Use
`check_runtime_payload` from `tools/check_embedded_bytes.py` for canonical hex;
equal corrupted traces are not independent expectations. Decode palette labels
from actual BGR entries, and distinguish carrier-window lifetime from newly
created probe assets. Constant-color endpoints do not uniquely identify a
prequantization curve. Keep expected state lists/counts explicit for split runs;
a count-rejected or interrupted packet is not a completed larger matrix.


An owned systemd job's exit0 does not prove its application scenario completed:
a deliberate stop may also return0. Require the scenario result, expected case
count, read-back effects and required captures. Check an app's real dirty-state
model when preparing unmodified-document fixtures; clearing GTK's modified flag
is insufficient when the app compares document snapshots. Fixture baseline
setup does not establish real Save/persistence behavior.


## Snapshot retention

Follow `docs/VM_SNAPSHOT_RETENTION.md`: at most three persistent checkpoints per
VM, with Git/build manifests recording software milestones. A run's temporary
checkpoint is needed until recovery is independently verified, then should be
removed and logged rather than accumulating saved RAM. Preserve failed recovery
checkpoints, native screenshots/metadata and private media separately. Explicit
user-authorized pruning is documented in the retention report; disk pressure
alone does not authorize deletion.
