# Control Panel surface transport — held development checkpoint

The test VM remains the accepted Edit releasea7ae65ddafb243c4. No surface-transport
candidate has been deployed or accepted as a whole applet. Current combined
private candidate: `private/cpl-surface-combined-v2-20261218/src`,169 files,
manifest SHA51281bfe965cc59c1553f71b4c7c59e03e111eae81beac40179b20ee7bdc7f02.
It combines the retained Keyboard/Fonts/Edit code, unused transfer receipt API
and P2r2 owner transport. All169 modes are0644; the164-file installed baseline
matches the actual SSH source readback. Source-scope receipt records11 changed
paths, including five new transport modules. No public runtime changes in this
checkpoint.

The existing shared canvas paints namespace windows behind native apps when
raised merely to activate Control Panel. The private fix gives each existing
model an independently bounded GTK surface and preserves its renderer and hits;
it does not replace the window manager or fork Thunar. Display receives explicit
owner routing rather than a global Root raise. Its resolution confirmation and
Browse/errors must remain local to Display while unrelated windows stay usable.

## Defects found and corrected privately

* The old native Computer fixture imported the dirty working tree after accepting
  a candidate path. Its prior P1 Computer receipts are unqualified. Correct imports
  revealed90 black pixels along a File popup's transparent top row; initializing
  the bounded backing to FACE fixes it. Actual pinned Computer12 regions at800
  and11 at1280 now match the retained native references exactly. No pixel mask.
* Repeated physical CP→Display→caption X left1→2→3 models strongly retained in
  extra_models. Map-removal ordering skipped the destroy callback's cleanup.
  Fixed successor retains zero models after the same sequence.
* Event-watch registration failure after a synchronous passive pointer grab,
  including a zero source ID, stranded the grab. The next physical click was
  lost and an independent XGrabPointer reported AlreadyGrabbed. Setup failure
  now closes the display/grab and normalizes the error for popup dismissal.
* A separate GTK/WM close bypassed the Python destroy override, leaking saver
  listeners and leaving focus on the server root. Actual destroy-signal cleanup
  is now idempotent; delete-event uses the normal measured close/focus route.
  Closing an inactive owner preserves an unrelated Notepad's X11 focus.

Original negatives remain private. The independent corrected-source tests also
check exact one-time mode rollback for focused timeout, background timeout,
owner destruction and WM delete during a modal trial. Mode/saver backends in
these tests are explicitly disposable; they do not accept real hardware effects.

## Current evidence and release hold

Combined169 passes14 namespace workflow groups and8 Display workflow groups at
both800×600 and1280×720; retained Computer12/11 native regions and normal System
menu127×117 are zero differences. The adapted filesystem Edit test passes71
physical checks and retains27 native comparisons at each size. IE4/Plus are
exact in the tested popup states; Classic cursor/anchor gaps remain separate.
The18 retained Regional/Keyboard control suites also pass on combined169 with
source unchanged; this does not cover all Control Panel applets.
Independent cleanup/watch/WM-close/timeout checks pass at both sizes with full
source inventory and actual module-origin verification.

Evidence: `private/cpl-surface-combined-v2-20261218/functional-levels-checks.json`,
`edit-first-{800,1280}.json`; `private/cpl-surface-independent-20261218/` negative,
r1/r2 and combine169 receipts; `private/cpl-surface-p2-r2-20261218/README.md`.
The first final r2 Display1280 attempt timed out before the confirmation after55s;
it is retained. The unchanged-source diagnostic rerun and later combined run
passed. Its cause remains unresolved; it is not reported as a product pass.

**Release is held for cross-window drag/drop, ghost placement and occlusion.**
Preliminary physical800px differential tests reproduce misrouting: dropping
onto B/Nested moves to B root; desktop folder and Recycle Bin targets instead
move to the desktop root. The source-only hit envelope omits those destination
icons; the original Root-painted ghost sits beneath independent windows.
Full source-verified differential fixtures and both-size repetitions against
the installed164-file model are underway; initial raw cases and the later
harness-only manifest error remain private. These are migration regressions,
not harmless applet completeness exclusions.
Fix and retest them before deployment. Embedded saver preview, complete DPI,
all Display controls/backend effects, default/native caller/task behavior and
unavailable release profiles remain separately unaccepted. Prepared classic,
IE4 andPlus references are OSR2.5 configurations, not RTM/OSR1 acceptance.
