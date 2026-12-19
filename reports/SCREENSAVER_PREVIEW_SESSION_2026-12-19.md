# Atomic preview parent ownership — 19 December 2026

The candidate `WineScreenSaverRuntime.launch(..., mode='preview', companion=parent)` now acquires the runtime-group lease **before** the parent starts. Parent and renderer retain one owner through normal completion, failed startup and failed cleanup. This is a tested backend increment; no Display monitor registration or new user VM release is claimed.

## Contract and implementation

A fresh internal controller exposes `process=None`, worker-only `start(env)->Win32 HWND`, and bounded/idempotent `stop()`. It must publish its process before raising after spawn so the runtime can clean it up. Explicit HWND and companion arguments cannot be combined; companions are preview-only. Win32 catalog handles are bounded to32 bits rather than silently accepting a value that the original32-bit SCR would truncate. Existing direct parent/fullscreen/configuration paths remain available.

The runtime validates prepared bytes before starting the parent. Parent receives an environment scoped to the same prefix as the renderer. The helper must still be alive when startup returns. Stop ends the renderer, stops/verifies the parent, shuts down the owned Wine server, then releases the lease. If any cleanup fails, the references/lease remain available for retry; another runtime cannot enter. A parent-only failed startup can be retried even though no renderer was created.

The QA host now flushes a temporary HWND file and renames it atomically to the ready path. The previous CreateFile/WriteFile path exposed a partially written file to an independent Python reader. This is a publication race found by code inspection, not a reproduced disk failure. The helper remains a fixed-name,20-second fixture; product IPC and initial hidden/no-activation behavior are still pending.

## Unit and actual-process evidence

22 new contracts use real prefix file locks with controlled child failures. They cover lease-before-start, shared environment, argument/handle validation, malformed/changed preparation, early parent exit, startup/spawn failure, stop/retry, silent stop that leaves a child alive, failed server cleanup, live-parent adoption, dead-renderer/live-parent ownership, environment mutation and close. The initial17 contracts exposed the missing API; they are capability failures, not17 existing user-facing bugs.186 selected tests pass:141 screensaver-prefixed tests (119 existing+22 new) plus45 saver-layer/theme-provider tests.

The exact candidate has193 source members and differs from active V27 in **only** screensaver_runtime.py. Manifest SHA256284672df42effb7e19be8a8f31abc560c35125f6b631dd7826b5d5442e47da02; runtime file SHA2568f69470d10578caa1314504d339df29b52100cbc0390312dea1ed6f2cd744987. Actual Wine Starfield/Nature run as UID1001 on owned Xvfb at800×600 and1280×720. Start/stop operations run on workers while the fixture pumps GTK; this is not a measured end-to-end latency claim.

Three workflows pass at each size (6 executed runs/3 distinct workflows):

- **Failure after real helper startup:** competing owners are blocked before parent and renderer start; injected startup error produces no renderer, helper exits0, and the lease can be reacquired.
- **Natural parent close:** real Starfield animates and follows the GTK target; native parent close ends both SCR/helper with0, then runtime cleanup releases the lease.
- **Failed Stop and retry:** runtime stops the Nature renderer with controlledSIGTERM (`-15`), then an injected parent-stop error leaves the real helper alive. A competing owner is still blocked. Retry closes the helper with0 and releases the lease. Controlled renderer termination is not called a natural exit.

Each positive case records live HWND/XID and actual socket parent, process IDs, lease probes, copy timings, exit codes and handback. Source/art inventories match before/after; all four owned V1/V2 service cgroups are absent after terminal completion. The final V2 packet has20 screenshots and durable `systemd-run --wait --pipe` exits0 at both sizes. Workload durations15.974/15.926seconds are not per-click latency. Copy maxima reach2.664ms in this workload; prior prototype timings are not inherited as a guarantee.

Native Nature remains exact0/17024 in each candidate's actual composed frame, without masks. The1280 Linux case uses the independently captured fixed800-native target; it does not create native720 evidence. Starfield changes78/61 target pixels,0 outside; Nature is static as in the settled original. Initial helper activation remains explicitly outside focus acceptance: GTK owner focus is assigned after embedding and remains stable afterward.

## Artifacts and remaining work

Private packet `private/saver-session-20261219/evidence.tar` SHA256e53d72d396f186558bcf1de4b41b38d46409486cc23a090c08752edb71a3d628 includes actual drivers, source manifests, helper, terminal records, captures and controlled failures. `analysis.json` and `nature-{800,1280}` contain the region checks. Source scope is in scope.json. The authored helper rebuild has SHA256cc349882c8f4855cba52afee4a48ecb298f5dd4c245e481cabf23659b2e99bc3. Runtime package requirements are unchanged; the manifest tracks the updated development artifact.

Normal visible V27 and all12 user preference hashes/modes remain unchanged; no runtime bytecode appears. No package, service or original licensed input is installed by this increment. The prior working VM checkpoint remains authoritative.

Next: implement the product parent controller with unique IPC, bounded cancellation and no initial popup/focus steal; connect it to Display's measured152×112 monitor; test direct owner destruction, rapid replacement, helper failure, fullscreen/Settings/idle handoff and normal compositor coexistence. Preserve all per-engine/palette/profile qualification gaps and remaining Settings workflows. Themes and Screen Saver remain incomplete.
