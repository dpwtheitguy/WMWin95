# Original desktop menu: movement and first outside click

Two independent native batches completed in the prepared classic and IE4 OSR2.5 references. **Movement alone left the desktop menu visible in all six cases. Movement followed by one primary click closed it and delivered exactly one button action in all six click cases.** No implementation or development VM was changed.

## Procedure and evidence

`private/native-desktop-replay-20261218/probe.c` creates an ordinary Win32 target window in its own process, distinct from Explorer. Its standard BUTTON control exists before any desktop input and counts WM_LBUTTONDOWN, WM_LBUTTONUP and BN_CLICKED independently. The button rectangle is `[549,103,65,35]`; its center is `[581,120]`. Other ordinary windows are temporarily hidden inside a recovery snapshot. The desktop secondary click is at `[400,250]`.

For each case, the probe resets the counter, activates the existing target, moves to blank desktop, injects logical-secondary down, waits60ms and injects secondary up. It then requests either no additional delay,20ms or25ms, moves onto the target with SetCursorPos, and optionally injects one logical-primary down/up pair. Both references report SM_SWAPBUTTON=0. Input is native Win32 mouse_event/SetCursorPos; QMP keyboard events only launch the probe. No QMP absolute mouse coordinates or test-driver events are used to implement any product behavior.

Raw QPC values, measured elapsed times, menu visibility/bounds and all target counters are preserved in each profile's `measured.json`. Every case has its own actual screenshot. Source/binary copies and hashes are sealed with the profile receipt. QueryPerformanceFrequency is1193180Hz in both references.

## Results

Elapsed values below run from the QPC sample immediately after secondary-up API return to the sample after SetCursorPos returns. They include API blocking and scheduling. Requested zero means **no intentional wait**, not a measured zero delay.

| Profile | Requested delay | Move-only elapsed | Move+click elapsed | Move-only menu | Click outcome |
| --- | ---: | ---: | ---: | --- | --- |
| Classic | 0ms | 13.336ms | 13.234ms | Visible | Closed;1press,1release,1click |
| Classic | 20ms | 27.465ms | 27.306ms | Visible | Closed;1press,1release,1click |
| Classic | 25ms | 27.353ms | 27.427ms | Visible | Closed;1press,1release,1click |
| IE4 | 0ms | 0.103ms | 20.026ms | Visible | Closed;1press,1release,1click |
| IE4 | 20ms | 27.292ms | 28.008ms | Visible | Closed;1press,1release,1click |
| IE4 | 25ms | 27.258ms | 27.423ms | Visible | Closed;1press,1release,1click |

The primary down/up pair follows movement API completion within approximately0.442–0.450ms in the click cases. All click cases finish with the target foreground; move-only cases leave it inactive. There were no target button presses/releases/actions in move-only cases.

Classic move-only popups remain at `[400,250,118,135]`. IE4 delayed move-only popups remain at `[400,250,121,187]`. In the0.103ms IE4 movement-only case, the desktop menu instead appears at the new pointer location `[581,120,121,187]`, overlapping the other window. That actual screenshot is `ie4/case0.png`; it must not be silently treated as a menu suppressed by movement.

## Mapping and timing limits

Menu visibility is explicitly sampled after the probe's350ms settling wait. Mapping onset was **not** instrumented. The screenshots are copied during a subsequent2200ms observation hold, before cleanup input. The measured QPC endpoints are API-completion samples, not proof of Explorer's event-dispatch or map timestamps. Do not classify any case as pre-map or post-map based only on requested0/20/25ms delays. In particular, no nearly-zero-release-to-primary-click case was demonstrated: the fastest measured click sequence begins after13.234ms in classic and20.026ms in IE4.

These observations contradict suppressing the eventual desktop menu merely because the pointer moved onto another window without clicking. They support one-action delivery for the actual measured click sequences. They do not independently accept a Linux stale-opening policy, unmeasured earlier clicks or another window-system implementation.

## Restoration

Unique verified snapshots:

- `desktop-replay-classic-20261218-385a4ca8`
- `desktop-replay-ie4-20261218-3027b3cf`.

The saved snapshot names were verified through QMP's snapshot inventory before input. Both original VMs were restored; `restore-diff.json` reports **zero differing framebuffer pixels** for each. Original floppy absence is restored and recorded. No previous snapshot name was reused, and all native VM leases are released. Prepared configurations are OSR2.5; no RTM, OSR1 or Plus acceptance is inferred.
