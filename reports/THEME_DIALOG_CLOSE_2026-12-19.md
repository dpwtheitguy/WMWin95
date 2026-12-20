# Themes dialog compatibility and common-dialog close — 19 December 2026

V38 candidate `72f13a0751dbfdfa` is staged, not activated. V37 remains the visible release. Whole Themes, functional-level integration and full Control Panel parity remain incomplete.

## Verified change

Shared FileDialog now treats Alt+F4 as Cancel, preserving Escape. It does not accept a filename, navigate, or reinterpret plain/Ctrl+F4. Five unit regressions exercise the actual handler; the prior implementation fails two. Five adjacent theme divider tests also pass.

Original OSR2.5 classic and IE4 Notepad Save As/Open and Plus95 Save Theme establish five native Alt+F4 cancellations. Dialogs were opened through native command handlers; cancellation used actual QMP keyboard input. Recorded owners regain control. References were restored with unchanged framebuffer/media state. This does not establish opening mnemonics or RTM/OSR1 acceptance.

Candidate non-admin isolated guest checks pass four cases at each800×600/1280×720: Save/Open with filename/list focus. Each types `canceledfile`, verifies released opening modifiers, receives one Cancel, restores owner focus and preserves saved/provider state. Frozen198-file source inventory SHA256 `62c025cbb593c5c090dd1e9867036a0cbe434c7d6f218f26a73b22d4d5218877`; unchanged3055-file asset inventory `7f3560580e26d62c2d24c445c0d59e711f93eb179b87515bc185a0919b7b507c`. Full inherited asset provenance passes before staging.

## Modern modes

V37 passes126 full-window states across20modern resolutions plus800×600: main, three preview tabs, Save and Open. These compare against the implementation800baseline, not original modern-resolution captures. No settings/theme files changed; original mode restored. Public reusable runner smoke passes six states at800. This proves fixed-metric compatibility, not120dpi, fractional scaling or physical hardware acceptance.

## Defect discovery and limits

An earlier actor pumped GTK while its opening key chord remained held inside the modal loop. That fixture is rejected for edited-field acceptance. Corrected tests release opening keys before dispatch and independently query X11 modifier state and actual typed text. Preserve the rejected evidence; do not compensate in product focus logic.

No artwork changed in the close fix. Earlier V37 native pixel evidence remains scoped to its recorded source and states; no new full-window pixel equivalence is claimed for V38. Live normal-route validation, activation and working snapshot remain pending. No performance improvement claimed.

Evidence: `private/themes-modern-dialogs-20261219/run2/report.json` (126states); `public-smoke/report.json`; `close-evidence3/{800x600,1280x720}/result.json`; `close-evidence3/done.json`; `stage-v38.sh`; `private/themes-file-close-native-20261219/qualified-report.json` (5native cases). Earlier/rejected runs retained separately.
