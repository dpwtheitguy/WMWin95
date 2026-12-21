# WordPad variable caption icon research and capture recovery

20 December 2026. Status: **native inventory/recovery progress;no new runtime
icon rendering accepted or deployed**. Runtime stays at the previously measured
16px icon implementation. Larger icons and complete WordPad parity remain open.

## Native observations that change the implementation plan

Twelve independent captures cover classic,IE4 and IE4+Plus prepared OSR2.5
references:two controlled NCM/color/icon-metric configurations,each with an
existing and fresh WordPad. The configurations reuse the sealed Leonardo
caption20 and Golden Era caption23 values through native SPI/SetSysColors;
this is **not** a Themes CPL Apply acceptance test. Each native capture records
OS4.0.1111,800×600,8bpp,96dpi,en-US,window600×411 at80,65,actual metrics and
component versions. These do not establish RTM/SP1/OSR1 acceptance.

`WM_GETICON(ICON_SMALL)` returns0 in all12 states. Nevertheless,the class small
handle is valid and has an actual18×18 or20×20,8bpp color bitmap with a matching
1bpp mask. Both the class and window big handles expose32×32 bitmaps. Querying
only the window small handle,as the earlier probe did,lost relevant information.
Dimensions alone still do not identify the caption's actual selected resource.

A second complete Plus capture exports bitmap planes. All four class-big
readbacks match original WordPad ICON1 and all four window-big readbacks match
ICON3,including masks:16 plane comparisons,zero differing pixels. Those belong
to GROUP_ICON128(application) and154(document),respectively. The original
document resources also reproduce the existing16px and32px asset PNGs,with
zero transparent XOR RGB in the original DIBs. Large/class and window/document
sources must not be conflated. **Class-small resource selection and the actual
caption resize path remain unaccepted.**

GetIconInfo/GetDIBits comparisons establish raw bitmap identity in this scoped
Plus capture. They do not replace the visible framebuffer color oracle;the
existing indexed-icon work already records GetDIBits/physical-palette pitfalls.
The rejected third packet additionally observes null direct-DefWindowProc small
handles and matching big handles,but is incomplete and supplies no acceptance.

Primary packets under `private/wordpad-current-20261220/`:

* `native-icon-source1/{classic,ie4,plus}-iconsource1/`:12 complete states,
  independently compiled probe,actual handle/bitmap metadata and restoration.
* `native-icon-source2/plus-iconplanes1/`:four complete states,24 exported
  color/mask BMPs;`icon-big-source-identities.json` pins the original source
  resource digests and eight two-plane comparisons.
* `icon-source-research-verification1/receipt.json`:frame/metadata hashes,
  environment/handle assertions,source/helper binding and restoration checks.

All three first-set VMs and the second Plus capture restore the before framebuffer
with zero differing pixels,matching media and running status. Recovery checkpoints
remain preserved. No user Win95LX desktop or Office95 development VM changed.

## Rejected rendering models

The unchanged sealed13-preset native packet provides independent actual caption
crops. The existing16px model matches all16 applicable existing/fresh icon crops.
Neither extending the shared16→20 nearest sampling path,nor ordinary16/32px
nearest/linear/box candidates establishes the18/20px behavior. The best fixed
nearest candidates still differ by649 pixels across the four18px states and1213
across the six20px states;filtered candidates also fail. Unknown physical palette
indices are rejected,never filled from reference pixels. These are discovery
models,**not thousands of passing tests** or a reason to publish a closer image.

