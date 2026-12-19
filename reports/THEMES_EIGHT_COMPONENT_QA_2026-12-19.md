# Themes eight-component guest QA — 19 December 2026

The combined192-source/2993-asset candidate `2a39249c2268c4be` is running in the visible development VM for acceptance testing. It includes measured Themes placement, V5 file navigation and Display title-ink corrections. A fresh pre-change checkpoint is verified. Themes remains incomplete: Display client artwork/command colors, generic wallpaper deviceRGB, remaining native states and per-program saver rendering still need acceptance.

## Actual effects and customization

At800×600, the real guest ran30 distinct GUI customization workflows as UID/EUID1001, with30 different exported preference payloads. Five original presets are combined with six masks. All eight providers are present; five cases select the screen-saver component. Each case checks selected effects, unselected preservation, Current Save As, Other reopening of the same definition, owned-file deletion, Cancel and applet reopening.

The seven other component assertions include real GDK palette-role swatches, eight mapped large/small icon surfaces, actual server cursor pixels/hotspot and GDK bindings, sound controller/backend/runtime mappings and WAV structure, original/effective wallpaper associations and image caches, and owned font/metric fields. Qualified wallpaper sampling remains separate from unqualified generic/current-palette native pixels. Audio playback and all visible desktop consumers are not proved by those checks.

The eighth assertion uses real Wine catalogue, prefix fingerprints/program bindings, actual screen-saver configuration, independent pending Display settings, actual idle preferences, natural XSS observations and distinct foreground/idle backends. Apply does not launch a presentation. These configuration/routing checks do not prove every original saver presentation or Settings program renders correctly.

The earlier isolated host runs passed30 workflows at EACH800×600/1280×720 over seven real providers. Missing Wine was recorded rather than simulated. Independent contrast tests detect a no-op for each selected component and stale icon surfaces; genuine already-matching targets are allowed. The old empty-match-map assertion incorrectly accepted five types of no-op and is preserved as a failed test-oracle draft. Thirty workflows repeated at two resolutions are not60 distinct scenarios. The instrumented larger-resolution real eight-provider guest rerun passed; see its durable exit proof below.

Evidence: `private/theme-consumer-integration-v20-20261219/{eight800-result,eight800-inputs,eight800-scenarios,eight800-capabilities,eight800-export}.json`; seven-provider runs `private/theme-file-details-20261219/root-strong30-v18-{800,1280}`; assertion/mutation packet `private/theme-selected-effects-audit-20261219/handoff.json`.

## Visible VM and persistence

Actual QMP keyboard/mouse input opened Themes through Run. Main placement is104,60; Save/Open are107,82 at800×600. Current was saved as an owned eight-component test definition without Apply. After a full session restart, Other reopened it. Delete No retained it, and Delete Yes returned to Current. The original user settings were not replaced with a preset. Run history may legitimately record the test launch. Final on-disk cleanup/readback confirms the owned definition is gone and all12 top-level preference hashes/modes are unchanged.

A separate non-admin guest owned-Xvfb run passes12 file workflows on the staged predecessor. The QA server is an isolated, hash-pinned existing Ubuntu Xvfb binary; libraries/help are verified and the system package database is unchanged. Target versions and the unsuccessful guest package lookup are retained. This setup work occurs outside applet handlers.

Private proof includes `guest-activation.json`, `before-checkpoint-verified.json`, `live-save-before.json`, `user-save-settled.png`, `user-other-after-relogin.png`, `user-reopened-settled.png`, `user-delete-{no,yes}.png`. The checkpoint `before-themes-v20-20261219` saved and verified in9.107seconds; this is not a controlled boot/UI performance comparison.

Source manifest SHA256 `7b6c9e206656d809ba0d2d108f4cf2748b51236b6f719e3c8532e69c18e49dc1`; asset manifest `4bcfc9012daa34b9b9623cf71749c082afb65ab615a5662fbffe744a3712e8ad`. V17's group-writable new helper was rejected before extraction; the preserved V18 successor normalizes it to0644. The publisher guard was not weakened.

## Native fidelity scope

The independent V5 file packet preserves27 Details,30 List/filename and8 previous default/Nature exact windows at each viewport. Its53 new states are reported individually:25 of45 file windows match with separately captured caret phases; one of eight owner states matches on the old branch. Directory data, cursor overlays and owner conditions remain raw discrepancies. The combined placement change is separate; no score or full-window claim is inferred from these counts.

The Display correction fixes the measured361×17 title-text/background span, not the whole caption/command strip. There are18 native Plus comparisons and six Classic default-inactive comparisons across the Linux viewports. Command artwork is preserved from the old frame; themed command/body colors remain a distinct migration. Classic/IE4/Plus are OSR2.5 configurations, with no RTM/OSR1 evidence inheritance.


