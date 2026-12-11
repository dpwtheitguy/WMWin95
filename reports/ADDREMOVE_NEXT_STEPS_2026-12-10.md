# Add/Remove Programs — proposed next slice

The user wants a genuine APT/DEB experience inside the classic panel, with a
future curated source for applications that use Win95LX's controls. This is a
proposal, not an implemented package browser or store.

## Keep the native division of work

- **Install/Uninstall** lists installed applications, using friendly names while
  keeping package/library dependencies out of the ordinary list. Its **Install…**
  button opens a classic wizard with repository and local `.deb` sources.
- **Windows Setup** provides familiar checkbox categories for optional OS tools,
  desktop components and software collections. The checkboxes reflect real
  packages and consumer bindings, including partial group states.
- **Have Disk…** can become the local package/import path after the package-file
  service boundary exists. It must not forward arbitrary paths or commands.

## Incremental implementation

1. Add installed-application discovery from trusted desktop metadata and package
   ownership. Preserve a curated override registry; don't list every library.
2. Build the classic Install wizard: source, application search/list or local DEB,
   package details, dependency/change summary, confirmation, real progress and
   verified completion. Support Cancel before database changes and a native
   failure/recovery flow. No terminal, sudo or elevation dialog.
3. Expand the backend beyond its current two-package allowlist. Support planned
   dependency upgrades, retain protection for the desktop/session and essential
   packages, detect stale plans, and test interrupted operations. Do not imply
   that APT operations have atomic rollback.
4. Handle local files through an owned staged copy with verified content/hash,
   metadata/architecture checks and the actual APT dependency resolver. Recheck
   the selected content at commit so another process cannot swap it after review.
5. Deliver one real Windows Setup component end to end. **Diagnostics tools** is
   a useful pilot: package the viewer/read service separately from core logging,
   preserve event data on removal, and update Run/System entry points from actual
   installed state. An unavailable component is not a simulated unchecked state.
6. Add the remaining component groups, keeping Windows release, Plus, IE4 Desktop
   Update, Active Desktop and Web View independent. Load committed settings once;
   don't run package scans on every menu click.
7. Later add a signed Win95LX software source/catalogue containing only apps that
   meet our controls, behavior and fidelity requirements. Use the same APT engine
   and classic wizard, rather than a separate installer or modern storefront.

The eventual curated catalogue needs explicit compatibility/fidelity metadata and
acceptance evidence. Installing an ordinary Ubuntu application must not claim it
has become a native-looking Win95LX application. Runtime dependencies of the
panel are installed during setup; dependencies of an explicitly selected program
are part of that program's reviewed installation transaction.

Acceptance must include real install/update/remove/reopen, package-file changes,
missing sources, offline/disk/lock failures, cancellation, restart persistence,
Start menu integration and reference-based visual/input checks at both sizes.

## Approved experience: double-click a DEB (10 December)

The user explicitly requested that opening a `.deb` in Explorer launch a classic
Windows installation wizard. This is approved scope, not delivered behavior.
Use the same wizard from Add/Remove Programs → Install… and Have Disk…; preserve
one package transaction engine rather than separate installation implementations.

### Wizard contract

1. **Welcome:** measured classic setup blue artwork and original floppy/setup
   artwork from authorized private assets. Package name stays dynamic. Back is
   disabled; Next and Cancel work by keyboard and pointer.
2. **Program information:** show actual package name, version, publisher when
   available, architecture and description. Never label a local file as verified
   or trusted simply because its metadata parsed successfully.
3. **Ready to install:** show the resolver's actual additions, upgrades, removals,
   download size and disk requirement. Block essential/session-destructive plans
   with a native explanation. Back revisits information without installing.
4. **Installing:** real asynchronous stage/progress. Cancel is available while
   safe; once package database changes start, explain why it is unavailable.
   Do not simulate a progress percentage or promise rollback APT cannot provide.
5. **Finished / failure:** verify the installed version and resulting application
   registration; display actionable errors and recovery state. No terminal or
   privilege prompt. Reopening the file recognizes the installed version and
   offers a coherent reinstall/update path after planning.

### File association and service boundary

Explorer's common file-open dispatch must recognize `.deb` case-insensitively,
including files reached through a shortcut. Double-click, Enter and Open must use
that same dispatch. Merely selecting, dragging, or displaying a file never runs
installation. A future external desktop association must call the same entry point.

Do not give the root helper a user-controlled shell command or mutable arbitrary
path. Stage a bounded regular-file copy, reject directories/special files, parse
metadata off the UI thread, and bind the review plan to immutable staged bytes
and a digest. The resolver and commit must use that same copy. Preserve the
original file on Cancel, failure and success. Local filenames containing spaces,
quotes or shell metacharacters remain literal data.

### Required acceptance cases

- Open by double-click, Enter, context Open and shortcut; no installation before
  explicit Install. Repeated activation cannot start duplicate transactions.
- Valid package, uppercase extension, spaces/Unicode/metacharacters, truncated
  archive, architecture mismatch, oversized input, replaced source and missing file.
- Offline dependencies, package database lock, disk shortage, resolver conflict,
  stale plan, interrupted helper and partial dpkg failure with recovery details.
- Cancel at every cancellable step; Back/Next, Alt mnemonics, Tab/Shift+Tab,
  Enter/Escape, close box, focus restoration and no stranded popup grab.
- Real install, update/reinstall, remove and reopen in the nonadmin guest; verify
  package versions, application launch, Start menu placement and structured logs.
- Independently capture classic and IE4 native setup states, plus Plus-sensitive
  artwork where applicable, before expanding shared controls. Check full wizard
  at 800×600 and a larger viewport; retain per-state pixel reports and input tests.

### Current gap

Explorer currently opens supported documents and links but has no DEB association.
The package service is intentionally restricted to two registered repository
packages; it has no local-DEB staging/resolver API. That boundary must be built
before wiring a working Install button. The existing small package chooser is
not evidence for a pixel-perfect classic setup wizard.

## Follow-on queue requested 10 December

Keep DEB Setup and Event Viewer active before starting these independent UI tasks:

1. Display Properties → Appearance: real pending colors/fonts/metrics, Apply/Cancel,
   reopen and desktop/Explorer realization; keep Theme integration coherent.
2. Display Properties → Web: gate on IE4 Desktop Update/Active Desktop dimensions;
   inventory and implement real background-component workflows with capability reasons.
3. Clock single/double-click: measure native hit targets and click behavior per
   reference, then connect Date/Time and validate that single-click does not invoke
   the double-click action. Include focus, context menu, timer and resize tests.
4. Explorer: continue the existing plan, especially independent folder state,
   file operations, selection-context menus, shortcuts and drag/drop. Do not replace
   the shell architecture or infer classic acceptance from IE4.
