# Original default-theme icon associations — candidate

V35 remains active. This is an asset-preparation correction, not applet completion or a new delivered release.

## Confirmed cause and implementation

Original Plus95 DEFAULT.THM explicitly assigns COOL.DLL indices16,17,20,21 to My Computer,Network Neighborhood,empty and full Recycle Bin. The existing stage_theme_appearance producer replaced all four with an empty icon dictionary. Consequently named Windows Default previews had no icon rows/pictures, and Apply used generic shell defaults rather than the original theme's specified resources.

stage_theme_icons.stage_default now parses those original associations, retains zero-based extraction indices separately from PE group/resource IDs, selects original32/16px4bpp variants, and records DLL/definition/DIB identities. It prepares every role before publishing any PNG, so a missing late resource leaves no partial output. stage_theme_appearance retains these bindings in Windows Default instead of erasing them. Eight outputs are prepared; no runtime handler/package/service/architecture change. Three host setup-only repetitions produce identical output hashes; timings are preserved in private/theme-default-visuals-20261219/producer-performance.json. These are not guest UI latency or a measured speedup. Installer private inputs and incremental stage code closure are recorded.

58 targeted units pass, including six new default-asset tests and existing label/focus/icon/consumer/dependency checks. The new appearance-stage integration test fails against the previous producer with an empty icon dictionary (`private/theme-default-visuals-20261219/negative-producer.txt`).

## Original and guest evidence

The prepared PlusOSR2.5 IE4 reference was checkpointed,captured and restored with zero pixel change,equal media and running state. A newly built API probe selected Windows Default without Apply and captured all six Visuals rows at800×600×8,96dpi. The preview's actual GetWindowText/title says Preview Windows Default. The inherited probe's `theme=` line incorrectly reads combo item0 and says Current Windows settings; do not use that stale diagnostic as selection evidence. Correct that diagnostic before extending the probe. Executed probe bytes match the staged binary. Native packet: private/theme-default-visuals-20261219/native/.

DLL source SHA2567edea8f57a00b0c0ad60c1fa21ab22bb2b5c6def1d9a3054a67aa5819942114a. All four prepared32px icons composite exactly over the original gray Picture background:4regions/4096pixels,zero differences,no masks (`prepared/provenance.json`). The empty-bin association uses extraction index20,PE group21,image126; substituting generic shell32 art differs258pixels.16px art is prepared,not yet independently native-qualified. Other native depths/releases are not inherited.

An initial model-only fallback candidate was tested in the actual UID1001 isolated guest at800/1280.24 row/input cases passed,24 list regions matched,but only12 of16 picture regions matched; the empty bin failed258pixels per capture. It was not promoted. Root-cause inspection found the original DEFAULT.THM associations,so the fallback source/test were removed in favor of correcting preparation. Its frozen candidate,failed picture gate and evidence remain under private/theme-default-visuals-20261219/. This rejected candidate does not accept the new producer or Apply behavior.

## False clipping diagnosis and validation lesson

A full-screen image preview appeared to show clipped right-hand controls. Reopening,moving the window,owned-X11/truecolor isolation,the actual display and cloned preferences were investigated without production source changes. Decoded comparison proves the normal reopened window,moved window,isolated actual-display replay and offscreen render identical across all591×451pixels (266,541pixels): private/theme-main-clip-20261219/comparison-summary.json. No rendering fix is warranted; the visual interpretation was incorrect. The normal panel is intact. First crop and decode an apparent clipping defect before expanding a renderer investigation; a thumbnail is not a pixel measurement. No claim of native whole-window equality follows from this self-consistency check.

## Remaining acceptance

Qualify original16px variants,correct the probe's selected-theme diagnostic,bind native-visible filename casing/provenance,stage the complete candidate asset manifest and verify inherited records,rerun preview matrices and real Apply/Cancel/reset/persistence/custom-icon workflows. Compare native pictures and filenames/full windows at matching conditions before release. RTM/OSR1 remain not_tested; classic/IE4 without Plus lack this sheet. Broader Themes/body/app parity,functional-level switching and tooltip fidelity remain open; saver animation remains separately deferred.


V36 follow-up:both sizes/native names and full named-default Visuals windows are now qualified and delivered,with actual Apply/Cancel/reset/persistence at800/1280. See THEME_TEST_BUILD_V36_2026-12-19.md. Whole Themes and Current resource provenance remain incomplete.
