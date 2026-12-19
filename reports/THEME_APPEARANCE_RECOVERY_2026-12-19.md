# Themes font and window-size rollback recovery

A genuine failure-recovery defect is corrected: AppearanceProvider.restore used the normal new-value update transaction for fonts and metrics. If a consumer callback failed while restoring, update rolled the live values back to the failed candidate and skipped restoring saved bytes. Four regressions fail against the previous frozen build: fonts/metrics, each with an existing or initially absent preference file.

Restoration now validates and installs the saved values before restoring exact file bytes and notifying consumers. Every consumer is notified even if an earlier callback fails. Failed refresh is reported after authoritative recovery; persistence failures still propagate and notify consumers. A restored font does not require a new font-service lookup. Unchanged live values need no redraw. Color recovery keeps its existing state/brush behavior through the same bounded notification loop. No graphics, geometry, settings format, package, architecture or service requirement changed.

## Validation

- Seven new unit regressions pass, including old-font-service failure, persistence recovery failure/retry and unchanged-state behavior. The complete test_theme_*.py selection passes260 tests. The four old-source failures are preserved in private/theme-appearance-recovery-20261219/old-failure.log.
- Actual non-admin guest XTest checks pass4 workflows at800×600 and the same4 at1280×720: chooser/checkbox input, Apply, injected late metadata publication failure plus failed redraw, actual native error dialog dismissed by Return, exact runtime and preference-byte recovery, pending-selection retention, Cancel, close/reopen, successful retry and persisted readback. Both initially absent and existing font/metric files are covered. Each workload captures12 frames;24 total. These are4 distinct failure scenarios,8 resolution runs, not8 customizations.
- Both owned systemd services exit0, with full input/source/art identity guards and disposable HOME. Durations11.355s and11.308s include intentional input and capture waits; these are not click-latency measurements.
- The current frozen source also passes all22 existing named native toolbar/address color regions. This preserves that gate, not whole Themes or whole-profile acceptance.

Frozen194-file source manifest SHA256 db488566fe9a471fad419e06ace327d4af89fc12f8e8e16dbc558037b4067f59;3025 assets retain manifest da499ee835a48806b2c8ebefe8237ede92086f13760053468de4976da9e31c1d. Source is the band candidate plus only theme_appearance.py. Successful kit-v2 SHA2563918603e7a2c89d0986fe3720729e57bc6e58c53201742c830a3f53d43bc0752. Evidence archive SHA2563f420191ec3224e0ace2ef0cefd75de299080f287ec3a6d2608b2f1a84360e76, expanded in private/theme-appearance-recovery-20261219/evidence-v2.

The first GUI fixture stopped on its second font scenario: it selected Nature again after Nature’s font names were already applied, so there was no changed value requiring restoration. This was a fixture error, not a product failure. The corrected fixture alternates Nature/Windows Default and Golden Era/Windows Default. The failed-v1 log and captures are retained in the successful archive; its unit is terminal, not restarted or counted as passing. Real message-box appearance was inspected; no new native pixel claim is made for this existing error control.

The visible user VM remains V27 and its12 normal-user JSON preferences remain byte/mode-identical. No candidate activation occurred. Themes remains incomplete: source/profile-specific window icons, applied window metrics and remaining desktop/Explorer consumers, generic wallpaper and full native/customization/persistence matrix remain. Screen saver preview is parked at the user’s request. Prepared OSR2.5 configurations do not establish RTM/SP1/OSR1 evidence.

## Reuse

The regression payload is dev/theme_appearance_recovery_ui_case.py, loaded as theme_audio_ui_case by the existing owned-X11 GUI supervisor. Run only against a frozen source/art pair with parent manifests, an owned win95lx-audio-* service, KillMode=control-group and temporary HOME. Private stage/export scripts and durable terminal records preserve the executed command lines. Do not run fault injection against a user’s live configuration.
