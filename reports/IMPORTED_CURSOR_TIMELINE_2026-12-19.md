# Imported cursor decoding and performance preparation

V38 remains active. This increment adds a preparation-only CursorTimeline to assets/cursors.py;no applet or desktop caller uses it yet. Imported ANI loading is still incomplete and the fix is not released.

## Reproduced gap

Themes imports accept CUR/ANI assignments,but ThemePreviews.refresh and Shell.apply_mouse_preferences route overrides through GdkPixbuf. On the host diagnostic28of39original Plus ANI files fail to load;the11that load provide a static Pixbuf. Shell.cursor_for also reads CUR-specific hotspot offsets from RIFF headers,producing invalid20047,18764coordinates for these files. The existing decoder parses all39original files,391source frames and428sequence steps. Named schemes use a separate staged-frame path. These diagnostic facts do not by themselves establish every native preview behavior.

## Prepared timeline and performance gate

CursorTimeline.from_bytes decodes once and prepares cumulative boundaries;frame_at selects a cached frame by binary search without file access or decoding. Static CUR and single-frame repeated ANI report animated=False;the helper starts no timer. Source dimensions,hotspots and inversion metadata are preserved.11cursor unit tests pass,including unequal durations/repeated sequence/wrap boundaries,warm no-I/O/no-decode guards,static detection,metadata and malformed input. Broader cursor/mouse discovery ran33tests with3environment/private-asset skips;no new GUI acceptance inferred.

Actual UID1001 guest microbenchmark covers all39original files:seven batches of10000warm lookups per file. Median across file medians is0.0806019microseconds for prepared lookup versus0.3831536microseconds for the existing named-library lookup on the same timelines. Largest median read/decode/prepare is5.690937milliseconds. Maximum batch-average prepared lookup is0.1175371microseconds;that is not a worst individual-frame latency. Filesystem caches were not flushed. Warm reads/decodes are guarded at zero. Source/original inventories match before/after;only assets/cursors.py differs from the exact V38source baseline. Candidate remains isolated and does not change the browser/test desktop.

This does NOT accept GTK cursor creation/transport,frame paint,idle CPU,memory budget,timer cadence or teardown. Those real integration costs must be measured against V38 before release. No zero-performance-hit claim is made. No new runtime packages are required;new imports are Python standard library.

## Independent original API evidence

A Win95-native executable loads all39original ANI files with LoadImage(LR_LOADFROMFILE|LR_DEFAULTSIZE) and renders428steps via DrawIconEx onto32bppDIBs on192gray. The original DEFAULT_PALETTE is exported independently. The prepared OSR2.5 Plus reference is800×600×8,96dpi,English1033. Actual executed binary/source and all39media hashes are verified. Original snapshot/framebuffer/media restoration is exact.

403of428steps match source-decoder compositing plus measured stock logical-palette ordering exactly.25steps remain held:16MO_BUSY and8TR_BUSY steps involve34×34sources versus the probe's32×32size policy/hotspot scaling;MO_WAIT step14 differs132pixels and needs repeat/reference diagnosis. Do not mistake raw DIB logical RGB for hardware DAC-resolved framebuffer RGB,or substitute theme palette tie order for original DEFAULT_PALETTE order. These are API/offscreen diagnostic comparisons,not native applet screenshots,wallclock animation or acceptance of other releases. RTM/retailSP1/OSR1 remain not_tested.

One palette-probe build wrapper copied the previous binary;that run is explicitly rejected. Its preserved reference restoration passes but contributes no new palette evidence. The corrected successor verifies the executed binary directly from the image. Initial C symbol collision was a build-only rejection before any VM input.

Private packet:private/theme-imported-cursors-20261219. Key files:decoder-inventory.json,gdk-loader-inventory.json,native-build3.json,native-api3/{CURSORS.BIN,restored.json,executed-inputs},native-api-qualified-inputs.json,native-stock-order-comparison.json,guest-timeline-benchmark.json,guest-performance-summary.json,timeline-candidate/source-manifest.json. Benchmark export SHA256:e9753b8cc1b9bdde51c9748418807dd7fbbee41b8c59861e2467f89f7d02b4f6.

Next:qualify native size/last-frame behavior;prepare bounded shared rendered cursor frames atomically on Apply/preview selection;remove override GdkPixbuf/raw-header path;test all14roles,malformed files and rollback;then compare actual XFixes frames/hotspots,full preview windows,animation pacing,static zero-timer state,teardown and guest CPU/frame latency. Failed native gates hold propagation. Whole Themes/Mouse parity remains incomplete.
