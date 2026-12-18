# Control Panel regression audit, 18 December 2026

A broad unit audit of the current checkout ran on an independently owned Xvfb with a disposable HOME and XDG directories. It did not use the host desktop or development guest.

Initial result: 1,760 tests run, two failures, one error and one skipped. Two stale Settings tests still required Control Panel to be the sole entry and omitted the implemented Taskbar caption's ellipsis. Existing native Settings evidence and the registered Printers/Taskbar routes confirm the retained three-entry contract. The Mouse pointer-tolerance fixture omitted GTK DrawingArea.set_tooltip_text, now called by the real motion handler. These were test maintenance defects; no runtime code was changed to hide a failure.

The Settings tests now assert the implemented native order and each specific launch action. The Mouse fixture supplies the real interface method. A new input-state regression additionally checks a disabled control's reason appears inside its target, clears exactly outside the boundary, and invokes no command.

Final result: **1,761 tests run, 1,760 passed, one skipped, zero errors/failures**; approximately14 seconds on the development host. Evidence: private/control-panel-unit-audit-20261218/recheck.log and report.json. Initial failure log is run.log. This is a unit audit of the current working source, which includes separately owned drafts; it is not an installed-source audit or proof of full applet/native visual acceptance.

The current deployed guest remains86d2d8dba180e40d. Its separate immutable source and physical/visual acceptance evidence remain authoritative. Locale roster, functional-level integration and normal-window Run are separate candidates still undergoing gates. Missing Windows release references remain not_tested.
