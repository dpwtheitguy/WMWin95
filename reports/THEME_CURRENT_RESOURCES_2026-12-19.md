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

## Guest candidate and storage interruption

The complete frozen candidate has198 source files and3055 asset files. Source inventory SHA256 is17148be700c3dc57b32f2544ae2ff0f0b1021720fea035d97583894f09f54164;asset inventory SHA256 is7f3560580e26d62c2d24c445c0d59e711f93eb179b87515bc185a0919b7b507c. Only theme_previews.py and two asset metadata files differ from V36. Full inherited asset provenance validates. Setup-only Current-name staging measured6.08ms on this host;not a runtime latency claim. See private/theme-current-resources-20261219/candidate/.

Actual guest validation is held,not passed. Two early fixtures failed before full validation:direct assignment to frozen DisplayPreferences,and reuse of a parent window after Cancel. The corrected QA3 fixture uses immutable replacement in its isolated home and reopens the parent each scene. The first corrected run saved12 screenshots before the development VM stopped;the host disk was exhausted. Restarting the existing disk restored V36 and unchanged user preferences. A second corrected run reached the Windows95 theme but was interrupted after QMP independently reported `status=io-error`,virtio disk `io-status=nospace`. No completed result exists at either size;no release promotion occurred. The independently verified312 native icon comparisons and98 units do not accept this incomplete guest run.

Test-source variants and partial logs/screenshots are retained. Redundant host transport archives were removed only after verifying their preserved extracted files;receipts are private/theme-current-resources-20261219/redundant-transport-cleanup{,2}.json. Two rejected current-fixture transport archives and the reproducible final transport were also removed;candidate and QA source remain. VM disks,native evidence and all VM snapshots were retained. After freeing duplicate transports,the VM resumed from the I/O pause. The owned QA parent was interrupted;subsequent process inspection found no runner-current or owned Xvfb processes. A shutdown check reported a Wine fixture cleanup error;that interrupted run remains rejected.

A read-only storage proposal records112 development-disk snapshots. The12 superseded V30–V35 before/visible snapshots contain43,929,501,167 bytes of VM-state records (actual reclaimed disk space may differ). V36 before/visible checkpoints and all original references are outside the proposed list. No snapshots have been deleted. See private/theme-current-resources-20261219/storage-cleanup-proposal.json. Further full guest testing requires adequate free space;do not repeatedly restart a test into a nospace pause.
