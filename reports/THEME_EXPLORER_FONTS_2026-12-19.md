# Themes: original Explorer/control font extension

Themes remains incomplete. Screen saver preview is deferred. This stage fixes the font foundation needed by the live layout producer; it does not activate a new user VM release or accept full Explorer theming.

## Delivered

Twelve measured logical font requests extend the existing53-record atlas to65records:61 identified font requests and four preserved stock entries. The53 original rows, glyph files and label data remain unchanged. The runtime reader accepts the independently qualified catalog SHA256 `a183b36b6cb3c92b34178ff172471c4e43c55e948f2866318c6b0144def224ad`; older catalogs remain supported.

New requests, all normal logical weight400: Book Antiqua−13; Century Gothic−11; Calisto MT−11; Copperplate Gothic Bold−15/−11; Abadi MT Condensed Light−16/−11; Lucida Handwriting−13; Lucida Sans−12; Comic Sans MS−11; News Gothic MT−16; MS Sans Serif−16. These are logical LOGFONT sizes, not cell heights. The list includes anticipated customization variants; native control ownership is not inferred from their availability.

The two observed header defects are corrected in the staged catalog: MS Sans Serif−16 has native20px cells and59px Address width (old fallback19/55); Century Gothic−11 has16px cells (old fallback13). The actual FontLibrary/Painter previously matched4/42 native font regions and differed at5,891pixels; the extended catalog matches42/42 with zero differences.

## Independent original evidence

The final authored probe captured original character glyphs, complete-string masks, placement operations in1-bit and32-bit DIBs, and an on-screen8-bit sample grid. All32 test strings together cover every printable ASCII character. The normal Lucida Sans request exposed another defect: single-character extent/GetCharWidth advances did not reproduce whole-string placement. For example, the old advances total92px for Inactive Window versus the native96px. Measured GetCharacterPlacement advances are consistent per character across all32strings and both DIB contexts, and reproduce the complete strings; no label-specific offset is introduced.

Final acceptance uses three independent prepared OSR2.5 configurations under `private/theme-explorer-font-extension-20261219/{classic,ie4,plus}-fonts4/`. Plus supplies all12faces; Classic and IE4 independently qualify MS Sans Serif−16. Substituted/unavailable Plus fonts in those other profiles are not accepted. Each final run restores0pixels, equal media and running status. Earlier fonts1/2/3 diagnostic exports remain preserved; their raw single-character vectors are not silently treated as qualified. The public authored C probe rebuilds byte-identically to all three final binaries (`public-reproduction.json`). No Microsoft source, font files or original screenshots are committed.

The device conditions are96dpi,8bpp,en-US1033,OS4.0.1111,GDI32/USER32 4.0.0.950. RTM, retail SP1 and OSR1 remain not_tested. This does not establish other DPI, smoothing, non-ASCII shaping or whole-control ownership.

## Results

- 448 complete-string masks match:12 Plus faces plus two independently checked MS Sans Serif profile cases,32strings each,400×48 pixels. All8,601,600 compared pixels match.
- 42 on-screen native regions match,252×28 each,296,352 compared pixels. The actual runtime FontLibrary/Painter reproduces them on the host and from normal guest UID1001; this is offscreen guest rendering, not GTK/input or full-applet acceptance.
- 420 selected unit tests pass, including six new placement completeness/device-context/extent guards and existing font-reader, asset-cache and dependency tests. Only the affected gates ran; the full check-ui target did not.
- `make check-explorer-control-fonts` replays the frozen source and staged font assets. Warm drawing performs no Python file reads.
- The atlas parser's warm-cache host median rises6.52→9.10ms across seven samples as identified requests increase49→61. This is startup parsing, not click latency. The guest service took3.02s including process startup, file hashing and42 comparisons.

The first guest fixture used an output location rejected by the checker’s private-directory policy; it exited2 before rendering and preserved all preferences. The corrected fixture passes. A first comparison montage mixed RGB separator pixels with an RGBA writer; decoding caught the malformed output and it is preserved as rejected. The corrected montage was decoded and visually inspected. Neither tooling error is counted as a product font defect.

## Reproduction and setup

`dev/build_explorer_font_probe.py` rebuilds the API-only authored probe without starting a VM. Native execution still requires owned references, a checkpoint and verified restoration. `tools/stage_explorer_control_fonts.py --assets BASE --reference-root CHECKOUT --output NEW_PRIVATE_DIR` verifies the pinned native inputs, complete base-atlas inventory, full-label/framebuffer agreement and profile identity before atomically publishing an extended atlas. It preserves all base rows/files and rejects duplicate font identities or mutated sources. `dev/check_explorer_font_runtime.py` exercises the actual runtime reader/painter. `config/explorer-control-fonts-reference.json` pins the evidence and coverage.

Installer dependencies record the12 new private glyph inputs under the existing single atlas owner. Runtime package lists are unchanged; no new architecture or service is introduced. The standalone setup/developer stager is delivered; automatic factory wiring and full-image delivery remain open. Font preparation must never run from an applet click.

Guest kit:197 source files,406 font-only QA asset files,614 archive members, SHA256 `529cd519a28d9a6ece1f12d057ca602aea76a44c5c7237456dfe20b60a472cab`. The kit explicitly normalizes file modes to0644; source/data contents match the host artifact, while inventory hashes reflect those mode changes (`guest-mode-normalization.json`). Guest source inventory SHA256 `70438593652f42e1d15f8d906332cf5c5edaa636c98a387e477aa5bb3bb306be`; guest assets `a7aeadf066bb14733f9363afda30f5cb910973a5dd9594198b45644c99c2310f`. Evidence archive SHA256 `3290b7845446b39af374723750c2ba4a9da0c5856225c949c722574300458b20`. The19 currently present user JSON preference bytes/modes and release V27 (`4f240a1e2b87ff2a`) remain unchanged. Historical12-file preference baselines are not substituted for the current user state.

## Next integration

Measure actual header/menu/toolbar/address/status ownership for all13 presets, especially italic-caption variants, before binding a general policy. Preserve native menu italics: the Golden Era menubar GetFont record is italic, while its header is regular. The candidate regular-font inventory is not a rule to strip every control's style. Prepare the live font/wrapping producer, connect caption/client/icon-palette allocations, and migrate address/menu/status drawing plus input targets together. Full-window pixels, real pointer/keyboard input, actual Apply/Cancel, failure recovery and persistence still gate applet completion and VM promotion.
