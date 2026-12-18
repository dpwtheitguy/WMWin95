# Windows Setup integration — 17 December 2026

Status: **Diagnostics pilot delivered; the full applet remains incomplete**.
The active user shell is `fae5d79b979ea424`, based on `a8427feb2aa0fd18`. The pre-change VM checkpoint
`before-diagnostics-pilot-20261217` was saved and verified.

The pilot makes Event Viewer a genuine optional package under Windows Setup →
Diagnostics tools. It does not remove event collection, rotation, broker services
or stored logs. The other Windows Setup components, Have Disk and Startup Disk
remain incomplete; this is not whole Add/Remove Programs acceptance.

## Implemented boundaries

* Package-backed state comes from a single full dpkg inventory and a protected,
  strictly validated capability manifest. Unknown and partial states are not
  checked boxes. The generic installer and local DEB routes reserve this package
  for the reviewed component workflow.
* Review and confirmation precede one Start request. Status and token lookup
  reconcile lost replies; they never retry Start. A committing transaction cannot
  be cancelled. Shell callbacks publish verified actual state or unavailable.
* An open Event Viewer vetoes removal. After adoption, removed payloads cannot
  fall back to the core viewer. Availability is cached outside paint/input paths.
  A startup guard checks an existing job before loading the optional class.
* Execution remains busy through the final durable journal record, preventing a
  terminal-state/new-job race. Admission, local installer cleanup and recovery
  checks share that boundary.

## Actual guest package preparation

The reviewed local repository installed `win95lx-event-viewer` version
`2026.12.17.2`. The APT simulation and actual result both recorded **one new
package, zero upgrades and zero removals**. The package has no maintainer scripts,
service files, original Windows artwork or event storage. Its module matches the
frozen improved viewer SHA-256 `0396d0983afa31d3478632dad8308696d9aa263d0279e367c358e3d0248d1156`.

This preparation did not create the adoption receipt or change the active core
release. It is setup evidence, not evidence of an ordinary-user Windows Setup
transaction. Resolver output, installed version and repository receipt are in
`private/windows-setup-diagnostics-20261217/guest-package-setup.jsonl`.

## Verification so far

The first frozen combined source passed **165 targeted unit tests**, with zero
failures/errors. Subsequent observer/startup fixes have additional independent
checks; final combined totals and source identities will be recorded separately.
The log is `private/windows-setup-diagnostics-20261217/integrated-unit-first.log`.

The improved Event Viewer passed its isolated pointer/keyboard/filter/export
checks against this combined source at 800×600 and 1280×720. Those use synthetic
records and a temporary home; they do not establish live Linux log permissions,
actual optional-package removal, or native Windows visual identity. Reports and
captures: `private/event-viewer-20261217/integrated-800x600/` and
`private/event-viewer-20261217/integrated-1280x720/`.

## Reproduced user defect

Removing Vim Tiny is blocked because this guest's `ubuntu-minimal` package
unconditionally depends on it. Real APT simulation would remove both. No package
was removed. The candidate preserves this refusal and adds a native summary with
an accessible Details action listing affected packages. It does not make removal
succeed by removing the base-system metapackage. Real before capture:
`private/windows-setup-diagnostics-20261217/retry-vim-error-settled.png`.

## Held changes and remaining work

The new blank-desktop menu has exact captured menu regions in the prepared
classic/IE4/Plus configurations, but its GTK popup swallows an outside click to a
foreign X11 client. That input gate failed; the change is held. Original reference
VMs were restored. The system-menu font complaint still needs native measurement.
The user's View → Details report was withdrawn after manual confirmation; no
change is planned for that behavior.

The bounded guest delivery evidence follows below. Full applet completion and the
held desktop-menu change remain separate work. RTM/OSR1 evidence remains unavailable; prepared OSR2.5 configurations
must not inherit acceptance into those releases.

## Final guest delivery and discovery

The actual non-admin desktop used Start → Run → `control appwiz.cpl`, the
Windows Setup tab, Diagnostics tools, its Details sheet, Space/Escape, parent
Apply, and native Yes/No confirmation. The default No left the package installed.
Child Cancel discarded its pending checkbox. Confirmed removal removed both
optional module and manifest. Reopening showed unchecked; `eventvwr.exe` displayed
the specific native missing-component message, with no fallback to core code.

