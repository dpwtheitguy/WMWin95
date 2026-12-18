# Fractional system-menu Move/Size correction

One concrete bug fixed in clean `src/win95lx/shell/system_menu.py`:every pointer motion discarded its fractional logical delta before resetting the previous pointer position. At120dpi,physical single-pixel events can become0.8logical pixels,so repeated events could leave Move or Size completely stationary while the same coalesced event moved the window. This is an input-event batching defect,not a claim about native120dpi visual parity.

`WindowOperation` now carries the subpixel remainder between motion events. Existing integer stepping,bounds logic,cancel-original bounds and public method signatures remain unchanged. No browsing preference change was justified by the bounded audit.

Two unit methods reproduce the bug before the fix and pass afterward:positive/negative fractional Move matches the coalesced final pointer;fractional Size matches coalesced resizing and preserves original bounds. Before:2methods fail (3subtest failures),with fine movement remaining100 while coalesced movement reaches97/103,and fine size300×200 versus expected308×208. After:2methods pass. Receipts: `private/small-wins-system-motion-20261217/{before,after}.txt`. Existing2browsing preference tests also pass.

Commands: `PYTHONPATH=src python3 -m unittest discover -s tests -p test_system_menu_motion.py` and the same command with `test_browsing_preferences.py`. No VM,original reference,host display or service was controlled. Actual guest movement and native parity remain separate gates. Changed paths owned by this task:system_menu.py,the new test file,and this report.
