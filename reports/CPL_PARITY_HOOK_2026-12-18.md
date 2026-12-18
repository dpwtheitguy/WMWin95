# Retained Control Panel regression hook

`make check-cpl-parity` runs six retained control suites at 800×600 and 1280×720. It is now a prerequisite of `make check-ui`. Every child uses an owned X11 display and disposable home; the caller's live display is not used. The runner accepts `--source` for an immutable assembled candidate, creates a fresh evidence directory and verifies that the complete source inventory did not change.

Included suites: Regional editable fields, numeric dropdowns, measured visuals and page-exit persistence/failure recovery; Keyboard tab/modifier navigation and the read-only driver-information field/cursor. This is a bounded control gate, not a whole Control Panel or release-parity claim.

`private/control-panel-parity-hook-20261218/accepted.json` records 12 passing physical suite runs on the 156-file deployed candidate. The final loaded-source validator was then applied to all 12 retained immutable receipts, with a separate source-receipts-verified.json. It checks reported Regional module hashes, Keyboard implementation hash, and the tabstrip full inventory. Four regression tests verify stale, missing and foreign source evidence is rejected while matching evidence remains accepted.

No full `make check-ui` pass is claimed here; its older unrelated targets still need their own completion. Native captures remain private and profile-specific. A green hook cannot establish missing RTM/OSR1 evidence, the native 50-locale roster, entire applet completion or global-key/Run behavior.
