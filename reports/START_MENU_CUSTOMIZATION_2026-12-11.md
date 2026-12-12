# Start Menu Programs customization delivery slice

## Native inventory and evidence

Authorized APPWIZ.CPL resources identify pages200 Create Shortcut (command line
and Browse),201 Select Program Folder (tree and New Folder),202 Select a Title,
203 Select an Icon, and400 Remove Shortcuts/Folders. Source:
`private/cabsets/windows95-osr1-all/appwiz.cpl`; this resource inventory does not
establish OSR1 visual acceptance. Actual visual sources are the prepared
OSR2.5 IE4 VM captures in `private/taskbar-followup-20261211/`:

- `native-create-shortcut-open.png`
- `native-shortcut-folder.png`
- `native-shortcut-title.png`
- `native-shortcut-remove.png`
- `native-newfolder-settled.png`
- `native-newfolder-enter-settled.png`
- `native-newfolder-escape.png`

The parent captured these independently in the original VM. Native New Folder
creates `Program Group (n)` immediately and edits its name inline. Enter commits
and advances to Title; Escape closes the entire wizard, retaining the created
folder. The test reference was restored after controlled folder creation.
`wizard-profile-comparison.json` records the parent's classic/Plus early gate:
Plus/IE4 first page matches completely; classic differs only in the13 caret
pixels (blink state). Classic settled caret-phase proof remains separate.

`tools/stage_start_customization_assets.py` stages four native page frames and
five tree glyphs privately with source hashes/crop provenance. Runtime consumes
those prepared assets; no package or asset download occurs on a click. Existing
GTK3/Cairo/X11/shared controls are reused, with no new runtime package.

## Implemented behavior

`StartMenuEntries` extends the existing placement provider. Existing built-in
placements keep their file; added folders/shortcuts and hidden built-ins use a
separate atomic user document. Commands remain validated strings and are parsed
into argv on launch, never interpreted by a shell. Removing an entry does not
uninstall its program. Removing folders removes descendant shortcut entries,
including relocated built-ins, without deleting program targets. Built-in
Calculator/Notepad/WordPad icons are inherited when recognized. The parent owns
actual command dispatch and editor document routing.

Add supports command entry/Browse, Programs and nested folder selection,
immediate New Folder plus inline rename, Title, Back/Next/Finish, keyboard and
pointer input, cancellation and duplicate/write errors. Remove supports a
hierarchical tree, expansion/collapse, selection, confirmation, shortcuts and
folders. Tree scrolling supports wheel, physical arrows and thumb dragging.
The native exposed TreeView track is explicitly white, independently sampled
in the new-folder native screenshot; it is not an accidental inherited default.

Malformed custom JSON retains its original bytes, exposes `read_error`, loads
a default read-only customization view and rejects mutations until repaired.
It does not crash the whole desktop or overwrite the damaged user file.

## Local acceptance evidence

`PYTHONPATH=src python3 -m unittest discover -s tests -p
 test_start_customization.py -q`: **27 tests pass**. Cases include safe command
arguments, editor aliases, unsupported alias parameters, duplicate names,
invalid names/rows/cycles, add/reopen, nested folder parents, built-in relocation,
recursive removal, program-target preservation, atomic failure, read-only bad
preferences and repair/reopen.

`dev/check_start_customization.py --output <new-private-directory>` on an owned
X11 display records independent rendered comparisons and12 workflow scenarios.
Evidence directories:

- `private/start-customization-check-final-800/report.json`
- `private/start-customization-check-final-1280/report.json`

Both runs pass. At each viewport the initial442×323 command page has **zero
different pixels**. The following named native full-row regions also match:
Add Programs selected and Accessories normal; Remove Start Menu, Programs
selected and Accessories collapsed (including icon footprints, branch lines,
expander and text). The report records each rectangle; this does not claim the
whole folder tree matches when installed entries differ.

Physical XTest covers command typing, Tab→Browse→Next, Enter, Ctrl+Tab not
bypassing validation, New Folder Enter/escape behavior and scrollbar arrows/
thumb drag. Other scenarios verify Add/persistence, Cancel, invalid command,
Remove No/Yes, failed write retaining state and destruction with its owner.
The latest1280 run records runtime and harness SHA256 fingerprints. Median
single draw time was0.647ms at800 and0.697ms at1280 on this test host; this is
render timing only, without a before/after or end-to-end latency claim.

Defects found and corrected during development included: base-provider reload
losing built-ins moved into custom folders; startup failure on malformed custom
JSON; Ctrl+Tab bypassing wizard validation; New Folder incorrectly using a modal
name prompt; a pre-paint tree-page dependency; orphaned wizard on owner destroy;
and tree row metrics/selection origins/branch phase/icon shadows differing from
the native control. The named visual tests now prevent those metric regressions.

## Explicit remaining work

This is an implemented customization slice, **not a complete1:1 wizard**:

- Desktop and Start Menu root destinations appear unavailable with an accessible
  Help reason. Programs/nested destinations work. Those two destinations need a
  deliberate namespace/root-menu integration rather than an unsafe file-format
  shortcut.
- Native optional Select an Icon page203 is not implemented. Recognized built-in
  icons are inherited; arbitrary external commands use a generic application
  icon. There is no claim that executable icon resources are imported.
- New Folder inline behavior is tested, but the entire edited/overflow tree and
  every focused/disabled state are not yet native pixel accepted.
- Long labels are clipped; native horizontal tree scrolling remains follow-up.
- Native classic/Plus whole-workflow states and RTM/OSR1 remain not_tested.
- Actual guest dispatch, document arguments, full window focus and persistence
  require the parent's integrated delivery gate. Local tests do not establish
  guest acceptance.

Runtime modules/assets are frozen for the parent's integrated guest gate.

## Native defect discovery follow-up: missing command target

The parent captured `private/taskbar-followup-20261211/native-invalid-command.png`:
Next rejects a missing program with a Create Shortcut warning (yellow
exclamation, one OK) and preserves the command page. The first local slice had
only parsed the command and incorrectly advanced; that defect is corrected.

`validate_command_target(command, resolve_builtin)` consults the caller's
canonical Run registry, accepts editor aliases with supported document arguments,
and checks external targets via existing executable files/PATH resolution. It
never starts a process or installs dependencies. An existing non-executable
document receives a concrete unsupported-document-shortcut explanation rather
than being offered as a runnable command. Validation occurs again at Finish,
so a target deleted while the wizard is open cannot create a fresh broken link.
Unavailable targets in existing saved links do not break preference loading.

32 model tests now pass. `private/start-customization-target-validation-800/`
contains the latest15-scenario UI report, source hashes, actual native-style
`missing-target-warning.png`, retained command state and deleted-before-Finish
warning. The warning assertion checks title/type/text and uses the actual shared
message-box renderer, then dismisses its OK. Correcting the command to
`notepad.exe` advances normally. The prior whole first-page and five native
row comparisons remain zero. Median draw time on this run was0.626ms (render
only). This follow-up changes target validation, not the already measured
control geometry; the previous1280 visual run remains separately identified.

Parent guest gate: release9e2b2071f316e8e8 adds actual GUI Add, inherited
Calculator icon/launch, session-restart persistence, repeat launch and confirmed
Remove of the disposable shortcut. The first guest Add frame matches native
with zero differences after parking the pointer outside the artwork. Raw
captures and `guest-final-report.json` are under
`private/taskbar-followup-20261211/`. This closes those listed guest checks;
Desktop/root destinations, icon selection and the other scoped limitations
above remain incomplete.
