# Desktop Themes component Previews: implementation inventory

The currently disabled “Pointers, Sounds, etc...” command is a missing software
workflow, not a hardware limitation or merely a link to Mouse/Sounds Properties.
It is enabled in the measured native Plus95 Current Windows settings state.

Original local THEMES.EXE resource descriptors identify three property pages:

- Pointers (dialog30): pointer-type list, read-only file name, animated preview.
- Sounds (dialog32): event list, read-only file name, icon and playback command.
- Visuals (dialog34): visual-element list, read-only file name and picture.

The container caption is Previews and its tabs are Pointers, Sounds and Visuals.
The fourteen pointer labels are separate original resource strings64–77. Sound
labels begin at80; their exact runtime membership/order must be captured rather
than inferred from string-table sequence. My Computer, Network Neighborhood and
Recycle Bin resource labels establish candidates for Visuals, not acceptance of
the exact runtime list or empty/full variants.

Private `private/theme-preview-workflow-20261218/dialogs.json` preserves raw
resource descriptor hashes, styles and dialog-unit geometry; `strings.json`
preserves the original labels. Source SHA256: `6bc99973f92db1a2e495cc03b4296ed699938e80d0e930fa86b2f0e96f2798e7`.
Dialog-unit sizes are not measured pixel bounds, and these resources do not
establish actual runtime state, selection, layout, playback or animation.

Acceptance work: capture the real modal/container and each tab in the Plus
reference, Current and selected theme, mouse/keyboard navigation, close/cancel,
file-name behavior, missing component/file errors and playback/animation. Keep
preview read-only: selecting rows must not apply the pending theme or mutate the
live pointer/sound/icon providers. Use existing guest sound/cursor/icon services;
no host volume adjustments, runtime dependency installation or substitute links
to unrelated settings dialogs. Native classic/IE4 configurations lacking Plus
need explicit not-applicable evidence. The applet remains incomplete until this
feasible workflow and other documented gates pass.
