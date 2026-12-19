# Preview parent controller — 19 December 2026

The new candidate parent/controller uses unique session IPC and an off-screen, non-activating Wine window. Actual isolated GTK runs show no sampled startup focus transfer or before/after framebuffer change; Nature's composed monitor remains exact. This controller is **not yet staged by setup or connected to Display's product monitor**. Visible V27 remains unchanged.

## Protocol and lifetime

`WinePreviewParent` validates the helper's expected immutable SHA256, creates a fresh32-hex operation under the prepared prefix's C:\Win95LX\Preview, and launches through the existing atomic runtime companion API. Symlink/path/response checks and0700/0600 IPC modes protect neighboring data. The ready record is ASCII, bounded256 bytes, protocol1, Win32 HWND/PID and fixed152×112 dimensions. Its PID is a **Win32** ID, not the Unix Popen PID.

The authored parent has NOACTIVATE/TOOLWINDOW styles, starts at−32000,−32000 and uses a non-activating show. It publishes ready only after complete write/flush/rename. A250ms timer observes explicit Stop and a four-byte heartbeat; a daemon worker updates the counter every500ms without GTK calls. Failure to allocate the timer exits7 before ready publication. Missing heartbeat closes the parent after the measured5-second threshold; this is not a hard real-time guarantee under arbitrary system/filesystem failure.

Cancel is a nonblocking event; startup notices it while waiting for ready. Stop joins the heartbeat before closing its descriptor, requests native close, and escalates only against the owned process if needed. IPC cleanup is idempotent and preserves other prefix files. Cleanup file errors are retained separately. The runtime additionally avoids Wine-server shutdown when a companion fails/cancels before spawning any child; it must not kill a session it did not create.

## Tests and actual guest evidence

200 selected saver/controller tests pass. This increment adds13 pure controller/parser/filesystem tests and1 runtime no-spawn cleanup regression to the prior186. Tests cover malformed/duplicate/wide handles, cancellation, helper identity/symlinks, unique namespaces, private modes, actual heartbeat advancement, bounded startup timeout, preserved external files and repeat Stop. Dependency/installer guards are run separately.

The complete candidate is194 source members, source manifest SHA256ee908948c127cd60eb7c0c8a61570db44d87272149d077925314f50cd2696cdf. It extends the previous atomic-session candidate in only screensaver_runtime.py plus new preview_parent.py. Runtime file SHA25685d82f9c234fb3f393641ef61d279d211e02ee6aa69978d29fadcdc919aac67a; parent file SHA25682dcc1fe96f64745c9e7e4d4ff442f06900b448e9158d1347fb05d1cabe71b37. Final helper SHA256b7ec44e5cf5a31d0181a6e21408cec4d140048ea6b4d573ef5e7cb5d9044034b. Helpers/savers execute as UID1001 on owned Xvfb against unchanged V27 art.

Six workflows pass at each800×600/1280×720 (12 executed runs/6 distinct workflows,24 captures): timer failure, error after real parent readiness, cancellation after readiness before renderer spawn, Starfield natural parent close, Nature failed-stop/retry and heartbeat expiry. The timer failure uses a separately hashed test-only executable forcing SetTimer failure: actual helper exit7, no renderer. It is controlled fault injection, not a spontaneous OS resource failure. Cancellation/error helpers exit0 and leave no renderer or IPC directory. Competing owners stay blocked during owned startup and failed cleanup. Natural renderer exit0 and deliberate Nature SIGTERM−15 remain distinguished.

The final heartbeat-expiry observations are4.985/4.980seconds from the injected heartbeat stop; helper and renderer exit0 with IPC removed. Earlier controller packets observed5.0–5.24seconds. This simulates heartbeat loss while the Python fixture remains alive; a literal SIGKILL/process-crash recovery test is still pending.

During normal parent startup, the fixture assigns GTK focus **before** launch and never restores it to conceal a transfer. All recorded startup focus samples remain on that owner, and the entire captured framebuffer is0 pixels different before start versus before embedding in both named cases at both viewports. Sampling/boundary captures are not a proof of every possible transient on every compositor. Unlike the preceding prototype, no post-embed focus repair is needed. Actual full taskbar enumeration/compositor behavior remains untested.

Nature's actual live composed152×112 region is again0/17024 pixels different from the sealed native800 reference, without masks. The larger Linux case uses that fixed-control reference and does not invent native720 evidence. No other saver/palette/profile equivalence is inherited.

Private packet: `private/preview-parent-20261219/evidence-v3.tar`, SHA256603a8eec0f2466b6eb14ab6001a772a289de574cb7ae8ede45b138f17790f740. It includes final actual driver, manifest, helper/fault helper, captures and durable terminal exits0. Final workload durations20.595/20.695seconds include the watchdog wait, not click latency. `analysis-final.json`, `final-nature-{800,1280}` and `scope-v2.json` hold comparisons/scope; earlier packets are retained separately. Owned cgroups are absent after completion. Normal V27 source/art and12 preference hashes/modes remain unchanged.

## Setup and next integration

Authored source tools/native/saver_preview_host.c and builder dev/build_saver_preview_host.py use the existing staged MinGW13-posix toolchain; no original art is embedded. The binary is a separate candidate from the older bounded QA fixture. The dependency manifest records its source/binary hashes and existing Wine32/Python requirements. No package/service/install step runs on an applet click; actual asset-staging registration is still pending.

Next: stage the helper with immutable metadata, bind the captured frames to Display's measured monitor, test normal compositor/taskbar and actual input, and cover direct destroy, rapid selection, fullscreen/Settings/idle handoff and real process-crash recovery. Off-screen capture and frame generation ownership need the same error/lifetime rigor as the controller. Qualify the remaining engines, modes and native settings separately. Themes and Screen Saver remain incomplete.
