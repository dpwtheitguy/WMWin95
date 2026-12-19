# Themes window-icon source checkpoint

Screen saver preview remains parked at the user’s request. Saved implementation is a1a1539; the handoff is SCREENSAVER_PREVIEW_PARKED_2026-12-19.md. Themes remains incomplete; c323919 is the latest tested toolbar/address color implementation. The visible user VM remains V27.

## New native finding

A small authored Win32 probe queries WM_GETICON and class icons, draws the actual window HICON with DrawIconEx, and records only named icon-related registry values. Both prepared OSR2.5 IE4 and Plus references report 16×16 small icons, 32×32 large icons, 96 dpi, 8-bit depth and LCID1033. Both actual caption images match their own drawn HICON exactly at screen coordinate (106,70), with a window at (100,65). This is equal placement, not evidence for a universal one-pixel geometry correction.

Their HICON artwork differs. On a white background, the prepared Plus HICON matches the current my-computer-16.png at its existing internal coordinates (0 differing pixels); the prepared IE4 HICON matches that PNG shifted left one pixel (0 differing pixels with white fill). Unshifted IE4 differs at100 pixels. The queried My Computer DefaultIcon is C:\WINDOWS\SYSTEM\cool.dll,16 on Plus and C:\WINDOWS\Explorer.exe,0 on IE4; Shell Icon BPP is16 on Plus and absent on IE4. These values establish different prepared reference conditions, not which setting caused the window artwork difference. Do not attribute it to Plus installation alone or move every icon globally.

Evidence is private/window-icon-source-20261219/{plus-inspect2,ie4-inspect1}: authored source, cross-build identity, binary, raw DrawIconEx BMPs, screenshot, metadata, media identity, checkpoint and restore records. comparison.json and caption-placement.json contain the independent pixel checks; sealed-evidence.json hashes the packet. Each reference restored0 framebuffer pixels, identical media and running status. plus-inspect1 contains only a source copy from an aborted pre-build attempt and is not acceptance evidence. The first build failed because the CRT-free probe referenced memset; a bounded local implementation corrected the probe before either accepted session.

## Next Themes work

Use the measured source/placement distinction to qualify profile-specific window and address artwork without changing desktop theme ownership. Then finish visible candidate input and reviewed release delivery, applied fonts/metrics, wallpaper and complete theme workflow/persistence comparisons. Existing207 tests,22 named native band gates and13-preset guest runs are documented in THEME_EXPLORER_BANDS_2026-12-19.md; they do not establish complete Themes parity. RTM/SP1/OSR1 remain not_tested. No additional screen saver preview work or candidate activation was performed for this checkpoint.
