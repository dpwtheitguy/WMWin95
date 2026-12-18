# Run keyboard variant gate — 17 December 2026

An early original-VM gate rejected the proposed universal arrow-selection correction before delivery. Classic and IE4 Desktop Update must retain separate expected behavior; one modern edit-control assumption does not qualify both.

With the entire command selected using End, Shift+Home, Right, then x, the prepared classic Run displays `nxotepad`, whereas the prepared IE4 Run displays `notepadx`. Both show `xnotepad` after End, Shift+Home, Left, then x. These are visually inspected QMP captures, not an EM_GETSEL measurement. Selection direction matters. The initial Ctrl+A attempt did not establish the intended selection in classic Run and is rejected as an equivalent-state comparison.

Evidence: `private/small-wins-2-20261217/native-run/{classic-selected,ie4-selected}/{left-insert,right-insert}.png`. Both originals were checkpointed and restored: zero decoded framebuffer differences and unchanged device/media identity, independently recorded in each receipt. The original failed setup compared the whole query-block response, including changed snapshot disk telemetry; it is preserved separately and is not a product failure.

The proposed arrow change was removed. Added tests retain existing Win95LX caret semantics without claiming native parity. Actual pointer/keyboard tests use Win95LX's existing Ctrl+A extension, which is not an interchangeable native classic input sequence. The delivered Run change only prevents an old asynchronous clipboard request from editing a newly opened Run instance.

Known Run gaps remain: release/profile-aware selection behavior, partial Shift selection, independent window ownership/layering, the existing346-versus347 outer-width discrepancy, and classic versus IE4 explanatory text. Prepared configurations are OSR2.5; RTM/OSR1 are not tested. No shared painter or control geometry changed here.