Artifacts:`analyze-icon-sampling1.py`,`icon-sampling1.json`,the expanded
sampling2 pair,and the filter3 pair. No candidate entered product drawing.
Modern [Wine cursor/icon code](https://github.com/wine-mirror/wine/blob/master/dlls/user32/cursoricon.c)
was consulted as comparison research;it is not native Windows95 evidence and
no implementation was copied into the product.

Next:direct native caption-versus-DrawIconEx/LoadImage/CopyImage comparisons with
the document resource group,actual source dimensions and palette ownership.
Resolve source selection before a source-bound18/20px producer and native
framebuffer gate. The already qualified Explorer stretch primitive does not
automatically accept this WordPad path.

## Real interruption and correction to the capture workflow

The third diagnostic process became terminal with exit143 after three states,
without its normal recovery receipt. Its cause is unproven. The actual QMP state
still showed the owned floppy mounted. After acquiring that capture's lease,
the saved checkpoint was restored manually:zero differing framebuffer pixels,
matching media and running status. See
`native-icon-source3/plus-iconplanes1/restore-diff-manual.json`. Partial data and
the interruption frame remain preserved;this packet is not called complete.

New `dev/reference_capture_signals.py` lets TERM/INT unwind through a restoring
harness's existing finally. It latches repeated interruptions,ignores ordinary
signals during restoration,and restores the caller's handlers afterward. Install
before VM mutation and call begin_restore first in the existing recovery block.
It does not create/load snapshots,verify recovery or protect against SIGKILL,
host failure or a hung recovery call. Preserve a durable recovery journal and
an independent hard bound. Existing interactive CPL capture intentionally leaves
the final sheet visible and has not been silently changed to rollback.

Four unit methods pass,including real subprocess SIGTERM and SIGINT flows,
repeated signals while unwinding and restoring,actual recovery-artifact writes,
custom-handler restoration and rejected lifecycle misuse. Test receipt and
source digest:`icon-source-research-verification1/`.

The current helper was then exercised against the real Plus VM. A unique
checkpoint was created,the owned probe floppy mounted,and the harness
deliberately sent itself SIGTERM **before launching the probe**. Its finally
restored the checkpoint,framebuffer and media exactly and resumed the VM.
The expected CaptureInterrupted exit1 is not a failed recovery or a successful
icon capture. `native-icon-source4/plus-guardinterrupt2/` preserves the executed
helper,build,capture source and actual before/after receipts. This proves that
specific interrupted-mount rollback,not every interruption stage or profile.
The earlier guardinterrupt1 packet is retained separately.

The guarded fixture also bounds external media-copy operations. New restoring
harnesses should adopt the guard plus bounded I/O and independent verification;
do not assume this addition retrofits all older private scripts. No new runtime
package,service,architecture or private asset input is introduced. No product
performance or full-app acceptance claim follows from these developer tools.


## Creation size and palette lifetime: native API grid

`private/wordpad-current-20261220/native-icon-api-grid4/` preserves complete
four-state captures and independent analyses for classic, IE4 and Plus OSR2.5.
Each run restored its framebuffer with zero differing pixels, restored media,
and resumed running. Fifteen API cases were compared against the real WordPad
caption in each captured framebuffer, with matching backgrounds and recorded
18/20px icon metrics. These are native discovery comparisons, not Linux parity.

An icon loaded from the document resource at the target dimensions **when the
window was created**, then retained through the palette change, matches all
12 native caption crops exactly. Loading at the current target size matches
all fresh windows. For existing IE4/Plus windows it differs by115pixels at18px
and67 at20px; the classic configuration matches in those cases. Direct creation
from the independently checked original16px resource gives the same results.
Drawing an already-loaded16/32px icon at the target size and CopyImage variants
do not reproduce these captions. Keep these profile/lifetime differences;
this does not establish RTM, SP1 or OSR1 behavior.

The Linux implementation still needs a qualified creation-size conversion and
palette-lifetime path. This evidence rejects using an arbitrary nearest/filtered
resize of the existing rendered icon. It does not qualify a specific resampling
kernel or imply that Explorer's separate stretch primitive can be reused.

## Generated-payload corruption gate

The subsequent `native-icon-bitmap24-grid1` generator used a broad textual
window-size replacement that also changed embedded palette bytes. Its embedded
resource cases are rejected. The earlier grid3/grid4 payload audits pass against
resources independently extracted from the owned WORDPAD.EXE. The separate
on-disk24-bit BMP is byte-identical to an independent reconstruction, but that
alone does not accept an entire experiment.

`tools/check_embedded_bytes.py` checks the narrow generated decimal C array
format against independent payloads before compilation. Four unit methods pass:
external geometry edits preserve bytes; the actual same-length palette
corruption is detected; missing/duplicate/invalid declarations fail; swapped
payloads and ambiguous expectations fail. This is a source-byte guard, not a C
parser or compiled-program/native acceptance test. Compile the exact checked
source and bind the binary separately; never derive expected bytes from the
array under test.

The corrected private `native-icon-bitmap24-grid2` rebuilds all three arrays
from the independently pinned original resource and reconstructs the24-bit BMP
and AND mask. Its build runs the copied checker and records the checked source
and compiled binary identities. The failed build invoked from the source
worktree could not find the private cross-compiler; the subsequent build from
the private tooling root succeeded. Neither attempt changes runtime assets.
The corrected Plus native capture completed all four states, restored zero
framebuffer pixels and identical media, and resumed running. Its independent
analysis preserves the earlier positive result: birth-loaded target icons match
all four caption crops; direct original16px creation matches both fresh crops.
The24-bit resource conversion and24-bit bitmap/CreateIconIndirect cases still
fail, so neither is a qualified Linux conversion model. See
`native-icon-bitmap24-grid2/plus-bmpgrid2/` and `analysis1/result.json`.
The corrected experiment changes the next action, not product pixels: investigate
the indexed creation path rather than adopting the rejected24-bit conversion.
