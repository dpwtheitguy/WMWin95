# Themes: measured Explorer band allocation

Themes remains incomplete. Screen saver preview remains deferred. This change supplies a measured IE4 layout consumer and keeps the live producer failure visible; it does not deliver a completed applet or activate a user VM release.

## Implementation

`src/win95lx/shell/explorer_layout.py` owns immutable realized caption/font/toolbar inputs and menu, toolbar, address, status, outer-view and interior rectangles. `computer_view.draw` consumes that layout, including toolbar hit heights and status bevel allocation. Its default preserves stock behavior. Variable metrics are supplied explicitly in the qualification harness; normal Shell/Theme Apply does not yet supply them.

The calculation uses control metrics rather than theme-name offsets. Native address-band headers follow a regular-weight version of the caption font in the tested cases. Address entry and toolbar fonts must be measured separately: Golden Era retains the small system icon font, whereas Nature changes it. Nature's Properties label wraps and the original toolbar button height grows40→55px. The layout consumes the measured button height; it does not assume every toolbar stays40px or stretch a screenshot to fit.

| Original state | Expected interior x,y,width,height | Candidate consumer |
| --- | --- | --- |
| IE4 stock | 106,185,500,315 | Exact bounds |
| Plus stock | 106,185,500,315 | Exact bounds |
| Plus Golden Era Fonts only | 106,185,500,315 | Exact bounds |
| Plus Golden Era Metrics only | 106,192,500,309 | Exact bounds |
| Plus Golden Era Fonts+Metrics | 106,193,500,308 | Exact bounds |
| Plus Nature Fonts+Metrics, held-out | 106,200,500,300 | Exact bounds |

The original HWND DefView bounds independently determine the expected interior, including its two-pixel edge. The checker executes the actual client renderer and observes Cairo clipping. Native-input mode passes6/6; it is expressly a consumer gate, not live Apply acceptance. Replacing variable toolbar height with the old46px band passes5/6 and fails Nature by15px at the upper edge and height. The ordinary live/default mode still passes2/4 and fails Golden Era Metrics-only and combined cases. It is intentionally held.

Classic has no IE4 ReBarWindow32 in the independently captured prepared reference, so this component is not applicable there. Its status control is19px versus20px in the IE4 baseline. Preserve a separate classic layout rather than inheriting IE4 geometry. All prepared profiles are configurations of OSR2.5; RTM, retail SP1 and OSR1 remain not_tested.

## Original evidence and diagnostic recovery

Seven new native runs completed: four Plus component/hold-out runs and read-only baselines for Classic, IE4 and Plus. Every accepted run restores its snapshot to zero differing pixels, equal media and running status. Packets are under `private/theme-explorer-band-detail-20261219/{fonts,metrics,both,nature,readonly}/`. The read-only authored probe rebuilds byte-identically to all three baseline binaries; `public-reproduction-guarded.json` records source and binary equality.

The first detailed probe sent a caller-owned pointer through an un-marshalled private rebar message and produced a real Explorer illegal-operation dialog. Its timeout screenshot and failed result are preserved in `metrics/plus-detail1/`; it is rejected, not a Windows or product defect. A subsequent rebuild was blocked by an existing build directory, and the shell incorrectly continued with a stale binary. That run was interrupted and rejected (`metrics/plus-detail2/`). Both restore0pixels/equal media/running. Fresh-build receipts now bind the actual compiled source and binary, and the public builder rejects the known unsafe pointer-query APIs before compilation. Four regression tests cover this guard.

Microsoft's [SendMessage documentation](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendmessage) describes the marshalling boundary. Its [RB_GETROWHEIGHT documentation](https://learn.microsoft.com/en-us/windows/win32/controls/rb-getrowheight) specifies a band index, not a row index. The probe's diagnostic `row_heights` samples the first row-count band indexes; it is not a complete independent row inventory and is not used by this layout gate. Modern documentation does not establish Win95 API availability; the native runs do.

The helpers request closing/reopening My Computer, but matching an enumerated title does not establish a uniquely new HWND. These results accept observed control bounds/fonts, not fresh-window lifecycle or persistence behavior. Pointer and keyboard acceptance for the migrated live window remains open.

## Validation and performance

- 349 selected unit tests pass:260 theme,63 Explorer (including nine new layout and four new probe-guard tests),11 icon stretch, four icon reference guards and11 caption tests.
- 22 existing named band raster/color regions remain exact with the frozen successor. This is stock/VGA calibration and its recorded Nature color-only regions, not the new full themed-window raster; the preserved [color implementation report](THEME_EXPLORER_BANDS_2026-12-19.md) has the earlier evidence.
- `make check-explorer-layout-consumer` passes6/6 geometry cases with explicit native metrics; the full check-ui target was not run.
- The deliberate fixed-toolbar counterexample fails1/6. Default/live geometry remains a documented2/4 failure.
- Prepared layout allocation costs a median1.63µs on this host over seven50,000-iteration samples. This is not click/frame/boot latency or a speedup claim.

Candidate packet: `private/theme-explorer-layout-delivery-20261219/`. Runtime source inventory contains197 files, canonical inventory SHA256 `78d4eba2db9fb55463b264f87d9905e204caa18fa0317088cd0a092d8e6cdcd7`;3025 unchanged asset files, canonical inventory SHA256 `a1ffb3a4e800ddc7072aefa2cf9297389e5d125b0b361abb0b3b00df8eb4566d`. These hashes cover path/mode/content inventories, not the differently formatted previous release manifests. Manifests and detailed results retain the distinctions. No new runtime dependency, service, architecture or installed private asset is introduced.

## Remaining integration

Prepare the live header/menu/icon font metrics and toolbar wrapping from the applied appearance. Two observed regular header faces currently lack qualified native records: MS Sans Serif−16 and Century Gothic−11; current fallbacks disagree with native cell heights (19vs20 and13vs16). Qualify those faces rather than hiding their error in padding.

Bind this producer and the full physical icon palette/profile source to the live Shell together with caption metrics. Migrate address header/entry drawing, toolbar text/wrapping and widths, menu hitboxes/popups, status content and namespace/wheel/drop geometry together. Current static artwork and default Shell caption sizing do not establish those behaviors. Then perform full native pixel comparisons, physical pointer/keyboard input, actual Apply/Cancel, failed Apply recovery, reopen and persistence at both guest sizes. The user test VM was not upgraded by this work.

## Font follow-up

The observed header records and ten additional candidate/customization requests are now qualified in the65-record atlas, with native whole-string/framebuffer and actual guest offscreen proofs. Live control ownership and layout binding remain open. See [font extension](THEME_EXPLORER_FONTS_2026-12-19.md).
