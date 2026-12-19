# Add Fonts actual-guest gate — held

The163-file candidate was temporarily activated as `41a02d51645e7b38`, with only
two new original icon/provenance assets and no unrelated asset changes. The prior
verified release/checkpoint was retained. Evidence:
`private/fonts-add-20261218/rebase-v3/guest-delivery/`.

Through the real Run→Fonts→File→Install New Font path, the402×314 native-style
browser opened. A disposable source folder was created after opening; F5 made
it reachable with Alt+D, typeahead and Enter. The selected font copied into the
non-admin user's personal Fonts directory. Clearing Copy installed the second
font as a managed symlink. Actual per-user `fc-list`, file bytes/link target and
registration ledger confirmed both effects. Each was removed through the UI's
Delete confirmation. Source files remained unchanged; neither remained visible
to Fontconfig. Disposable sources were then cleaned up and the originally absent
ledger restored to absence.

## Discovered acceptance failure

Before installation, Fonts listed733 faces, including session-loaded Windows
collections. After the copy/removal refresh, only552 remained; the Windows
collections disappeared from the process inventory. Screenshots preserve the
before/after state. Investigation targets Fontconfig reinitialization dropping
application font registrations; the cause and fix still require regression proof.
This is a software defect, not missing hardware or permission support.

The candidate is held. The guest has been restored to validated release
`6981203218213665` and the desktop session restarted. No working snapshot or
whole-Fonts acceptance is claimed for the held candidate. Isolated renderer and
backend passes did not detect this integration failure. Future tests must load a
real session font first and verify it survives install, removal and refresh.
Native F4 evidence, pointer-contaminated supplementary frames, other Fonts
workflows and unmeasured Windows releases remain open separately.
