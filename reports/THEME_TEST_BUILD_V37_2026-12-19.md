# V37 — Current Themes resources and first modern-resolution pass

V37 `f0b8b042f95314a9` is active in the user's visible test VM. It corrects Current Windows settings resource labels and the filename viewport. Whole Desktop Themes,Plus optional-component lifecycle,DPI/fractional scaling and physical-machine support remain incomplete.

## Delivered behavior and native evidence

The Current preview recognizes complete,unambiguous original large/small icon pairs and retains their original resource name and independently measured display text. Actual PNG paths remain separate. External same-name files,mixed-size pairs and conflicting provenance are not assigned fabricated original names. The filename field now uses its full native290pixel viewport;the prior288pixel threshold dropped a leading glyph in13captured windows.

Native reference:original prepared English Plus95 4.40.310 on OSR2.5 with IE4 Desktop Update,800×600×8,96dpi,stock system colors/fonts,recorded Current after Icons-only Apply/close/reopen,selected row and list focus. RTM/retailSP1/OSR1 are not_tested. Non-Plus classic/IE4 do not supply this Plus sheet. Larger1280×720 checks are fixed-raster compatibility with the800native reference,not independently captured native1280evidence.

-156whole344×400Current windows pass exactly across13themes,six rows and two guest viewports:zero/21,465,600pixels,no masks. Public reproducible gate:dev/check_theme_current_visuals.py plus config/theme-current-visuals-reference.json and config/theme-current-resource-reference.json. It validates78native image pins,original source/readback bindings,complete candidate provenance,successful guest workflow and source/asset identities. Private result:qualified-current-gate3/report.json. An earlier draft lacked separate screenshot pins and was rejected;the final pixel profile preserves the original frames rather than replacing baselines. A stale V36source/art bundle is rejected before output (rejected-old-bundle-gate.txt).

-24named Windows Default whole-window regressions also pass:zero/3,302,400pixels. The135targeted units pass (unit-135.txt). This is180exact whole-window comparisons/24,768,000pixels;it does not accept other preview pages or all themes applied to other apps.

-Actual guest XTest workflows pass at800×600 and1280×720:26factory Icons-only Apply/Cancel-after-Apply/reopen flows,156row captures,filename readbacks and read-only edit/Close checks. Separate named-default workflows record17checks per size,covering Cancel before Apply,Apply,Cancel after Apply,custom reset,reopen and new-Shell16/32px persistence. These are not30distinct customization scenarios.

## Release and visible desktop

Source198files,inventory SHA256 `8c028a7ceadf4e0fbb4e61462945c77d9de73aaa0148a6f34593a0c201cb767e`. Assets3055files,inventory SHA256 `7f3560580e26d62c2d24c445c0d59e711f93eb179b87515bc185a0919b7b507c`. Relative to V36,one runtime source and two asset metadata files differ;no icon pixels or desktop icon assignments were replaced. Full inherited asset provenance validates on host and guest. The complete standalone asset installer remains a separate open gate.

Normal desktop proof uses Run → control themes.cpl → Windows Default → Pointers,Sounds,etc. → Visuals and actual USB selection. PID7114 runs UID1001 from the exact release;all31configuration entries match promotion. The settled full344×400normal window also matches the native default screenshot exactly. The user's unchanged True Color preference is same-RGB compatibility,not matched8bpp acceptance. The first frame had65cursor pixels in the measured region;it was retained as a mismatch,and a settled pointer-away capture—not a mask—passes (v37-live-settled-comparison.json).

Before/visible recovery checkpoints theme-v37-before-20261219 and theme-v37-visible-20261219 are verified. Both V36checkpoints remain. Approved cleanup deleted exactly12superseded V30–V35snapshots,retaining100other development snapshots and all original reference snapshot/media lists. Combined user cleanup initially left about120GiB free;do not attribute all of that to snapshot deletion.

## First modern-resolution compatibility pass

The actual V37guest switches successfully to every20MODERN_MODES target,plus800×600. Each framebuffer size is verified and an absolute USB pointer click opens Start;its fixed menu pixels match the implementation's800baseline at all21sizes. This includes1080p,1440p,3840×2160 and5120×1440. Original800×600mode is restored. Evidence:modern-resolutions-v37/report.json and21full framebuffer captures. This is actual guest mode/input and fixed-menu compatibility,not original-Windows pixel acceptance at modern sizes.

The driver supports --suite modern and optional existing-GdkPixbuf decoding of the measured PNG region. Two new cross-decoder/bounds tests pass alongside mode and fixture checks (16tests in resolution-capture-unit.txt);an18,000pixel real crop also matched the independent lossless decoder. No new runtime package/service/architecture was introduced.

The legacy driver omitted no-bytecode flags when importing a release module under guest maintenance credentials,and generated two.pyc files in the frozen release. The final identity guard caught this. Only those verified extras were preserved as forensic.bin copies and removed;all original source files were unchanged and full inventory equality restored. The driver now sets PYTHONDONTWRITEBYTECODE and -B. An actual repeat import/mode command confirms no bytecode and exact source (resolution-no-bytecode-proof.json). No product source or provenance digest was changed to conceal the extras.

## Remaining requirements

Do not call modern-display support complete from Start alone:Theme sheets and child dialogs across the20targets,DPI/fonts,fractional viewer input/zoom,other controls,and physical laptops/desktops remain. Complete Pointer/Sound preview animation/playback/error/lifetime/native-pixel checks,reconciliation of existing30customization evidence with the current build and uncovered UI cases,manual editing routes,alltheme effects in every reproduced app,and standalone setup. Actual Add/Remove Programs Plus install/remove gating remains unimplemented;the planning catalogue is not a runtime gate. Base Display,Mouse and Sounds settings must remain when Plus is removed.

Failed v5/v6fixtures exposed wineserver-k=1/empty-output for an already-stopped owned prefix. A real empty-prefix guest probe qualified that result;the development helper still requires successful-w and rejects other failures. Eight ownership/shutdown tests pass. V7completed both full matrices. No product screen-saver behavior was changed. An initial stage-script generator syntax error occurred before guest execution and was corrected before staging.
