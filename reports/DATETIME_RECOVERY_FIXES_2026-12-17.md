# Date/time validation and failure recovery fixes

Three bounded backend/controller bugs fixed in clean `src/win95lx/control_panel/datetime_settings.py`. All system calls and clock reads in the new recovery tests are mocked;no host/VM clock,time zone,NTP,service,display or reference state changed.

1. Invalid edited local time could mutate the timezone first. Backend.apply previously called set-timezone before rejecting a spring-forward gap. Timestamp validation now precedes snapshot/mutation,and the controller also validates edited input before beginning a transaction. The regression proves a rejected local time issues no privileged write.
2. Clock rollback in a generated Win95LX fixed-offset zone could abort when its custom TZif was unavailable. Restore previously changed zone and disabled NTP,then called ZoneInfo on the generated name;failure prevented clock/NTP recovery. Canonical generated names already encode their full fixed-offset rule. Recovery now derives that timezone directly;ordinary IANA zones retain ZoneInfo handling. The regression removes access to the generated ZoneInfo file and verifies the exact restored local time and final original NTP flag. This is recovery robustness;normal setup still installs the required generated zone files.
3. A rollback exception replaced the original Apply failure. The controller now retains the original exception and explicitly chains the rollback failure as its cause,so both diagnostics survive. The regression verifies original permission error,rollback cause,and no saved preference file.

Before:3new tests produced1failure and2errors. After:all9date/time tests pass (3new,6existing). Receipts: `private/datetime-recovery-20261217/{before,after}.txt`. Command: `PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_datetime*.py'`.

Changed paths:datetime_settings.py,`tests/test_datetime_recovery.py`,this report. No visible control or new feature was introduced;no new native screenshot parity is claimed. Backend failure injection establishes these named transaction contracts,not actual privileged backend acceptance. Root owns candidate integration,broader regression and delivery.
