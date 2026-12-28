# Ten targeted theme fixes

| ID | Target | Correction |
| --- | --- | --- |
| T01 | Shared ChoicePopup outer border | WindowFrame role replaces fixed black. |
| T02 | Shared ChoicePopup empty/list background | Window role replaces fixed white. |
| T03 | Shared ChoicePopup selected row | Hilight replaces fixed navy. |
| T04 | Shared ChoicePopup selected text | HilightText replaces fixed white. |
| T05 | Shared ChoicePopup ordinary text | WindowText replaces fixed black. |
| T06 | Minesweeper Custom Field/Best Times active caption | ActiveTitle/TitleText replace fixed colors. |
| T07 | Minesweeper custom labels, field face and ordinary text | ButtonText,Window,WindowText and border roles. |
| T08 | Minesweeper custom selection and caret | Hilight/HilightText/WindowText roles. |
| T09 | Minesweeper score-group face and labels | ButtonFace/ButtonText replace fixed/default ink. |
| T10 | Notepad Find raw GTK dialog | Shared TextPromptDialog with Find Next action; result and cancellation behavior retained. |

These are ten behavior/color targets, not ten independently completed apps.
Shared lists and game modal canvases now subscribe to live appearance changes
without resetting selection or pending state. The reusable watcher is idempotent,
validates callbacks and detaches at destruction. GTK3 version selection is explicit
when importing the shared helper. Existing shared entry now accepts a caller label.

Passed:441 unit/regression checks, including six watcher-lifetime tests and the
existing Minesweeper engine suite. Final frozen candidate GUI:119 assertions at
800×600 and119 at1280×720 (238 total;234 color/input/lifetime and4 environment checks), stock,Nature,Sports and a custom contrast
vector. XTest covers popup navigation/one callback, modal cancellation, custom
selection/caret, actual Notepad search and repeat-search effects, cancelled-query
retention and listener cleanup. Expected colors use resolved global display roles,
including palette realization, not an assumption that requested24-bit RGB bypasses
an indexed palette. Scope is active-state dialog/choice colors, not every state.

Passed:sealed older Linux source stock baseline (26 assertions including isolation) and six zero-diff
comparisons:whole choice popup,custom field and Best Times at each candidate size.
Their captured pixels remain identical to the previous stock Linux rendering.
The existing shared prompt regression also passes110 checks at800×600 on this
candidate, including default-label and pointer behavior after adding accept_label.
This is regression evidence, NOT an original Windows95 pixel comparison or full
native profile acceptance. No geometry/font redesign was performed. New Find
artwork/full native options remain unaccepted.

During review, conditional legacy aliases such as LIGHT if selected else BLACK
were found to bypass the earlier audit's direct-name detection. The audit and a
regression now cover these expressions. The expanded detector finds878 existing
production review sites on2a79b19 versus861 in this candidate,0 new violations.
Earlier818/803 counts used narrower detection and must not be compared as if
product defects increased.17 raw occurrences were removed or specifically
justified across the ten targets; review counts are not native-acceptance scores.

Two existing GTK host types are explicitly documented:the shared list needs GTK
popup/grab lifecycle, and Minesweeper's modal needs responses/input ownership
while its canvas is painted by shared semantic controls. No blanket waiver was
added. LanguageDialog,game board/menu art,Notepad's main chrome and the other
legacy paths remain separate backlog. Full repository audit still fails on the
remaining unreviewed sites; the new-violation gate passes.

Evidence:private/ten-fixes-20261227/all-private-final,units-v1,audit-after.json; final
protected export ten-fixes-final-private-ui.tgz; stock-before-after.json contains
six exact comparisons. Final baseline and candidate outputs remain in isolated
/var/tmp/win95lx-ten-fixes-private-baseline and /var/tmp/win95lx-ten-fixes-isolated-v2.
Native assets remain private. Main VM/browser deployment and actual user
preferences were unchanged. No runtime dependency or package was added.

Harness defect discovered:the old owned_x11 helper isolated HOME/config/cache/data
but inherited the session runtime/bus. Earlier v1 GUI checks were retained as
functional diagnostics and do not establish full environment isolation. The
helper now creates0700 runtime/config/cache/data/HOME directories, runs a private
dbus-run-session, clears inherited session addresses/manager variables, and
verifies Xvfb ownership through the real wrapper ancestry. Final actor records
isolation.json. Actual parent/client source and art remain frozen. No claim of
unchanged historical shared QA runtime state is inferred; main VM was untouched.

Private-bus reruns pass238 targeted checks plus110 existing shared-prompt checks
at800. Six stock comparisons were repeated against a likewise isolated baseline
and remain0 pixels. Ten owned-helper unit tests include private environment and
cleanup-on-failure checks. dbus-daemon1.14.10-4ubuntu4.2 was already installed;
its QA dependency is recorded. No product runtime package or applet-click install
was added. Final logs:ten-fixes-isolated-v2.log,ten-fixes-private-baseline.log,
ten-fixes-prompts-private.log and ten-fixes-final-private-compare.log.
