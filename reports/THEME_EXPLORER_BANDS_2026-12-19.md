# Desktop Themes: live Explorer toolbar and address colors

Twenty source-bound artwork pieces now follow system color roles: toolbar faces, command labels/disabled ink, gripper, end/right edges and address band. Fixed icon artwork is preserved. Color-role masks come from distinct original Win95 palettes; no single-RGB recoloring identifies a role. This is a tested Themes increment, **not complete Themes or all-profile parity**. The visible VM remains V27 pending the existing Plus stock-icon discrepancy; this candidate is not activated.

## Implementation and setup

`shell/explorer_colors.py` reuses the existing BodyFrame painter, verifies source PNG and in-memory RGB identity, bounds/validates coordinate payloads and requires the exact Win32 role order. Parsed frames and current palette surfaces are cached. Repeated one-pixel strips carry their full qualified A8 coverage; width caches retain at most8 entries and invalidate on palette changes. Warm painting and resize perform no file I/O. No shared LiveContext behavior was changed.

A native discovery found three clipped Properties-label pixels being covered by the right bevel at512px width. Native child ink paints within its40px-high toolbar client after that edge. A cached foreground-only overlay now preserves the label and the parent's coverage through transparent face pixels. Full and narrow held-out Nature toolbar comparisons are exact.

`tools/stage_explorer_roles.py` stages20 planes plus a pinned index after verifying every existing source PNG. It validates all inputs/destinations before publication and publishes the index last. It is registered in prepare_assets and the installer/private-asset inventory; no package, architecture or service was added. Private packet: `private/explorer-role-cal-20261219/planes-v4`; index SHA256 `3361f5be3171575dedd29667c792a06158014244431cc6aa73e0faa8aa275f43`.

The asset orchestrator previously ignored declared conservative_code_closure entries and used only AST imports. Those declared consumer files now participate in cache keys. A real StageCache regression verifies that a change to a non-imported declared renderer invalidates a warm hit. This is cache correctness; no new speedup measurement is claimed.

## Native and actual guest evidence

Original classic/IE4/Plus calibration captures and restored checkpoints remain separate. Two attempted enabled-Back comparisons were rejected as unmatched context/asynchronous view setup; a successful source-matched Plus parent-navigation capture supplies enabled Back/Up. No configuration difference is inferred from a disabled-versus-enabled button. Original Nature Colors-only Apply is independently recorded at512px and800px widths, including the checked component mask and actual GetSysColor values. Each successful new native session restores0 framebuffer pixels/equal media/running state.

The **actual non-admin guest** Nature toolbar `[104,111,504,46]` improves from21,794 differing pixels to **0/23,184**, with no masks. The complete24×26 address-right control is also exact0/624. Pinned configs, raw comparison images and reports are in `private/explorer-band-delivery-20261219/nature-{toolbar,address-right}-compare`. The other address-left difference remains the previously measured100-pixel stock-icon alias/anchor discrepancy; it is not described as fixed or averaged away.

The public `dev/check_explorer_band_colors.py` rerenders current code against sealed references. **22/22 named native regions pass** across stock/VGA calibrations, matched enabled controls and held-out Nature colors. The same gate against V27 passes6/fails16. This is an offline raster gate, separate from input tests. Whole-profile, Classic chrome, other releases, arbitrary DPI/depth/locale and whole-address Plus acceptance remain outside it.

Seven real providers (saver excluded by user request) pass for13 shipped presets at800×600 and1280×720. Three successive fixture scopes each execute26 runs: Apply/cell checks; title double-click maximize/restore; then keyboard Control Panel open plus pointer Up/Back, with maximize/restore repeated. There are **13 distinct presets,78 resolution/scope runs**,312 window-cell expected-composition checks and1,014 captures, not78 distinct customizations. All unselected components retain their actual captured state. Durable real service exits are0. Workloads20.837/23.754s,27.984/31.118s and36.745/39.921s include deliberate input/pump waits and are not UI latency.

Frozen runtime:194 source files, source manifest SHA256 `5e506a6bf468a6634a0b87c39e16d0d2931e0e9d7029a53254656651df64d12a`;3025 assets, asset manifest SHA256 `da499ee835a48806b2c8ebefe8237ede92086f13760053468de4976da9e31c1d`. This is V27 plus the previously tested window-icon ownership fixes, band renderer and21 staged role files. Source/asset inventories stay exact; normal-user12 JSON preferences and their modes are unchanged. X11 server depth24 and rendered256-color mode are distinct.

Private archives:

- `evidence-v1.tar`: `716bcac828195bb1fc196fcf6ca922daf463942bad986a8e05608846d14eafa9`.
- `evidence-resize-v1.tar`: `b9b0db569ce12b452e999c7832f122de5b9bbe4310c7110a4c347b022f558bcc`.
- `evidence-navigation-v1.tar`: `29d7cf0b283980b4d5df0d0e03810a591f499dae6e9e9c880c5cc5a1bc59e12b`.

The first kit was rejected before guest job creation: recursive source copying carried20 local bytecode files, and ad-hoc tar addition retained noncanonical modes. It is preserved as `kit.tar`. Only owned copies were removed; the source was repackaged using the existing manifest-only release_archive tool and explicit0644 kit records. Accepted `kit-v2.tar` SHA256 `e7141a13d7ed6f43f5ce2615defdd3c536d3ff31bf1c115c29b0ba35a1c0ab02` has222 unique regular members and no bytecode. This was a packaging error caught by the staging guard, not a product defect.

## Regression hooks and remaining work

The selected suite passes207 unit/cache/installer tests. `check-explorer-band-colors` is added to check-ui; use freshly prepared assets, or point EXPLORER_BAND_ASSETS and EXPLORER_BAND_SOURCE at a reviewed frozen pair. The new native hook was run directly with pinned inputs; full make check-ui/all-project acceptance is not claimed. Original captures and licensed artwork remain private.

Next: resolve the stock-icon source/anchor discrepancy between prepared IE4 and Plus without shifting all profiles, qualify the candidate's final visible-session input and activate a reviewed build, then finish applied font/metric and full-theme/native/persistence workflows. Screen saver preview remains deferred. Arbitrary wallpaper realization, remaining consumers and profile-specific acceptance are still part of Themes completion. RTM/SP1/OSR1 and other unavailable release evidence remain not_tested.
