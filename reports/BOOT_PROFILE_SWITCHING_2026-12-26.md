# Startup branding follows Desktop Enhancements

The same independent IE4/Plus preferences now select next-boot artwork:

| IE4 | Plus | Startup art |
| --- | --- | --- |
| Off | Off | Plain Windows 95 |
| On | Off | Windows 95 with Internet Explorer |
| Off | On | Windows 95 Plus! |
| On | On | Windows 95 Plus! |

Plus precedence is an explicit product rule. It does not claim Microsoft used
this exact independent component switch interface. Artwork is local private
material; none is committed into source control.

## Mechanism

The non-admin applet saves only its existing strict boolean settings document.
A setup-installed systemd path service reads the protected, bound user document,
selects only one of three preinstalled profiles and updates a fixed GRUB drop-in.
The GUI never calls a package installer, update-initramfs or update-grub. The
service reports success against the exact settings hash; options Help distinguishes
ready, pending, failed and absent setup. Failed GRUB updates restore the prior
configuration and record recovery status. Stale input triggers bounded retry.

Setup installs all three assets into initramfs once. An init-top script selects
the prepared profile from an allowlisted kernel argument before Plymouth starts.
Changing a checkbox regenerates the boot menu asynchronously, without rebuilding
the initramfs. This avoids assuming an unavailable Plymouth script API. Runtime
Image/Sprite scripting uses the existing [Plymouth scripting API](https://wiki.freedesktop.org/Software/Plymouth/Scripts/).

## Passed

* Six unit tests: all four mappings, fixed command arguments, file ownership/mode
  and symlink rejection, unchanged profile avoids regeneration, failure rollback,
  and stale-settings detection. Zero failures.
* Isolated KVM setup installed all three profiles and selector into initramfs;
  package versions, source and asset hashes, original theme backup and setup logs
  are retained. No dependencies were installed from an applet handler.
* Ordinary non-admin Run → Add/Remove Programs → Desktop Enhancements pointer
  changes reached the root path service, with matching settings/status hashes.
* Three actual QA reboots displayed plain Windows 95, Internet Explorer and
  Plus! respectively, returning to the desktop. Settings, service hashes and
  kernel argument readbacks are preserved. IE animation produced multiple
  distinct ribbon phases. Classic/Plus animation remains incomplete.

## Failed / remaining

Classic and Plus currently have a static loading ribbon; IE retains20 captured
phases. Full original animation parity is not accepted. Early firmware/GRUB/kernel
text can still be visible before Plymouth; complete boot-immersion parity remains
open. Integration is GRUB/initramfs/Plymouth specific, not accepted for other boot
loaders. No native RTM/OSR1 release acceptance is inferred from a logo capture.

One IE capture attempt ran after the pointer helper failed to connect using an
incorrect script-relative path. It captured classic again and is explicitly
rejected as IE evidence. The corrected attempt checks saved/service profile first.

## Evidence

Private root: `private/boot-profiles-20261226/` in the main project; guarded guest
maintenance logs: `private/clock-vm-20261220/boot-*.log`. Disposable original splash
capture, original IO.SYS and Plus LOGO.SYS hashes, staged profile provenance,
unit logs and actual reboot frames are retained separately. QEMU641-pixel modes
contain row padding; private contact previews explicitly normalize that padding,
without changing original raw frames. Main browser-owned VM is not modified.

## Main VM delivery

Passed: deployed exact V7 source/assets to `desktop-levels-9164f77-v7`, installed
the boot helper and rebooted the visible main VM. Kernel selects Plus and normal
Run `control appwiz.cpl` opened Add/Remove; pointer selection opens Desktop
Enhancements. Both flags remain enabled for user tests. Previous browser28
release retained, browser hooks preserved. Evidence: private/desktop-levels-main-20261226/.
Initial staging stopped on eight asset file-mode mismatches caused by safe local
archive extraction stripping write bits. Content hashes were unchanged; original
archive modes were used for the external inventory and complete source/art
verification then passed before promotion. This was a staging failure, not a
feature pass.
