# Installer dependencies

The authoritative inventory is `config/installer-dependencies.json`. Update it
whenever a runtime library, external executable, architecture, private asset or
optional service requirement is discovered. `dev/guest-packages.txt` is a legacy
development bootstrap list, not the complete runtime contract.

The current target is Ubuntu/Xubuntu24.04 amd64 with optional i386 packages.
Profiles separate the base desktop, original95/Plus savers, development tools,
printers, NetworkManager and existing-XFCE-saver coordination. The saver profile
includes Wine32, 32-bit GL/Mesa DRI and OSMesa: 64-bit libraries alone do not
satisfy the original32-bit executables. Package availability is not evidence
that an individual saver renders or that all settings work.

List the deduplicated packages for an installer profile:

```
python3 tools/check_dependencies.py --profile windows95
```

Audit installed versions **inside the target environment**:

```
python3 tools/check_dependencies.py --profile windows95 --check-installed --output dependency-audit.json
```

The audit is read-only and exits nonzero for missing packages. Archive its
manifest hash, package versions/architectures, apt resolver transaction and
functional acceptance evidence with a release. Let apt resolve transitive
packages rather than copying machine-specific dependency versions into the
portable requirement list. Enable i386 before resolving its packages.

`tools/install_dependencies.py` now consumes this manifest in the guarded
development guest. It checks the guest marker, root maintenance identity, OS and
architecture, then runs a no-removal APT simulation. `--apply` enables declared
foreign architectures, refreshes package indexes, simulates and installs the
selected profile. No package commands run on an applet click. The existing
bootstrap scripts remain useful references; final hardware installer integration
and a clean-image end-to-end install are still outstanding. Per-user Wine
initialization runs asynchronously and is reused.

Original SCR/DLL/font/art payloads are private inputs, separately hashed in the
asset catalogs. A Linux package manifest does not provide those files. Import
from authorized local media, preserve exact installed filenames and retain
source provenance. Future98/ME/XP compatibility will add profiles and measured
requirements instead of assuming the95 recipe covers every engine.

Permission/service policy is separate from dependencies: package installation
must not grant broad sudo or change session locking or active network settings.
Scoped helper installation and its normal-account tests remain independently
reviewable requirements.


## Optional Diagnostics component pilot

`dev/build_diagnostics_deb.py` produces the code-only optional viewer package.
`dev/build_component_repository.py` binds its bytes and identity to a local index
and emits a setup-only `copy:` source recipe. Keep the versioned repository and
policy root-owned. A `file:` source can bypass binary caching and fails the later
`--no-download` commit; do not weaken that commit to hide an installer mistake.
The adoption receipt survives package removal and prevents fallback to core code.
Core event collection, rotation, broker policy and stored logs are not owned by
this optional package. See reports/WINDOWS_SETUP_INTEGRATION_2026-12-17.md for
actual guest versions, resolver evidence and the still-incomplete applet scope.


## Audio runtime and isolated transport checks

The audio group is included in base/windows95/development and is independently auditable with `--profile audio`. It provides native PipeWire playback, its user session manager, the Pulse-compatible API used by applets, CLI controls and WAV decoding. Existing ALSA-only fallback is not the default dependency contract and remains separately unqualified for original ADPCM. Setup must provision the user services; an applet must never install/start a system audio stack on a Play click. Package presence is insufficient to accept normal session routing.

An isolated QA PipeWire instance may omit hardware modules/session managers and explicitly link an owned null sink/recording stream. Nonzero captured samples and player exit status establish transport/decoding for the tested files; they do not establish physical loudspeakers, native UI pixel parity or desktop auto-routing. Preserve recorder interruption status separately from natural player completion. Never adjust host volume for these checks.

The optional `audio-qa` profile combines desktop/audio/focus fixtures with systemd. The GUI checker requires an owned transient win95lx-audio-* service with control-group cleanup, and performs no install from a control handler. Current guest GUI evidence uses the existing pinned private Xvfb binary; APT's cached lists cannot locate xvfb, so distribution-package setup remains a follow-up even though provided-tool runs pass. Preserve the failed resolver log rather than calling the profile installed.

The embedded saver prototype adds an authored development-only Win32 host artifact (builder/source/hash in the manifest), using the existing staged MinGW13-posix tools. It uses existing GTK3/Wine32/libXcomposite packages; no runtime install or new daemon is introduced. Its20-second marker protocol is QA-only. Product packaging must wait for the owned-session/unique-IPC and compositor coexistence gates in SCREENSAVER_EMBEDDING_2026-12-19.md.

Explorer semantic bands add20 coordinate planes and explorer-color-roles.json after the existing verified toolbar/address PNGs. `stage_explorer_roles.py` is setup-only and pins the private source/reference-derived index; there is no new runtime package, architecture or service. Asset-stage keys now include declared conservative consumer-code dependencies as well as parsed imports, private inputs, upstream files and environment. The normal session reads/validates a plane once per artwork identity, then uses cached palette/width surfaces; it never installs dependencies on a click.


## Explorer font atlas extension

The qualified-native-theme-font-atlas owner now declares the65-record extension (61 identified requests plus four preserved stock records). Its12 new E*.BIN files and final catalog must be published together. `tools/stage_explorer_control_fonts.py` validates the complete base inventory and original-VM glyph, placement, string and framebuffer evidence, then publishes a fresh output atomically. No new runtime packages, architecture or service are required. The standalone stager and guest offscreen proof are delivered; automatic factory wiring and clean-image acceptance remain outstanding. Keep original payloads private and never prepare fonts on a theme/menu click.


The optional standalone control-font stage now also supports the exact italic-header manifest: config/explorer-italic-header-reference.json. It extends qualified65 to66 with I000.BIN, preserving all previous entries. The single font-atlas owner includes its private native capture and output hash. No new package, service or architecture is required; automatic factory-stage integration remains incomplete. Native ownership/audit manifests are validation metadata and are not loaded on applet clicks.