The first actual reinstall **failed**: APT's `file:` source used a direct path
instead of caching the DEB, so the later `--no-download` commit rejected a relative
pathname. This was not found by mocked tests. The failed journal was preserved;
`dpkg --audit` was clean and the complete package inventory matched the plan's
pre-change hash. Reviewed guest maintenance changed only this repository URI to
`copy:`, refreshed only its index, and cleared recovery after those assertions.
No applet silently cleared the repair guard. APT documents that `copy:` copies
packages into its cache: [sources.list(5)](https://manpages.debian.org/bookworm/apt/sources.list.5.en.html).

The repeated **ordinary-user** confirmation/reinstall then succeeded without
changing engine download/commit flags. The cached DEB is 11,598 bytes and matches
SHA-256 `c934b4aadb404c8dc440b9f765cdf8334c291d3c2ab6ffad719195638ca28793`.
The builder now emits the correct copy-source recipe and has a regression for it.
The immutable repository-2 artifact was preserved rather than rewritten.

The retained event UID remained present after removal, failed reinstall and
successful reinstall. Both logging services remained active. The non-viewer
package inventory SHA-256 was identical in removed and reinstalled states. The
viewer reopened from its optional class, displayed actual package transaction
events, and read 500 System Journal records through the existing broker. An open
viewer vetoed removal with a native close-first message. Pending component edits
also blocked unrelated program removal until cancelled. After a shell restart,
Event Viewer opened again and displayed the persisted records.

The Vim Tiny refusal now exposes the real dependency in a native Details prompt.
Actual keyboard Tab/Space opened that prompt; no removal occurred. This improves
explanation and repair access, not Vim Tiny's removability.

Captures: `private/windows-setup-diagnostics-20261217/guest-setup-installed.png`,
`guest-remove-confirm-settled.png`, `guest-removed.png`, `guest-removed-launch.png`,
`guest-details-absent.png`, `guest-child-cancel.png`, `guest-copy-reinstalled.png`,
`guest-event-viewer.png`, `guest-journal.png`, `guest-open-viewer-veto-settled.png`,
`guest-vim-dependency-summary.png`, `guest-vim-dependency-details.png`, and
`guest-viewer-after-restart.png`. These are 800×600 guest framebuffer captures,
not evidence of all physical machines or fractional viewer scaling.

## Final verification scope

* **195 targeted tests passed, zero failures/errors/skips**, against a complete
  export of the installed source, on the host UI test runtime. This is not a claim
  that 195 tests ran under the guest UID. Log: `installed-unit-final.log`.
* The applet passed 19 physical isolated cases at each of 800×600 and 1280×720,
  plus four observer scenarios. The final terminal-handoff regression independently
  demonstrated old failure and corrected behavior with simulated package jobs.
* Event Viewer passed 55/56 isolated pointer/keyboard cases at the two sizes.
  The 10,000 synthetic-record workload took about 0.75/0.88 seconds on the host;
  these are neither guest benchmarks nor measured before/after speedups.
* Whole-source export comparison is exact after explicit 0664→0644 normalization
  on the three new helper modules. The initial mode-only mismatch and subsequent
  receipt are retained (`installed-source-scope.json`, `mode-normalization.json`,
  `installed-source-normalized-scope.json`). No content differences were masked.
* Native unchanged caption/tab/Cancel regions have separate classic/IE4/Plus
  evidence. Linux-specific Diagnostics content and the Event Viewer are not
  claimed to be native Windows 95 applets or whole-window exact matches.

Known limits: the remaining Windows Setup bindings, Have Disk and Startup Disk
are incomplete; there is no automatic APT rollback or general repair wizard.
Real cancel during a fast local download was not established; committing, lost
reply, consecutive-job and teardown cases use controlled fixtures. A foreign
transaction starting after shell bootstrap is outside the same-shell launch
guard. The viewer's popup-caption inactive state remains unqualified, and global
Ctrl+Escape while a GTK viewer owns focus did not open Start in the actual guest;
pointer Start worked. Full `make check-ui` is not accepted by this report.


The working snapshot `diagnostics-pilot-validated-20261217` was saved and verified
after restart checks. Public `dev/check_event_console.py` also passed 55/56 cases
against the installed export, with an unchanged complete 146-file source tree.
It runs on an owned Xvfb with a temporary home and synthetic data, and is wired
into `make check-event-console` / `make check-ui`; it does not drive the user's
desktop. See `public-console-validation.json`.
