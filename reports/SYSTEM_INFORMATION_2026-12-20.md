# Winver and System Information candidate — 20 December 2026

Status: implemented core-source candidate, **not deployed and not complete historical acceptance**. Start → Run launches work in the owned nonadmin QA shell. Exact Office95 System Information controls/pixels and actual release packaging remain open gates. This work does not modify the user's V38 desktop or Office95 development VM.

## Period identity and independent references

Microsoft's archived [Q158238](https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/158/238.HTM) identifies Winver.exe as a Windows95 file. The prepared original executable is a16-bit NE program, not the detailed modern About Windows dialog.

Archived [Q136484](https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/136/484.HTM) documents MSInfo32 as an **Office for Windows95 shared component**, installed under Program Files\Common Files\Microsoft Shared\Msinfo. It documents System, Display, Printing and running-application information. That establishes provenance/categories, not a complete control inventory or screenshot. The available Windows98 MSInfo32 binary was deliberately not substituted. The project's Win95 MSINFO.INF concerns online-service setup and does not establish a stock Win95 System Information executable.

Native evidence: `private/system-information-native-20261220/`. Classic, IE4 Desktop Update and Plus prepared configurations were captured independently. Each reports OS4.0.1111 C,800×600,8bpp,96dpi, locale1033 and MS Sans Serif−11 dialog text. They are OSR2.5 configurations; RTM, retailSP1 and OSR1 remain **not_tested**. Executable/component file versions beyond GetVersionEx were not newly exported by this probe.

The native WINVER window is306×155 at100,65. Its controls are:

| Native element | Actual bounds relative to window | Candidate behavior |
| --- | --- | --- |
| Caption Windows and Close | Standard small dialog caption | Windows caption, shared Close, drag and Escape |
| Windows95 static | 3,30,300,16 | Honest installed Win95LX identity |
| WinVer icon static | 141,56,32,32 | Replaced with Linux/Win95LX descriptive text; no Microsoft branding claim |
| Copyright static | 3,98,300,16 | Win95LX Compatibility Edition text |
| Default OK | 129,118,48,26 | Shared command border/focus/pressed painter, native NE text offset, Enter and pointer dismissal |

The three independently captured original306×155 windows are pixel-identical to one another in this recorded stock state. Captures are sealed under `private/system-information-native-20261220/sealed/`. Each reference operation saved a verified unique checkpoint, mounted only its owned probe floppy, then restored the prior framebuffer and complete media identity: zero differing framebuffer values, matching dimensions/media, resumed running. The probe/capture sources, binary hashes, OS readbacks, swap-button state and restoration receipts remain private. Plus had swapped logical mouse buttons; this probe used keyboard opening and native API inspection.

## Delivered functions and limits

| Surface/workflow | Delivered capability | Important limit |
| --- | --- | --- |
| Run aliases | winver, winver.exe, msinfo32, msinfo32.exe, case-insensitive; existing aliases preserved | No modern switches, command arguments or shell evaluation |
| Winver | Native small-dialog shape, honest Win95LX identity, body/caption/message-font roles, metric-aware body and hit bounds, keyboard/pointer close | Adapted body intentionally differs; no original logo/copyright claim |
| System | Actual guest distro/kernel/architecture/hostname, CPU count/model, memory/swap and root filesystem usage | Values describe the Linux guest, never an emulated Windows build or invented hardware |
| Display | Actual X11 desktop size/depth/scale and Linux display-adapter IDs/drivers | Root depth and Win95LX palette are separate; no invented monitor model |
| Printing | Read-only lpstat inventory/diagnostics, optional cups-client, four-second command timeout | QA scheduler was unavailable; actual printer hardware/output not accepted |
| Running Applications | Readable process IDs and comm names, bounded4096 entries | Includes non-window processes; transient exited tasks are skipped |
| Kernel Modules | Actual procfs module names/size/use count | Explicit Linux extension; built-in drivers are not listed |
| Categories/Find | Pointer and keyboard categories; case-insensitive filtering of both item and value | Exact Office95 control inventory/layout still unavailable |
| Copy | Selected rows, or complete category when no rows selected | Clipboard text includes collected-time/context when copying the category |
| Refresh | One worker at a time, visible collection status, retained previous snapshot on failure | No privileged device changes or background installation |
| Save As | Complete UTF-8 text report; shared file dialog, default extension, overwrite prompt; atomic replacement and cleanup | No claim of Office95 binary/NFO format interoperability |
| Print | Paginated wrapped report through GTK; tested PDF export and dialog cancellation | GTK printer dialog is a Linux integration, not an original Win95 dialog |
| Lifecycle | Owned window/taskbar lifecycle, worker cancellation/generation guard, listener/provider cleanup | No user-visible settings are written; reports are the persisted output |
| Themes | Scoped Menu/Window/ButtonFace/selection/frame roles, distinct caption/menu/status/message fonts, internal header gadget coverage | Pango tables/menus are not native GDI-font pixel acceptance; scrollbars/shared child dialogs remain unqualified here |

