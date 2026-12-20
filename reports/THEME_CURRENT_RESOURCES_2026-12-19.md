# Current Windows settings — resource provenance and native icon variants

Status: incomplete candidate; V36 remains the user test build. No new runtime release or user-VM input in this increment.

## Native evidence

The prepared original Plus95 4.40.310, OSR2.5 with IE4 Desktop Update was measured at800×600×8,English,96dpi. An Icons-only Apply followed by close/reopen yields Current Windows settings. Thirteen factory themes were exercised,with six Visuals rows each:78 native screenshots/readbacks and52 icon resource bindings. Applied icon source files copied from that VM match the original private CAB inputs. System color readback remained unchanged by Icons-only Apply. See private/theme-current-resources-20261219/native-batch-verification.json, native-batch2/ and config/theme-current-resource-reference.json (209 pinned inputs).

Native display text is distinct from a resource path. Some standalone .ico names hide the extension; names ending in ,0 retain it. Leonardo's computer/network resources demonstrate this distinction. The candidate keeps the actual installed PNG path, original logical resource name and native displayed text separately. A complete, unambiguous installed large/small pair establishes origin,including resources assigned to another desktop role. External same-name files,mixed pairs and ambiguous metadata keep their actual filenames. No resource extraction occurs during painting.

## Independent Win32 icon check

A separate original-VM ExtractIconEx/DrawIconEx probe rendered all13 themes,four icons,two sizes and three backgrounds:312 regions,199,680 compared pixels,zero differences against the original4bpp prepared PNGs. Logs record actual16/32px handles,800×600×8,96dpi and Shell Icon BPP registry value16. This registry value is bits-per-pixel metadata;it must not be described as16colors. The measurement does not establish desktop resource selection or other display depths.

Evidence: private/theme-current-resources-20261219/native-icon-api-verification.json, native-icon-api/, icon-api-probe/, icon-api-build-receipt.json and verify-icon-api.py. The report pins source,binary,image,logs,screenshots and assets. Original VM restoration reports zero framebuffer differences,equal attached media and running state.

## Defect discovery and rejected interpretation

A diagnostic that directly compared the factory32px PNG found24 mismatches among the six high-color themes. Replacing those diagnostic pictures with the existing4bpp variants yielded exact equality. Inspection of the actual ThemePreviews.refresh method then showed that V36 already selects these4bpp variants for256-color previews,while preserving the applied desktop resource and its backing path. The factory-file diagnostic is not evidence of a runtime preview defect. No global change to desktop icon preparation or palette policy was made.

Seven new regressions execute the actual refresh method and cover qualified palette selection,backing-resource/display preservation,other palette modes,external custom files,missing fallback files,already-basic resources and cached stock artwork. A negative mutation disabling variant selection produces exactly one expected failing regression and no errors. This detects a real removal of the behavior rather than requiring a product change where none is warranted. Unit checks for other palette modes preserve existing behavior;they do not establish native pixel parity for those modes.

Current-name implementation/producer adds21 tests;the focused combined suite passes98 tests. Six negative Current-name checks fail against the frozen V36 source. Evidence: private/theme-current-resources-20261219/unit-98.txt, negative-current-model-v36.txt and negative-variant-selection.txt.

Earlier native attempts are preserved as rejected:an oversized probe stack failed linkage;another attempted copying an extension-hidden display name as a file and stopped at Leonardo. Only native-batch2,with separate source_file metadata and complete SCN/FS exports,is accepted as the13-theme batch. ICO ExtractIconEx returns1 here while DLL extraction returns2;valid handles and actual dimensions are checked independently. This return-count difference is not a product defect.

## Remaining acceptance work

The candidate Current-name resolver and preparation tool are not delivered. Run the complete actual-guest Apply/Cancel/reopen matrix and exact full-window Current comparisons with identified source/assets at800×600 and1280×720;the larger mode is fixed-raster compatibility unless independently captured natively. Repeat named-default and inherited provenance gates before release. Qualify performance separately from setup and test-fixture time.

Cached stock icons without explicit assignments,resources from older release directories and arbitrary imported resources need further origin handling. Full pointer/sound pages,other app theme inheritance,30 distinct valid customization scenarios and complete standalone setup remain open. Classic/IE4 profiles without Plus do not have this sheet;RTM/retailSP1/OSR1 remain not_tested. No release acceptance is inherited from OSR2.5. Whole Themes and Control Panel parity remain incomplete.
