# Historical Regional roster delivery

Guest release `b715036645a8f032` extends the Regional selector to the measured 50 installed locales of the English OSR2.5 references. It includes historical currency/number/date/time defaults and enumerated format choices. Existing saved legacy labels and custom values are preserved rather than silently migrated. This changes application formatting conventions, not host language packs or keyboard layouts.

## Evidence

The integration source differs from release86d2d8dba180e40d in exactly four paths: apps/choice_dialog.py, apps/regional.py, control_panel/regional_preferences.py and new control_panel/regional_locales.py. The popup's default row limit remains12 for existing consumers; the Regional roster opts into the measured13-row list and proportional scrollbar. No package, native library, service or private artwork is added.

`private/regional-roster-delivery-20261218/integration-v2/accepted.json` records37 unit tests, ten physical suites at800×600/1280×720 and six anchored native comparisons. Every roster field and expanded list/scrollbar region is exact. Of60 full roster sheets,50 are exact; ten classic frames retain26 differing native-background pixels at the right frame. Numeric controls have126 exact field and48 exact popup comparisons, with120/126 full sheets exact; six differ by the measured13-pixel blinking caret. No full-sheet acceptance is inferred from control-region equality.

`dev/check_regional_formats.py` independently verifies9,786 number, currency, time, clock, date, abbreviated-name and enumerated-style outputs from three native API captures. Reference file hashes, count and per-profile paths are pinned in config/regional-format-reference.json; originals remain private. The check passes against the assembled source (`native-format-hook-v2/report.json`). It is retained under make check-cpl-parity and make check-ui.

Actual guest screenshots show the expanded list and end navigation. A live historical preset test selected Indonesian and then Italian(Standard) through the list, committed by leaving the page and verified the persisted Italian currency L., zero fractional digits, empty monetary decimal separator and formatted `L. 123.456.789`. `guest-persistence-and-restore.log` records the actual persisted state and exact restoration of the original preferences SHA256 c274a1944cb68495358b9e1b582f4890b957293a3df17ae16a8f843e841dfbda. The intermediate screenshot named guest-italian-currency.png actually shows Indonesian Rp; its filename does not establish Italian acceptance. guest-historical-currency.png is the verified Italian state.

All157 installed source hashes match the candidate (`installed-audit.json`). Recovery checkpoint before-historical-locales-20261218 and working checkpoint regional-50-validated-20261218 are verified. Artifacts in this section are under private/regional-roster-delivery-20261218 unless stated otherwise.

## Incomplete scope

Regional is not complete: field mnemonics, several fixed-list keyboard actions, editable focus lifecycle, Time/Date geometry and sample-refresh behavior require further native gates and fixes. Consumer coverage beyond the tested formatter, Calculator and applet remains incomplete. The prepared classic, IE4 and Plus originals are OSR2.5 configurations; RTM/retail-SP1/OSR1/OSR2/OSR2.1 are not accepted by inheritance. Full Control Panel and functional-level parity remain open.

Retained public Control Panel hook passed all14 suites on this immutable source. A broad audit of the larger current working checkout ran1,798 unit tests with1,797 passing, one skipped and no errors/failures; this broader checkout includes separate drafts and is not an installed-source claim. Evidence: public-cpl-gate/accepted.json, unit-report.json and full-unit.log.
