# Control Panel activation audit

Confirmed on pinned `private/network-final-delivery-20261216/candidate/src`, using an owned800×600 Xvfb and physical XTest input. Both Network and Keyboard property sheets failed to take actual X11 keyboard focus or move above the other sheet when their visible caption or body was clicked. All four failures are recorded in `private/cpl-activation-20261216/baseline-unoccluded/cpl-results.json` and accompanying screenshots.

A bounded fixture installs a top-level,unclaimed Gtk.GestureMultiPress in CAPTURE phase,button0. It raises and focuses the window using the current event timestamp,retains an existing activation controller unchanged,and honors a current GTK grab belonging to another toplevel. It does not modify child controls or claim event sequences. All four caption/body cases then pass actual XGetInputFocus and XQueryTree stacking assertions. A real Network tab click executes its action exactly once; clicking the parent while a modal child holds the grab preserves the modal's X11 focus. Evidence: `private/cpl-activation-20261216/capture-gesture-modal/{cpl-results,additional-checks}.json`.

Proposed helper: `private/cpl-activation-20261216/click_activation.py`. Proposed integration: call `ensure_click_activation(window)` in Shell.launch_accessory immediately after build and before show. Already wrapped applications retain their existing controller through the no-op path. No production modules or VMs were modified by this audit. Actual deployed guest validation and broader applet/modal coverage remain required before general acceptance. The earlier child-event experiment is retained as rejected evidence; the proposed helper uses only one top-level capture controller.

Harness: `dev/check_cpl_activation.py`, `WIN95LX_CPL_ACTIVATION_PROBE=1` enables the bounded proposal. Without it,the harness records original failures. A mistaken initially occluded Keyboard body point was corrected; only the `*-unoccluded` and `capture-gesture-modal` artifacts support the four-case conclusion.

## Production candidate gate

The permanent harness now exercises the actual `win95lx.shell.window_activation.ensure_click_activation` installed by Shell.launch_accessory. It contains no experimental injection or probe environment switch. Against pinned `private/cpl-focus-delivery-20261216/src` (root's candidate atop eb44), owned800×600 and1280×720 runs pass all four unoccluded Network/Keyboard caption/body focus and stacking cases,existing-controller identity,one physical tab action exactly once,and modal-parent-click preserving actual modal X11 focus. These assertions are unconditional and fail the harness on regression. Sources are hash-recorded and verified unchanged during each run.

Fresh evidence: `private/cpl-activation-20261216/production-{800,1280}/{cpl-results,additional-checks,source-evidence}.json` and screenshots. Earlier probe artifacts describe discovery only. No runtime or VM changes were made by this agent; actual deployed guest validation remains a separate requirement.

## Deployed guest check

Root deployed release `8f80950494e2000e` and used QEMU's USB mouse input to alternate Network and Keyboard foreground ownership; active/inactive captions and occlusion are captured in `private/cpl-focus-delivery-20261216/actual-{keyboard,network}-front.png`. Network Control Panel icon launch and unchanged OK/Cancel preserve independent network state. This does not accept all CPLs or the separate Shell canvas layering issue documented in the sprint report. The probe switch described in the discovery history above no longer exists in the production harness.
