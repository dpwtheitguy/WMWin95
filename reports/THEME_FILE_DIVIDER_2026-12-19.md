# Desktop Themes file dividers, 19 December 2026

## Scope and status

The Details header in Save Theme and Open can now collapse Name and Size to zero and reopen them by dragging. The ordinary divider and the reopen grip use distinct cursors. Both are independent of the user's horizontal sizing pointer choice. The hosted Linux tests passed the measured input and cursor checks. **Whole-dialog fidelity remains incomplete.** This candidate has no development guest acceptance.

The starting code clamped widths to 28 and 12 pixels. It displayed the regular system resize cursor at hotspot (16,16). In the first eleven native comparisons this matched the six arrow states and missed the five divider states by 100–101 pixels. The new implementation uses both measured hotspot (9,9) cursors, handles entry and departure from the header, and keeps resize feedback while the primary button is held outside the list. It preserves keyboard selection when Name is hidden and later restored. Double-clicking the reopen grip left both native columns collapsed. Double-clicking the ordinary grip still fits a column.

## Evidence

The original reference is the prepared US English Windows 95 OSR2.5 Plus configuration with IE4 Desktop Update, 800×600, 96 dpi, 8-bit color, COMDLG32 4.0.0.951 and COMCTL32 4.72.2106.4. Two new ordinary QMP input runs captured 88 and 39 frames. Each fresh checkpoint restored with zero differing pixels, the original media and a running VM. No guest helper, Apply or file save was needed. The earlier separate cursor-only restore discrepancy remains recorded in the predecessor evidence. Classic and IE4 offline DLL comparisons establish identical cursor resources only. UI behavior on other releases and profiles remains untested.

The capture driver kept requested moves and actual native hotspot positions separate. The reference cursor was identified from the original resource's opaque pixels. GTK root captures omit the server pointer, so each comparison places the real XFixes cursor over the real GDK capture at the reported position and hotspot. Every pixel in the 426×264 file window is compared. The checks preserve initial frames, real alternative caret phases and all differences.

At **both 800×600 and 1280×720**, the 191-file source tree without the optional palette helper and the 192-file assembly with the locally built helper gave the following results. The larger hosted viewport replays the same 800×600 reference geometry.

| Measured states | Exact cursor images and hotspots | Exact full windows at measured caret phases |
| --- | ---: | ---: |
| Ordinary hover, press, held and release | 20/20 | 20/20 |
| Name and Size collapse and reopen | 86/86 | 24/86 |
| Divider boundaries and incremental resizing | 38/38 | 14/38 |

The original eleven in-dialog comparisons are included in the first row. Nine more check the pointer outside the dialog. In the collapse sequence the reference retained fragments of previously visible text after scrolling and resizing. Those complete frames differ by 56–96 pixels. Incremental widths also differ in narrow labels, bevels and scrollbar ink by 24–211 pixels. The original 53-frame predecessor replay matched 36/45 file windows and 2/8 owner states. The nine file mismatches show Linux folder names, hierarchy and content.

The 192-file assembly also passed the earlier 27 Details, 30 List and eight default or Nature visual checks plus 14 physical resize, popup, focus and teardown groups per size. The original 304 selected unit tests include direct hit boundaries, hidden-column behavior, corrupted cursor inputs and cache recovery. A first regression launcher pointed at missing test scripts. The corrected launcher ran the intended suites. The source and guest remained unchanged during that correction.

## Setup and reproduction

The public setup stage reads the authorized local Windows 95 CAB member `private/cabsets/windows95/comctl32.dll`. The US-English resource pairs are GROUP_CURSOR 106 / CURSOR 4 and GROUP_CURSOR 107 / CURSOR 5. The stage verifies the DLL, both group and member records, geometry, hotspot, transparency constraints and final PNG files. It validates both conversions before publishing. Runtime falls back to the user's sizing pointer if a cursor is unavailable or untrusted. No new package, service or architecture is required. All Windows binaries, PNGs, manifests and screenshots stay private.

The isolated 13-stage factory generated 2,995 files, including a manifest of 2,994 payloads. The public two-file producer independently reproduced both cursor PNGs. The assembly retained the other 2,992 payloads and the factory-generated manifest. The public producer returns per-file provenance for the standard asset pipeline and has a separate digest from the isolated factory producer. Full public setup reconstruction from original media remains unverified.

Run the public checks from a checkout with the original private CAB member available. Tests requiring original media skip explicitly when it is absent.

```sh
PYTHONPATH=src:tools:tests /usr/bin/python3 -B -m unittest \
  test_theme_file_divider test_stage_header_cursor test_asset_bundle_inventory \
  test_asset_cache test_asset_prepare_paths test_dependency_manifest test_feature_ledger \
  test_cursors test_theme_apply_boundaries test_theme_preferences test_theme_appearance \
  test_theme_customization test_theme_icons test_theme_import test_theme_screensaver test_theme_sound_events test_icon_label_geometry
/usr/bin/python3 -B tools/feature_ledger.py --feature THEME-FILE-DIVIDERS --profile osr2_5-ie4-plus95
```

The private source receipts, raw frames and setup outcomes are indexed by `private/dialog-divider-public-20261219/receipt.json` and `private/theme-dialog-cursor-20261219/v6/verified.json`. The normalized 192-file source manifest is `047652014f6fba9553d9c3ef4afb45199c1c89eaedbdc72fa988f39d65d5c0f2`. Its three changes relative to the prior guest are the two file-dialog modules and the pre-existing main-branch file-operations change. This patch leaves file operations alone.

## Integration on the desktop label update

The separate integration on `a6bbe9a` preserves the newer 71-pixel desktop label capacity, the file-operations change and the durable 1280×720 guest QA results. All 315 selected unit tests passed, including the 11 desktop label cases. The new hosted build independently reproduced all 192 source entries and all 2,995 asset entries of the staged V21 inventory by name, digest and mode. V21's sorted source manifest has SHA-256 `f0cdf215670097079500ba3385a187e24b51e479ea411a5bf24c943a0b6f5c29`. An equivalent inventory serialized in insertion order has a different JSON digest. The V21 integration evidence is indexed by `private/dialog-divider-a6bbe9a-20261219/receipt.json`. Desktop Themes guest workflows and divider-specific guest acceptance remain separate checks.

The integrated V21 guest passes30 eight-provider Themes workflows at800×600 with durable exit0. Real visible QMP input collapses Name to zero, drags it open, closes the dialog with Escape and continues keyboard focus in Themes; all12 user preference files remain unchanged. `private/theme-consumer-integration-v21-20261219/guest-live-readback.json` and its raw captures retain that scoped proof. Working checkpoint `themes-v21-validated-20261219` is verified.

Next steps are to qualify adjacent hidden columns and measure the original invalidation behavior that leaves text behind at narrow widths. Other common-dialog consumers require independent reference checks before extending the behavior.
