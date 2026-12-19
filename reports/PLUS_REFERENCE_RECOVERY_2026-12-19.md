# Plus reference interruption — 19 December 2026

The host kernel recorded a QEMU i386 segmentation fault during the R10 wallpaper probe. The host initially retained two states. A third flushed state was subsequently recovered read-only from the owned QA floppy image; wallpaper Apply effects remain unaccepted. The probe wrapper's143 exit is not a proven QEMU process exit code. No cause has been established.

The visible reference was relaunched paused using its recorded configuration, then restored from its owned pre-probe checkpoint. Media identity and running state are verified. The first restored framebuffer differs by58 cursor pixels in bounds[162,3,170,19]; every other pixel matches. Full-frame restoration acceptance remains held. A reversible pointer redraw did not resolve it. Further Plus input is paused while offline implementation and evidence review continue. The development VM and other references were unaffected.

Private recovery packet: `private/plus-reference-recovery-20261219`, including kernel evidence, process/configuration receipts, media comparison and `restoration-compared.json`. Interrupted R10 evidence remains in `private/theme-wallpaper-apply-r10-20261219`. No replacement reference baseline was fabricated.


The recovered S2 records the restricted component mask, an enabled owner and Apply button, baseline colors and empty classic wallpaper. No S3 or completion record exists, so it cannot establish whether Apply executed. The QA image hash is unchanged before/after read-only extraction. Receipt `private/theme-wallpaper-apply-r10-20261219/s2-recovery-receipt.json`, SHA256 `5cf07e153d904b3febd0342b8688d74371d975f0ebe4b30e1d45b522803f2363`. Offline source review found unsafe guest probe buffer/API handling that warrants replacement, but no established host crash cause.
