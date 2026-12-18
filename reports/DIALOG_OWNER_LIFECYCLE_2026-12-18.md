# Shared dialog owner lifecycle

A one-line private correction sets `dialog.set_destroy_with_parent(True)` in `apps/dialogs.py::run_dialog`, before presenting/running the dialog. The public function's signature and return semantics are unchanged. No shared source or guest was modified.

Frozen candidate: `private/dialog-owner-lifecycle-20261218/src`; patch: `dialogs-owner.patch`, against immutable `private/desktop-context-integration-20261218/candidate-v1/src`. Full-tree scope accepts only dialogs.py. Source SHA256: `6337c44322c98209a24d06c762a3b57f1cc43372ea33f9ca98769175c0943b76`.

## Actual behavior before and after

The owned-Xvfb fixture opens real GTK dialogs through the actual shared runner. Destroying the owner while NativePrompt, no-Cancel NamespaceDropDialog or FileDialog is active originally left all three visible and holding GTK's modal grab. Each needed the test's350ms fallback response to release its nested loop. The baseline therefore fails; `before/results.json` records each orphan before fallback.

With the central property set, all three owner-destruction cases return GTK NONE(-1) without fallback, leave no visible orphan and retain no GTK grab. NamespaceDropDialog's blocked delete-event/Alt+F4/Escape behavior does not block direct owner destruction. No positive namespace action is inferred from NONE.

Five normal physical-input regressions also pass: Save As accepts a typed filename and the consuming fixture writes the chosen path; Save Cancel returns CANCEL/no path; prompt OK and Escape return their prior OK result; Enter on a default-No question returns NO. Existing document bytes remain unchanged except the explicitly accepted new save. These are **eight actual GUI scenarios**, not a flag-only mock test (`after/results.json`).

## Caller NONE safety

Reviewed direct runner consumers: file/name/pattern/theme dialogs require explicit OK; Themes delete and related questions require YES. Notepad Find requires OK before searching. WordPad's replacement confirmation rejects everything except OK. Informational/About consumers ignore the response. Namespace shortcut creation and trash confirmation require explicit YES and therefore perform no action for NONE. The fixture exercises the no-Cancel prompt response and a positive-only action counter; it is not a new full namespace-drag UAT claim.

## Rendering and regression checks

All eight complete before/after dialog screenshots compare with **zero differing pixels**, recorded in `art-unchanged.json`. The lifecycle property introduces no artwork or geometry change.

The existing reusable CommonDialog check was copied unchanged into the private fixture tree and run against the pinned candidate at800×600 and1280×720. Both runs pass native-reference Open/Save frame regions, close prompt, navigation, filter and overwrite behavior. Loaded source path/hash are recorded in `existing-*/source.json`; source identity is asserted rather than silently importing the live working tree.

These checks reuse the existing native-notepad reference corpus. Matching independently sealed classic and Plus CommonDialog profile references were not identified for this task; no fresh original VMs were operated and no cross-profile acceptance is inherited. This one-property change does not claim to complete general dialog fidelity.

## Scope and remaining limits

No new runtime package, architecture requirement, private asset or service is introduced. The automatic-arrange v2 candidate remains separate and unchanged. This central fix governs dialogs using run_dialog; modeless sheets or raw GTK run calls outside the helper are not automatically covered. Existing focus-return and application-wide modality policies are unchanged. Root owns integration and actual guest validation.
