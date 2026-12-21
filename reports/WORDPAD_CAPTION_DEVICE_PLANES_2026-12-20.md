# WordPad caption device-plane discovery — 20 December 2026

Product parity remains incomplete. This iteration changes the measurement tools
and records native evidence; it does not change the runtime renderer, publish a
VM build, or reduce the prior9068-pixel canonical WordPad remainder.

Private root: `private/wordpad-current-20261220/`.

## Scope and reproducibility

`native-icon-indexed-grid1` exports loaded target-size and retained birth-size
color/mask planes through GetIconInfo/GetDIBits32. Its Plus four-state experiment
completed, restored0 framebuffer pixels and identical media, and resumed running.
The earlier byte guard checks the original embedded resources before compilation.
The capture source, exact compiled source/binary, external source resources,
fixture values, framebuffer and metadata identities remain in the packet.

The metadata records OS/component versions,800×600/8bpp/96dpi/en-US, controlled
18/20px icon metrics,600×411 WordPad position80,65,focus/selection and existing/fresh
lifetimes. These are controlled raw metric/palette changes, not a Themes Apply
workflow or acceptance of another release. RTM/SP1/OSR1 remain not_tested.

## Color readback trap and correction

The GetDIBits32 RGB exports do not directly match opaque displayed pixels. In the
Plus four-state comparison, target exports differ153/153/70/70opaque pixels;
retained exports differ42/153/116/70. Do not infer the creation resampler from
those unqualified RGB values or call a failed color-model fit a kernel result.
The binary black/white mask does not have that color ambiguity. A follow-up
applied the native DAC component conversion to the GetDIBits RGB exports: all8
opaque regions then matched exactly. GetDIBits itself is not shown defective;
the missing display conversion caused the false mismatches. Preserve both
`plane-frame-check1.json` and `plane-frame-dac-check1.json`. RGB alone still does
not identify the device indices needed for XOR fringe composition.

`native-icon-raw-grid1` additionally exports bounded GetBitmapBits8 packets and
all256 GetSystemPaletteEntries. These remain device indices, not RGB. Conversion
through the physical palette also requires the separately measured reference
DAC component conversion (`native_256_component`); for example paletteRGB
139,101,92 displays136,103,95. Ignoring this conversion reproduces the same false
opaque failures. Top-down scanlines match; the reversed-row control fails.

For each independently captured classic, IE4 and Plus packet, all8 loaded/retained icon regions are exact:2320opaque
pixels, then2896complete pixels including transparent/XOR fringe. Each full
comparison uses the captured mask and8-bit SRCAND/SRCINVERT before resolving the
physical palette. Background index is required to be unique from an independent
uncovered background pixel; it is not selected by minimizing icon differences.
Across the three profiles that is24 regions/8688complete pixels,0differences.
Each four-state packet completed, restored0framebuffer pixels and identical media,
and resumed running. This proves the native packet interpretation, not a Linux
creation algorithm. Separate analysis outputs are
`classic-rawgrid1-raw-analysis1.json`, `ie4-rawgrid1-raw-analysis1.json` and
`plus-rawgrid1-raw-analysis1.json` in `native-icon-raw-grid1/`.

`analyze-icon-raw1.py` validates complete state and exact restoration receipts,
checks metadata/framebuffer pins, parses raw packets with the public helper,
and rejects nonzero opaque or full-region differences. Raw packet digests and
per-region outcomes are retained in `raw-analysis1.json`. A premature analysis
attempt rejected the still-missing restoration receipt; it was rerun only after
the live capture process completed its recovery.

## Reusable tooling and negative cases

`tools/native_bitmap_probe.py` reads only this bounded private packet contract:
six little-endian DWORDs,256 PALETTEENTRY records and top-down device scanlines.
It validates dimensions/depth/count/stride/byte count and strips scanline padding.
It requires an explicit immutable256-entry component map for RGB resolution.
It does not parse arbitrary BMPs or establish arbitrary GDI bitmap orientation.

Four unit methods pass. Asymmetric padded rows test orientation/padding, a
nonidentity map detects omitted physical conversion, malformed/truncated/trailing
and mutable packets fail, and unsupported geometry/depth/count/stride are rejected.
No runtime package, service, architecture or private product asset is added.

Nearest surjective sample-map discovery cannot match the raw color planes; mask
x maps constrain sampling, but repeated blank rows leave91/1820possible y maps.
Those masks therefore do not identify a unique full sampling rule. Further RGB,
mapped-RGB and numeric-index bilinear candidates also fail. These are rejected
discovery models, not a production implementation or passing test counts.
Modern Wine cursor/icon code was consulted as comparison context only:
https://github.com/wine-mirror/wine/blob/master/dlls/user32/cursoricon.c
No code was copied and its behavior does not establish native Win95 behavior.

Next: qualify the source-to-device creation transform against these exact planes,
including birth/current palettes. Use generated constant-color and step-edge
source probes to distinguish creation-time palette conversion from sampling;
do not repeat arbitrary filter searches without discriminating evidence. Then
test the Linux consumer at both guest
sizes and all prescribed presets. Do not substitute a screenshot or merely
closer image. Keep classic/IE4/Plus results separate and require final physical
input, whole-window and release gates.
