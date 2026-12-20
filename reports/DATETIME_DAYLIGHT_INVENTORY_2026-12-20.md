# Date/Time daylight availability: native inventory

This is reference discovery, not delivered Win95LX behavior or applet acceptance.

The native probe selected all52 time-zone entries using Home then Down in each
prepared OSR2.5 classic, IE4 and IE4+Plus95 reference. It recorded the actual
ComboBox selection/text, checkbox IsWindowEnabled/BM_GETCHECK, child bounds,
styles/fonts, OS/component versions, palette and matching framebuffer per state.
All156 states completed. Each profile had26 enabled and26 disabled daylight
checkbox states. The check value remained1 for every state: availability must
not erase the global automatic-daylight preference.

An independent join against the original START.REG TZI structures found zero
availability mismatches across156 states. Availability matched both transition
months being nonzero (SYSTEMTIME months at byte offsets14 and30 of the44-byte
TZI). This describes original UI availability, not valid modern transition rules.
Linux must retain current ZoneInfo rules for actual time conversion.

Evidence: `private/datetime-theme-20261220/native-daylight11/registry-ui-comparison.json`; reproducible
`analyze.py`, source/build receipts and per-profile capture receipts are adjacent.
Each native lease restored its saved framebuffer with0 different pixels,
identical mounted-media identities and a running final VM. The user's Linux VM
was untouched. Screenshots show disabled checked artwork; disabled unchecked,
contrasting color vectors, activation/mnemonics and full Tab ordering still need
qualification before implementation. The sweep reused the located Date/Time
window; it does not prove fresh-dialog calendar/clock initialization.

The existing6 DateTime model tests passed unchanged; they do not cover this
missing availability rule. No performance or runtime acceptance claim is made.
Next: qualify disabled artwork and unchecked preference retention, stage the
source-bound capability metadata, then implement disabled hit/key/Tab handling
without clearing the preference and validate actual Linux effects/rollback.
