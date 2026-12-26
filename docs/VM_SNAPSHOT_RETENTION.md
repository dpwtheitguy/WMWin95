# VM snapshot retention

User direction, 26 December 2026: Git and reproducible rebuild tooling are the
software system of record. VM snapshots are short-term recovery aids.

Keep at most three persistent checkpoints per development/reference image:
a useful bootable baseline, a validated milestone/configuration and the latest
recovery point. Fewer are fine. Record their names, source commits, hardware and
reference configuration. Do not create permanent checkpoints for every capture
or small code iteration. Existing two-checkpoint Clock QA and snapshot-free Office
images need no pruning solely to satisfy this limit. Prefer clean-shutdown,
disk-only checkpoints for persistent Linux milestones when RAM restoration is
unnecessary; reserve live-RAM checkpoints for recovery that actually needs them.

A capture can temporarily exceed that budget while its recovery checkpoint is
needed. After framebuffer/media restoration and running-state verification,
remove that run's exact disposable checkpoint and log its removal. If recovery
is incomplete or uncertain, retain it and document recovery pending. Keep
screenshots, hashes, metadata and private media; those are separate evidence.
Never silently delete another run's checkpoint to make room.

Git does not replace licensed installation media, private assets, guest data or
configuration that has not been exported. Preserve those separately. New software
milestones should record the committed source and setup/dependency manifests.

## Explicit offline pruning

`tools/prune_vm_snapshots.py` requires an explicit plan with the complete current
qemu-img info record and exact retained IDs. Without `--apply` it only describes
the plan. It refuses changed image inventories, ambiguous IDs, empty retention,
more than three retained snapshots, redirected paths and backing-chain images.
Use stopped VMs; keep QEMU's exclusive image locks enabled.

Before mutation, the tool checks the image, creates a temporary current-state
QCOW2 copy, and verifies sector contents with qemu-img compare. Snapshot deletion
passes discard requests through so freed clusters become sparse holes. It then
checks retained metadata and image consistency and compares current disk contents
again. Only after success is its own temporary copy removed. A failure retains
that copy and the operation journal; inspect them before any retry. The safety
copy intentionally does not preserve the snapshot history selected for deletion.

Allocated usage (`du`, filesystem free space, qemu-img actual-size) measures the
space reclaimed. A sparse QCOW2 file's apparent length may remain large.
Do not replace the image with a plain conversion to shrink its displayed length:
that would discard the checkpoints being retained.

The tool uses existing developer qemu-utils and Python's standard library. It is
not a guest runtime requirement or an applet installation action.
