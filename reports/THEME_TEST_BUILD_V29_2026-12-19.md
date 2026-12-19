# V29 Control Panel Web View test candidate

Promoted incremental test build; complete Themes and applet parity remain unaccepted.

Frozen source identity:ffd506d9028cac1d3048f47717cce06128517619832eaecd3f0e79caa18f7b73 (198 files). Asset manifest:86e99a79c44249b45dc9a162b1fa96757d29f5bf18f576305aae7e7bf4f7a594 (3040 files). Relative to delivered V28, source changes only the two Web View paint-context calls; asset delta is the22-part index plus two Control Panel coordinate planes. Existing unreleased overlays are preserved from V28, rather than replaced with an older clean-file snapshot.

Actual non-admin guest runs use owned Xvfb displays and the real shell, chooser, ThemeController and providers. All13 presets pass at800×600 and1280×720 in36.540/40.025 seconds. Both runs exercise real keyboard/pointer Apply, effects readback, Control Panel navigation, Up/Back and restored/maximized My Computer. Caption-edge checks pass in3.022/3.124 seconds.21 JSON preferences and the active V28 link remain unchanged. These times cover test workflows, not UI response latency.

Screenshot review confirms the normal Control Panel window in those captures uses the compact heading; it does not show the large illustration. An additional full-window maximize/restore pass is therefore required before promotion. The additional800×600/1280×720 passes complete in43.831/61.542 seconds. The latter includes a concurrent VM checkpoint pause and is not a performance baseline.52 actual guest background-region checks cover130572 measured pixels, with zero differences from the adjacent Window-colored canvas. This specifically tests the original coordinate masks through the real shell composite; native fixed artwork equivalence is established separately by the24 native region comparisons, not inferred from the canvas check.

Initial staged evidence archive:c98538c05cf5bb2c343bc7625541ce824b84b8e055026f9dba7bd92701f557c5 (30279680 bytes), preserved atprivate/theme-user-build-v29-20261219/staged-evidence.tar. Candidate inputs and actual captures are preserved separately from original reference captures.

Native qualification and103 relevant unit tests are reported in THEME_WEBVIEW_BACKGROUND_GATE_2026-12-19.md. Full product parity is not achieved: My Computer background/icon-source discrepancy, Printers assets, WordPad, applet bodies, per-control font/metric integration and unavailable release evidence remain open. No evidence is inherited from OSR2.5 to RTM/OSR1.

## Delivery readback

`/opt/win95lx/current` resolves toffd506d9028cac1d. Normal UID1001 shell PID250572 is bound to that exact198-file source and3040-file asset tree. All30 configuration entries match their promotion-time inventory; no runtime bytecode appeared. V28 remains available for rollback. Pre-promotion checkpoint:theme-v29-before-20261219-1029ce.

Actual QMP tablet double-click opens My Computer and then Control Panel; the observed final framebuffer confirms Control Panel and both corrected illustration/heading backgrounds. A preliminary keyboard attempt left the C: drive selected rather than opening Control Panel; it is not counted as a successful keyboard launch. Isolated guest keyboard navigation checks above passed. Captures:private/theme-user-build-v29-20261219/control-open-visible.png and full-evidence/qa/. The screenshot also retains unresolved surrounding UI discrepancies; it is not reported as whole-window native parity.

Full-window QA archive SHA256:283423b087bb8773d3bc2a182c60ee82930418f0614f1940da241271b2ce086f. Post-promotion archive SHA256:819a1fec2b95f448c0825a02382d33e94d57c31148676ecc6a39f8c2d0bf9b5e. Actual effects, pending edits and persistence for all other applets remain governed by their separate incomplete capability inventories.

Working checkpoint verified after visible Control Panel input:theme-v29-control-visible-20261219-e07c3c.
