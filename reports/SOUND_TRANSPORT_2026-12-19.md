# Real guest WAV transport and installer contract — 19 December 2026

Actual desktop UID/EUID1001 now exercises the unmodified V26 SoundPlayer and its primary `/usr/bin/pw-play` backend. Four isolated cases pass: generated stereo PCM16 natural completion, original Windows95 ding PCM8 natural completion, original Plus Nature startup Microsoft ADPCM natural completion, and Stop during a longer tone. This advances backend transport evidence; it does not complete the Themes or Sounds applet.

| Case | Encoding | Natural player exit | Captured/source correlation | Controlled stop |
|---|---|---|---|---|
| Stereo tone | PCM16 |0 |0.990876 |— |
| Windows95 ding | PCM8 |0 |0.897287 |— |
| Plus Nature startup | Microsoft ADPCM4 |0 |0.999771 |— |
| Longer tone interrupted | PCM16 |not natural; controlled exit1 |0.999983 |3.32ms |

The fixture uses a private PipeWire socket/configuration, dummy driver and null sink, with no hardware/ALSA modules or session manager. It explicitly configures/links only its playback, sink, monitor and recording ports. The original files and independent libsndfile decoding provide the expected samples. Correlation is measured after alignment at the source sample rate; resampling means these are not bit-perfect results. Nonzero samples alone are not the oracle. Recorder exit1 follows deliberate SIGINT to finalize its WAV, is preserved separately, and is not misreported as natural completion. Stop timing measures the backend stop call, not whole UI latency. All owned processes ended.

Package inventory confirms the installed audio chain, including PipeWire1.0.5-1ubuntu3.3, WirePlumber0.4.17-1ubuntu4.1, libsndfile1.2.2-1ubuntu5.24.04.3 and Pulse CLI utilities16.1. The no-removal APT simulation reports0 upgrades/installs/removals. No package was installed and no host volume/default route changed. Raw versions, binary hashes, dependency audit and resolver output are preserved. Runtime193-source/3004-asset inventories and12 original user preference files remain unchanged; the visible VM remains V26 b8177f4e7f76d100.

The installer manifest previously omitted audio packages despite their presence in the test VM. New audio group/profile explicitly records PipeWire playback, session manager, Pulse-compatible backend/control utilities, decoding and user services. Base/windows95/development now include that group. Setup remains responsible; no package/service startup is added to applet handlers. Three manifest contract tests and five existing dependency-installer guard tests pass. A clean-image setup/service activation and normal desktop automatic routing remain separate gates.

The first private pilot lacked configured stream ports because it intentionally had no session manager. Another attempt exposed invalid UTF8 in pw-dump metadata from a legacy copyright byte in the original Plus WAV. The corrected fixture preserves raw output and uses surrogateescape only to read owned graph names/IDs; it does not rewrite media or runtime code. A reused-output guard rejected another attempt before running cases. Failed controls remain preserved and are excluded from acceptance counts.

Evidence: private/theme-audio-transport-20261219/{summary.json,export-receipt.json,runtime-package-record.json,nonadmin-r3/job,nonadmin-r3/results}. Source manifest/current-release identity is pinned by the guest receipt. Original and captured media stay private. The property and port configuration follows the installed1.0.5 minimal.conf and [PipeWire property documentation](https://docs.pipewire.org/page_man_pipewire-props_7.html); no newer documentation claim substitutes for actual target behavior.

Remaining: physical Play/Stop buttons, completion/selection/close/tab teardown, failed service/native error and retry at both GUI sizes; default-session routing; paplay/ALSA fallback behavior; every event-to-control mapping and physical speaker/hardware acceptance. No new native pixel or release-profile acceptance is implied by audio transport tests.


## Sound preview GUI follow-up

Eleven real preview flows now pass at each800/1280 on unchanged V26, with56 screenshots, real source-correlated audio, keyboard/pointer Stop, teardown, native error/retry and actual focus proof. Nine flows perviewport use XTest input; two are direct owner-destroy tests. A separate live USB smoke covers navigation/unassigned/close only. Nine QA-oracle/primary-player tests detect alignment, port-plan and missing/shadowed-primary errors. See THEME_SOUND_PREVIEW_QA_2026-12-19.md for exact scope and remaining native-pixel/held-key/default-routing/fallback/speaker gates; this does not complete Themes.
