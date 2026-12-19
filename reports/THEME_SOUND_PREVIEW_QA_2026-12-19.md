# Themes sound preview input acceptance — 19 December 2026

Unmodified visible V26 source b8177f4e7f76d100 passes eleven real GTK preview workflows at each800×600 and1280×720 as desktop UID1001. Nine flows use XTest pointer/keyboard input; two directly destroy the owner, one while a real pointer button is held. These are11 distinct flows repeated twice, not22 distinct features. No applet rendering/input patch was needed in this pass.

| Flow | Actual effect checked |
|---|---|
| Play to completion | Original Nature ADPCM runs through pw-play, captured/source samples match, natural exit0, timer and Stop state clear |
| Pointer Stop | Existing player ends; playback timer clears |
| Keyboard Play/Stop | Tab reaches Play; Space starts/stops the real child |
| Change selected sound | Old playback ends while the new row becomes selected |
| Change tab by pointer | Old playback ends and Pointers becomes active |
| Ctrl+Tab | Old playback ends and Visuals becomes active |
| Preview Close | Child/timer end and actual X11 focus returns to Themes |
| Owner destroy | Child/timers and preview are torn down; new Themes window starts at Current |
| Held-input owner destroy | Same teardown with Stop held, followed by release; no remaining GTK grab |
| Unassigned sound | Close program has no file; Play cannot create a child |
| Unavailable service/retry | Real failed pw-play produces exactly one native-style modal error; Enter dismisses, focus returns and real retry completes |

The two runs have28 window screenshots each (56 total), loaded-module identities, actual X11 focus/bounds, kernel-verified PipeWire peer PID/UID, recorder readiness/links, captured WAVs and terminal exit0. The normal user preferences remain unchanged. Full193-source/3004-asset inventories match before/after; all owned processes ended. Runtime source is unchanged and the visible VM remains V26. Workload duration24.00/24.10seconds includes deliberate input and capture waits; it is not an applet response benchmark.

Captured/source sample correlations range0.994217–0.998437. Natural playback and post-error retry complete normally; Stop/interruption exits are not mislabeled natural success. At800 the original UI capture run used the initial alignment helper; its unchanged recordings were reanalysed using the final helper on the same guest. The1280 full run uses the refined alignment helper. A subsequent primary-player preflight is covered by two negative units and an actual UID1001 target check; it prevents this private-graph fixture from invoking fallback players. It does not change the app runtime or the recorded UI path. No changed runtime or release-profile evidence is inherited.

The initial short-recording rejection was a test-oracle error: reanalysing that same preserved recording yields0.993883 instead of0.475891. A new unit test reproduced periodic-signal alignment failure with silence padding. The corrected search includes the final window and refines competing peaks. Nine QA-unit tests cover alignment, both silence margins, wrong/silent signals and missing/duplicate/order-sensitive ports. Recorder-first linking and observed readiness are retained as preventive safeguards; they are not reported as proven production audio-loss defects. Earlier rejected runs remain private and excluded from counts.

In the visible800 VM, actual coordinate-verified USB/QMP input opens Themes through Run, opens its preview, selects Sounds/Close program, exercises disabled Play and closes back to Themes/desktop. Actual X11 focus returns correctly; desktop icon/Start regions remain0 pixels different. No positive playback was sent through the normal speaker route in this smoke test. The positive audio flows use the isolated graph.

Reusable code: dev/check_theme_audio.py, dev/theme_audio_ui_case.py, dev/theme_audio_fixture.py and dev/theme_audio_qa.conf. Run only in an owned win95lx-audio-* systemd service; the checker verifies invocation/MainPID, KillMode=control-group and no RemainAfterExit. This bounds fatal-callback cleanup to owned processes. Source/art manifests, private HOME/Xvfb and an absent bytecode prefix protect production/user state. New optional audio-qa dependency profile records systemd plus existing audio/focus requirements. The guest uses the previously hash-pinned Xvfb tool; its current APT lists do not locate the xvfb package (resolver100), so clean-profile installation is NOT accepted. No package installation or host volume change occurred.

Evidence: private/theme-audio-ui-20261219/{export-receipt.json,qualified,reanalysis-800.json,first-failure-refined-analysis.json,dependency-audit.json,live/verified.json,live/final-runtime-readback.json}. Licensed artwork/audio and captures remain private. This accepts the named functional states, not new native pixel equivalence, typematic/held-key behavior, every sound/event, default-session automatic routing, physical speakers, fallback players, other Windows profiles or whole Themes/Control Panel parity.

The primary-player preflight succeeds on the actual desktop account with /usr/bin/pw-play resolving to /usr/bin/pw-cat; missing and shadowed binaries are rejected before fixture creation. These guards cover QA isolation, not acceptance of paplay/ALSA fallback behavior.
