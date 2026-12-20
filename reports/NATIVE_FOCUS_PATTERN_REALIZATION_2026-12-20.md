# Native focus pattern realization: measured environment/history dependency

This investigation does not accept a runtime focus renderer or identify a
Windows component feature. Preserve the existing failed gates.

## Reproduced observations

Private evidence lives under private/datetime-theme-20261220.
`focus-operation-verification20.json` checks45 source/build/metadata/image-bound
native frames from native-focus15/16/17,plus exact restoration of12 leases
(including3 failed mode-request probes). All use prepared OSR2.5 configurations,
800×600×8,96dpi,English1033. This does not establish RTM/OSR1 behavior.

The probes compare the actual checkbox with a separate visible test panel:
DrawFocusRect;an explicit8×8 monochrome CreatePatternBrush/PATINVERT;stock gray
brush operations;different DC text/background colors;forced brush unrealization;
monochrome bitmap BitBlt;and a1bpp DIB pattern brush. Native bitmap readback is
16 bytes,5555aaaa5555aaaa5555aaaa5555aaaa,8×8,1 plane,1bpp in all measured states.

- Classic/IE4 show solid focus and explicit monochrome PATINVERT output in these
  tests. Their ordinary monochrome BitBlt shows the checkerboard correctly.
- In the Plus probe's initial measured state,focus is also solid. After unchanged
  system colors are reapplied,the focus and independent pattern operations become
  dotted. This transition appears in three probe traces. GetSysColor values and
  all256 device palette entries/flags remain byte-identical across the transition.
- All three report Cirrus Logic,pnpdrvr.drv,registered cirrus.drv/cirrus.vxd,
  driver version4.3.0.2030,GDI/USER version4.0.0.950,and the same recorded device
  caps/palette-use setting. Equal reported versions do not prove equal binaries.

Native-focus17 records the restricted display-driver registry fields. Native
15/16/17 preserve actual checkbox focus100,component versions,fonts,colors,
palette and helper operations. The harness may reuse an existing property sheet
and creates a hidden focus helper before its initial state. These are controlled
probe states,not proof of fresh-boot or untouched default application behavior.

The evidence points to an operation/environment/history dependency beyond a
checkbox-specific style. It does not establish whether the cause is in GDI,
the display driver,emulation,cached realization or another state. A rule such as
"Plus installs dotted focus" cannot explain both observed states in that same
configuration. No such runtime rule was added.

## Failed mode request and restored state

Native-focus18's constructed800×600×16 CDS_TEST request was rejected in each
reference before switching modes. This is not proof the hardware/driver lacks
16bit support:enumerate actual DEVMODE records and preserve the native return code
before retrying. The helper's old error label16bit-mode-unavailable is narrower
than that distinction;do not reuse it as a product capability classification.
All3 checkpoints restored0 differing pixels,unchanged mounted media and running
VMs. All other9 completed investigation leases restored likewise. Native19's
separate mnemonic probe adds3 more verified exact restorations.

## Guard and next work

Before accepting focus/XOR regions,record actual raster-operation samples and
color-application/activation history as well as OS/components,depth,fonts and
palette. Test stored monochrome bits separately from displayed brush output.
An unchanged RGB palette does not prove an unchanged realization. Keep complete
failed captures;do not mask focus borders or average configurations together.

Next:enumerate the native supported mode records,then qualify a fresh controlled
sheet and graphics initialization/software path under a reversible checkpoint.
Review any existing profile-only focus defaults in their exact accepted capture
conditions;do not revoke narrow prior evidence or broaden it to an untested
startup/history state. Runtime focused-checkbox acceptance remains held.
