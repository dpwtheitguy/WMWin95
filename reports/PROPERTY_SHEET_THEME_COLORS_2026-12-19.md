# Prepared property-sheet theme colors — incomplete candidate

The Add/Remove Programs body now uses source-bound system-color roles instead of repainting the captured stock-gray frame. The shared PropertySheet path prepares a complete frame set outside painting, publishes groups only after successful preparation, and releases surfaces on destruction. Unregistered consumers keep their original frames and are not claimed themed. Profile-specific frame selection occurs before registration.

Independent native OSR2.5 classic, IE4 Desktop Update and Plus captures provide two distinct canonical color vectors per role and stock baselines. The producer rejects ambiguous vectors, changed input hashes, mismatched capture conditions and dimensions. Unknown pixels remain fixed. Across all three references, the native owner-drawn 11px Windows Setup checkboxes are exactly unchanged in stock and both vectors; their original black/white artwork is intentionally preserved. This is not permission to apply that exception to generic checkboxes.

## Evidence and tests

Private native source packet: `private/addremove-theme-20261219`, runs5 and7. Restored framebuffers and media match originals. Configuration pins capture, metadata, executable and original CPL identities. All references are OSR2.5 configurations, not independent RTM/OSR1 releases.

Latest isolated candidate: `private/property-sheet-theme-20261219/qa5-source.tar`; source inventory `source-normalized.json`. Guest root `/opt/win95lx/qa/property-sheet-themes5-20261219`. Complete frozen source and asset inventories plus inherited bundle provenance were checked before execution. Asset set is the earlier qualified QA3 bundle, not the subsequently regenerated host catalogue; those newer producer facts must be reconciled before release.

Guest evidence archive SHA256 `f497cd5bf03d1fd8c3870f5f9a606ea78f91aad0d3e9b6efcc412448463fedd8`, at `private/property-sheet-theme-20261219/qa5-evidence.tar`. Each 800x600 and1280x720 child passes36 measured body/intro regions across3 profiles ×2 vectors ×3 tabs:152,280 pixels and0 differences per size. Each produces18 full-window screenshots. The1280 case compares fixed control regions to800-native references; it does not establish a native1280 full-window comparison. Actual UID1001, owned X11 server, actual focus owner, root-window readback and controlled real ThemeController Apply are recorded. An empty read-only component catalogue isolates rendering; no install/removal functionality is accepted from this fixture.

Earlier QA3 passed36 regions at800 with evidence archive SHA256 `b5d81b54240b27bdd9af2be961e0904b37c2cb5a3ad87d8b35d79cea1e521195`. QA4 was rejected before launch because source modes differed from its manifest. QA5 first used an unsupported1280x800 fixture option; its failed command is preserved. The corrected separate1280x720 command passes, without erasing that failure.

15 new tests pass:11 prepared-frame contracts and4 producer guards. They exercise warm draws with file reads/preparation forbidden, surface reuse, palette updates, fixed pixels, atomic group failure, destruction, exact source binding, bounded compressed data, ambiguous vectors, native dimensions and hardlink-safe replacement. All31 Add/Remove tests and13 bundle-inventory tests pass. Theme consumer registration audit passes33/33; registration is not visual acceptance.

## Remaining release gates

This is not deployed; visible VM remains V38. The whole applet remains incomplete: full-window differences, unknown pixels, list focus raster, child dialogs, all13 presets plus stock/custom contrasts, fonts/metrics, open/fresh/reopened states, physical keyboard/pointer behavior, pending-state preservation and guest performance remain open. Date/Time and WordPad require independent consumer corrections; this does not accept them. RTM, retailSP1 and OSR1 remain not_tested. Reconcile the latest producer catalogue and external bundle inventory and rerun complete validation before any publication. No whole-OS performance or scaling completion is claimed.
