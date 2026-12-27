# GTK migration: first shared workflows

Migrated name_dialog (shared Rename/New Folder-style entry) and message_box's
GTK fallback to reusable TextPromptDialog and NoticeDialog. Both inherit
SystemDialog, so style binding, live semantic colors and teardown live in the
shared toolbox. Removed per-consumer fixed-color CSS from these routes. Input
validation and actual file mutations remain with the existing caller; this
increment tests returned values and cancellation, not every filesystem workflow.

Passed:382 combined unit/regressions, including five native file-dialog
Alt+F4/Escape regressions added to the scoped runner. Reuse hook and theme consumer
audit pass. The GUI job uses the frozen source/art pair in isolated nonadmin
Xvfb, no actual user preferences, files, network or mixer changes.

Passed:110 checks at800×600 and110 at1280×720,220 total, Windows Default,
Nature(high color),Sports(256 color), and a custom contrasting color vector.
Actual XTest covers typed pending text, Enter acceptance, Escape cancellation,
pointer Cancel and Yes, safe Enter→No default, actual X11 dialog focus and parent
focus return. Live changes preserve the typed pending value. Named entry and
button RGB values equal current semantic roles; fresh creation is exercised
repeatedly and listener counts return to baseline after teardown. These are
color/behavior checks, not complete native artwork/font/metrics acceptance.

An original-art routing sentinel verifies message_box still dispatches to its
native branch and passes the caller's focus callback. FileDialog,
NamespaceDropDialog,native_prompt,file_notice and about_dialog are AST-identical
to9dff7be, with hashes recorded privately. No blanket style change was applied to
those measured artwork controls. Unchanged source plus a sentinel does not grant
new native UI/pixel acceptance.

Evidence: private/gtk-migration-20261227/units-final,result logs/captures under
ui-v2/win95lx-gtk-migration-v2 after export; native-path-identity.json. Raw job
receipts remain in isolated /var/tmp/win95lx-gtk-migration-v2. Root maintenance
logs: private/clock-vm-20261220/gtk-migration-v1.log and gtk-migration-v2.log.
Both passed; v1 had keyboard-only coverage, v2 added real pointer and native-route
boundary tests on the same source. Output captures show the intended themed body,
caption, entry and button colors. No before/after native pixel report is claimed.

Remaining: other raw GTK consumers, Event Viewer property/filter/editor surfaces,
fallback file-list dialogs, full shared-control hover/pressed/disabled/popup and
font/metric/native-reference gates. Generic fallback notice icon remains the
existing GTK icon rather than original Windows art; it is not art-perfect.
Main VM and browser-controlled release were not changed.
