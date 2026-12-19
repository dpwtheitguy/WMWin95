# Screen saver preview handoff — paused at user request

The user deferred embedded screen saver preview work to prioritize completion of Desktop Themes. No additional preview integration or VM activation is authorized by this handoff.

Saved source is commit a1a1539: unique non-activating Wine parent, heartbeat recovery and atomic parent/renderer lease. Its limitations and actual evidence are in SCREENSAVER_PARENT_CONTROLLER_2026-12-19.md. The visible VM remains V27, release4f240a1e2b87ff2a; its Display monitor has not been connected to this controller.

Resume from private/preview-parent-20261219/theme_audio_ui_case-final.py and evidence-v3.tar. The next experiment would remove Gtk.Socket reparenting and capture the offscreen helper with the normal xcompmgr -a compositor, before choosing direct capture versus an isolated frame relay. That experiment has NOT run. Two attempted host fixture-generation commands failed before writing their output; they are not guest results. No frame-relay implementation exists.

Remaining preview work: setup-time immutable helper staging, Display binding, frame lifetime/error handling, normal compositor and taskbar checks, rapid replacement/owner destruction and process-crash recovery. Keep this separate from Themes colors/fonts/metrics, preset application, Save/Delete/import, persistence and desktop/Explorer acceptance. Existing original captures, private assets and recovery snapshots remain preserved.