No new runtime package, foreign architecture, privileged helper or licensed artwork was introduced. Optional printing requirements are recorded in `config/installer-dependencies.json`; package/service installation never occurs during app launch. Existing QA versions are captured in `private/clock-vm-20261220/system-information-versions-export-v8-retry.log`: Python3.12.3, GTK3.24.41, GI3.48.2, Pycairo1.25.1, Cairo1.18.0, Pango1.52.1 and cups-client2.4.7. No resolver/install transaction was run. The provided pinned Xvfb and libXtst are existing QA-only inputs.

## Verification and evidence

Source was based on `f6cc8a6`, in isolated branch `codex/system-information`. Final runtime manifest SHA256 is `c56098f31808b3c7d49e6e88315c0ebfc4f31800ea58a57c780495a952a99636`; source-only tar SHA256 is `3ba3d7ee6a73aaf6984eedb586256269c287d92fa40cbecf097381be0cfe2037`. There are217 exact source members, no bytecode. QA source/jobs are uniquely named under `/opt/win95lx/qa/system-information-*`; the bounded supervisor checks source/assets manifests before/after and uses private HOME/owned Xvfb as uid1001. No visible desktop/session files were changed.

* 14 new backend/alias tests pass: actual fixture facts, optional printing failure/timeout, transient processes, missing modules, cancellation, bounded reads, report bytes/atomic failure, category reports, all Run aliases and collision preservation.
* Theme-consumer registration guard and its7 unit tests pass. Registration is metadata, not visual acceptance.
* Full unit discovery ran2217 tests,18 skipped, with one unrelated existing failure: `test_stage_start_flag_mask.FlagCoverage.test_dependencies` expects an older exact `prepare_assets.py` recipe string. Both that test and `tools/prepare_assets.py` are unchanged from the baseline. Final-source repeat: the same2217 tests,18 skips and one unchanged failure. Logs: `private/system-information-qa-20261220/unit-suite-v1.log` and `unit-suite-final.log`.
* Final runtime source passed36 scenarios at800×600 and the same36 scenarios at1280×720 (72 resolution runs, not72 distinct scenarios), including real Start → Run keyboard dispatch for bare/.exe/mixed-case names; category keys/pointer; Find; selected-row clipboard; refresh; injected whole-collection failure with retained data and error dialog; Save As, Cancel, overwrite No and overwrite Yes with actual saved-byte checks; PDF backend and print-dialog Cancel; held Winver press/drag-out/release and Escape; close during collection; all13 shipped presets in existing **and** freshly created windows; contrasting custom colors with retained query/snapshot. Final v9 result/input hashes are consolidated in `private/system-information-qa-20261220/final-summary.json`.
* Winver exact gate: caption279×17, OK48×26 and left border3×155 against **each** native profile, at both guest sizes:18 zero-difference comparisons in final v9 evidence (`v9-stock-gate-800` and `v9-stock-gate-1280`). Body, pressed states, whole window and nondefault themes are not accepted by this gate. `dev/check_winver_visuals.py` uses pinned independent source rectangles/hashes in `config/winver-reference-profiles.json`. It rejects the prior v3 capture in all9 regions at800×600, detecting caption160, OK38 and border1 differing pixels per profile. Fixes were scoped to this Winver consumer, retaining shared control behavior.

Primary evidence packet: `private/system-information-qa-20261220/`, with final-source v8/v9 manifests, archives, source/asset input receipts, full root captures, window metadata, UI progress/results, PDF output and terminal logs. Earlier failed packets are retained. v1 lacked xdotool in the QA harness; the actor now uses existing libXtst. v2 exposed a real Save As filter-tuple schema error and was stopped as its own bounded QA service; the delivered tuples use the shared dialog's three-field format. v6 visual inspection exposed unthemed internal TreeView header gadgets; final source uses one scoped screen CSS provider with teardown. A failed version-export shell quoting attempt is retained separately; retry used structured Python subprocess arguments.

These are **source-bound candidate tests**, not actual core-release package installation or deployment acceptance. Concurrent owned displays were used; elapsed times are not performance benchmarks.

## Remaining completion gates and root integration facts

1. Obtain an authorized Office95 MSInfo32 binary/reference installation in a disposable original reference, inventory every actual menu/control/workflow and version, then close feasible parity gaps. Do not use Windows98/XP design as Office95 evidence.
2. Root must integrate this commit and validate actual core release packaging/upgrade and all eight Run forms from that packaged guest before calling it delivered. No separate optional diagnostics DEB is required for these core built-ins.
3. Native full-window, remaining Winver frame/Close/pressed states, all theme font/metric states, System Information scrollbars/menus/child dialogs, inactive/focus transitions and physical QEMU mouse input remain unaccepted. The existing full13-preset screenshots establish only their recorded candidate states.
4. Root's pending palette changes need integration validation on these new PropertySheet/accessory consumers, especially indexed display modes. Source-bound truecolor GTK screenshots do not accept native8-bit palette realization.
5. Real printer/server output, unsupported command switches and any additional Office95 categories discovered by the native inventory remain explicit follow-up work. Current optional-printer diagnostics are operational rather than simulated hardware.

The parent owns `config/feature-ledger.json` and the consolidated sprint report; this branch intentionally does not rewrite them. Integrate the above changed facts as **partial evidence / not deployed**, link this report and private evidence, and retain RTM/retailSP1/OSR1 as not_tested. Historical provenance, native pixel claims and Linux functionality are separate dimensions.
