# Scoped regression workflow

Use the active checkout. Run the narrow affected suite first, then the combined
suite before promotion. Always choose a fresh private output directory:

```sh
python3 tools/regression_suite.py --suite views --output /absolute/private/fresh-views
python3 tools/regression_suite.py --suite installer --output /absolute/private/fresh-installer
python3 tools/regression_suite.py --suite start-menu --output /absolute/private/fresh-start
python3 tools/regression_suite.py --suite all --output /absolute/private/fresh-all
python3 tools/regression_summary.py /absolute/private/fresh-all/result.json
```

The runner saves verbose output once in `tests.log`. Its compact `result.json`
contains test IDs, failures, skips, per-test timing, Python version and source/test
hashes. Read the summary first; open only the failed test's details when needed.
An existing output directory is refused so a later run cannot overwrite evidence.
This runner never installs packages or controls a desktop.

For actual View input, use `dev/check_explorer_view_matrix.py` through the frozen
owned-X11 job and `dev/run_guest_view_matrix.py` in the isolated KVM guest. The
guest driver checks hostname/virtualization and launches a bounded non-admin
service for each advertised size. Start with two representative sizes before
`--sizes all`. Each size saves its own terminal log, screenshots and result; the
driver updates `summary.json` after each case and stops at the first failure.
Summarize it with the same summary tool. An incomplete matrix fails the summary
even if all finished cases passed. Keep failed staging and input receipts.

`dev/guest_setup_roundtrip.py` is a separate, explicitly guarded real package
test for its named disposable fixture. It is not safe for arbitrary packages or
the main user VM. `dev/guest_repair_local_apt.py` defaults to read-only review;
its narrowly checked recovery operation is not a generic error reset.

Reuse native captures only when their recorded OS/component profile, resolution,
depth, theme, fonts, focus, selection and asset identities match the target.
Source hashes identify the run; they do not automatically grant acceptance to
unchanged-looking features. A unit pass is not GUI acceptance, a virtual 8K pass
is not hardware certification, and an exact named pixel region is not a complete
window match. See VISUAL_REGRESSION.md for those gates.

Token discipline: inspect compact receipts, query the feature ledger, and read
only changed facts and failing logs. Do not paste complete asset inventories,
repeat passing suites without a changed input, or recapture sealed native states
whose inputs still match. Record discrepancies and follow-ups in the ledger.

For external-app lifecycle changes, run `--suite lifecycle` and consult
[external-window acceptance](EXTERNAL_WINDOW_ACCEPTANCE.md). Its synthetic
receipt regressions do not replace the actual managed/no-WM actor matrix.