## Final readback and execution-status discovery

Live VM cleanup is confirmed: the owned saved theme no longer exists and all12 top-level user preference files retain their original hashes/modes. The larger guest matrix produced30 completed cases/30 unique payloads, five real saver-selected cases and matching before/after inventories, with no traceback. Its outer host tool handle nevertheless returned143. The whole larger-resolution execution gate remains held until an instrumented successor run records the actual remote exit status; result files alone are not being substituted for that proof. See `eight1280-terminal-discrepancy.json` and `eight1280-export.json`.

Reviewed implementation and reusable eight-component/mutation QA tools are pushed to main in `ed18f02`. A clean source worktree is at `/home/dwilson/Documents/Windows95-worktrees/themes-reviewed-20261219`. The191 tracked source files exclude the generated native accelerator; the built runtime includes it. Newer HEAD file-operation receipt APIs are retained. Root's21 pre-existing modified/untracked source paths were preserved byte-for-byte, with backups/receipt under `private/source-main-forward-20261219`; no unrelated work was overwritten. A one-file successor will bring the running VM's older optional transfer API up to the promoted source.

Before/after stock regression regions also show0 Start-button differences but168 desktop-label pixels changed at wrapped lines. That is undergoing comparison with original label evidence rather than being called an unchanged or fully accepted desktop. The label receipt is `stock-regression-regions.json`.

## Durable larger-resolution rerun and desktop-label correction

A separate systemd-isolated non-admin run at1280×720 completed all30 distinct eight-provider scenarios and30 unique actual payloads. The wrapper recorded child returncode0 in an atomically written status file, and systemd independently reports Result=success, ExecMainStatus=0. Elapsed245.682seconds is a complete QA workload duration, not applet latency or a boot benchmark. All12 original user preference files remain unchanged. Evidence: `private/theme-consumer-integration-v20-20261219/durable1280-{status,result,inputs,scenarios,capabilities}.json` and `durable1280-service.txt`. The older unexplained143 execution remains preserved as a held attempt; its cause is not inferred from this successful rerun.

Independent default-font captures establish that the168 changed desktop pixels are correct shared-union centering. A separate preexisting70px width limit incorrectly wrapped a71px shortcut label. The desktop-only limit is corrected to71; folder defaults remain70. Eight fresh native label regions and32 retained native regions are exact across their recorded profiles/states. See `DESKTOP_LABELS_2026-12-19.md` for excluded/mislabeled captures and untested states. This source correction is prepared for deployment; the visible VM remains V20 until integrated guest checks pass.

Private V21 stages the desktop fix, control-owned common-dialog divider cursors/zero-width behavior and the retained newer transfer-receipt API:192 source files/2995 asset files. Its independent source/asset/archival audit and144 unit passes (one licensed-font test skipped) are recorded in `private/theme-consumer-integration-v21-independent-20261219`. All40 label regions are exact. Three copied preexisting local bytecode files are disclosed; they are absent from the source archive and staged guest. The candidate is not activated or accepted by these preparation checks.

## V21 visible guest follow-through

Release `f0cdf21567009707` is now active in the visible VM (192 source/2995 assets). Before activation, the isolated non-admin800×600 matrix completed30 distinct eight-provider scenarios/30 unique payloads, child exit0 and independent systemd success, in242.268seconds. Exact inventory readback passes after real QMP input; no runtime bytecode exists, all12 original top-level preference hashes/modes are unchanged and Cancel created no theme definition. Evidence: `private/theme-consumer-integration-v21-20261219/{durable800-status,durable800-result,durable800-inputs,guest-live-readback}.json`.

The actual visible Save Theme dialog entered Details, collapsed Name to zero through physical press/drag/release, reopened it by dragging the hidden-column grip and displayed the control-owned divider pointer. Escape closed the dialog; focus returned to Save As and Tab continued within Themes. Main Escape returned to the desktop. Captures and QMP sequences are `user-save-details.png`, `user-name-{collapsed,reopened}.png`, `user-after-dialog-escape.png`, `user-tab-after-dialog.png`, and `live-{collapse,reopen}-input.json` in the same packet. This is functional guest proof; whole file-dialog pixel discrepancies remain stated in `THEME_FILE_DIVIDER_2026-12-19.md`.

The pre-change checkpoint `before-themes-v21-20261219` verified in11.221seconds. The working checkpoint `themes-v21-validated-20261219` verified in2.781seconds, with the guest running. These are maintenance observations, not controlled performance comparisons. The larger native Display body/focus correction is still private and not included in this build. Full Themes and Control Panel parity remain incomplete.
