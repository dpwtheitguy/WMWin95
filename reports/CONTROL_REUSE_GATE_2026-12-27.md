# Shared control reuse gate

The Wireless increment used raw GTK dialogs plus incomplete local CSS. That
bypassed the intended reuse-first workflow. Audit registration and functional
checks did not establish Plus color correctness. The first color run failed an
entry sample:219 vs184. The shared SystemDialog correction passed the later
live/fresh role samples; it is not universal GTK/native control acceptance.

Implemented: config/control-map.json maps both GTK names and Win95LX primitives/
adapters. --lookup searches either direction; --inventory audits all currently
observed49 GTK symbols. Gaps, layouts/infrastructure, model/painter versus GTK
adapter, and consumer-specific implementations are distinct. It does not claim
the entire GTK API or VB4/5/6 toolbox is implemented.

New GTK dialogs inherit apps.gtk_controls.SystemDialog. The base attaches a shared
semantic theme provider during construction, removing the need for per-app CSS.
Cairo PropertySheet and measured painters remain separate adapters. Missing
controls must be implemented/tested in a shared module, registered, then consumed.
Native states/fonts/metrics remain per-consumer acceptance work.

The staged pre-commit gate detects new raw GTK construction/subclassing outside
mapped adapters, including aliases and factory calls. It reads index contents
and the staged map; an unstaged repair cannot hide the staged violation. Known
legacy sites are grandfathered as debt, not accepted or silently repaired. A
shared implementation still needs a map entry for a newly introduced GTK symbol.
Layout-only objects are distinguished; direct separators/menus/scrollbars need
specialized adapters. AST checks do not detect every custom painter or prove a
shared implementation correct.

Passed:23 tooling checks including8 targeted reuse cases and one real temporary
Git-index regression.377 combined tests pass. Both modified skill frontmatters
validate. The hook is enabled only in display-body-v1 through config.worktree;
other worktrees' hooks were not overwritten. Use make install-control-hooks in
each updated checkout; it refuses an existing different hooksPath. make check and
check-ui include the worktree reuse gate. Hook overhead is development-time;
control-map is not loaded on app clicks or paints.

Skills: tracked win95lx-controls/apps and their discoverable personal copies were
updated. Git is the durable source. Full native color/state/input gates and
migration of existing raw GTK consumers remain separate work.
