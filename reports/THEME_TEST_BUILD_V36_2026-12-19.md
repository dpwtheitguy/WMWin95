# V36 — Windows Default Visuals resources

V36 `7b88576395846815` is active in the user's visible VM. The named Windows Default Visuals preview now uses the original four icon associations, both original icon sizes and native filename spelling. Whole Themes and the complete Visuals consumer remain incomplete; Current Windows settings resource-origin labels still need work.

## Accepted scope and evidence

Original reference: prepared Plus95 4.40.310 on OSR2.5 with IE4 Desktop Update,English,800×600×8,96dpi,stock colors/fonts,active preview,list focus and recorded row selection. Six Visuals rows: wallpaper,My Computer,Network Neighborhood,full and empty Recycle Bin,screen saver. RTM/OSR1 are not_tested; classic/IE4 without Plus do not have this sheet. The larger guest checks fixed-raster compatibility against the800 native capture,not native1280 acceptance.

- 24 full344×400 preview-window comparisons pass exactly:3,302,400pixels,zero differences,no masks. Six rows,initial/reopened states,800×600 and1280×720. The public reproducible gate is dev/check_theme_default_visuals.py with config/theme-default-visuals-reference.json; it validates pinned original inputs,the full frozen source/assets and successful guest workflow identities before comparing. Private report: private/theme-default-small-20261219/qualified-full-preview-gate/report.json. A previous mismatching source is rejected before comparison/output (`rejected-source-guard.txt`).

- 24 original ExtractIconEx/DrawIconEx regions pass exactly:all four16/32px icons on gray,white and black,15,360pixels. The actual VM's COOL.DLL copy is byte-identical to the setup source,hash7edea8f57a00b0c0ad60c1fa21ab22bb2b5c6def1d9a3054a67aa5819942114a. Native source,executed binaries,media and zero-pixel/equal-media/running restoration are preserved under private/theme-default-small-20261219/. The corrected preview probe reports both selected theme and actual caption as Windows Default; its six whole preview windows repeat the earlier native captures exactly.

- 70 targeted unit tests pass,including seven native-name guards,six default-asset tests and five development-fixture ownership tests. Remaining tests cover preview labels/list focus/Close,icons,consumer inventory and dependencies. Guest full matrix passes216 row/input cases,108 label-page checks,12 focus checks and26 color-edge checks,including all13 shipped color presets at both sizes. These color checks are not full native acceptance for every theme.

- Default workflows pass at each size:actual XTest combo selection,component checkboxes,preview tabs/rows,read-only filenames,Close,Apply and Cancel. The default scenario records17 checks per size:12 row captures plus five effect/workflow records. Cancel before Apply preserves custom icons;Apply sets both icon sizes;Cancel after Apply keeps them;reopening preserves actual effects;new Shell construction reloads all16/32px PNGs from preferences;custom Apply followed by default reset works. Setup of the initial custom icon state is direct in the owned temporary home. These are not34 distinct customization scenarios or whole-app acceptance.

## Setup and delivery

Preparation now preserves DEFAULT.THM's COOL.DLL indices16,17,20,21 and emits eight original4bpp PNGs. Setup-only stage_theme_default_names binds four labels to verified native readback,including `Cool.dll` case;other resource names/art remain unchanged. Logical display labels and real backing files remain separate;this does not implement a Windows executable loader or virtual Windows directory.

Source198 unchanged,manifest9f9d2a84a18a9250faa9decd5c7fd8bea91ece43f2bbf3e76eb434866a14262d. Assets3055,manifestbca18d92300dcf7b81b9d9f0c34c209bd907ce4c24a1041de50d4c51b62fe201. Exactly11 asset members differ:eight PNGs,two catalogs and the internal manifest. Full host/guest schema2 validation passes3054 provenance records,including all inherited members. An independent repeated seed-based setup reproduces the complete source/asset inventories byte-for-byte (`bundle-reproduction.json`). This incremental reproduction does not accept the full standalone installer;public recipe promotion remains pending. Native/private inputs and stage code closures are in the installer/dependency manifests;no packages,services or architectures were added. No setup work runs on an applet click.

Preparation measured22.03ms initially and17.40ms on the repeated host setup,excluding whole-tree copying/inventory. These are setup-only timings,not guest UI speedups. Runtime code is unchanged.

Normal desktop proof:Run → control themes.cpl,choose Windows Default,Alt+P,Visuals and USB Network Neighborhood selection. PID279730 runs UID1001 from this release,with exact source/assets and31 configuration entries unchanged. The visible344×400 window also matches the original RGB pixels exactly at the user's unchanged True Color rendering preference;this is same-RGB compatibility,not matched-depth acceptance. Before/working snapshots theme-v36-before-20261219 and theme-v36-visible-20261219 are verified,running. The applet is open for user testing without applying changes to the user's desktop.

Private guest evidence archive SHA256b281b0effd2bc2e517702a8882739b7db424254771fc69a206b430c208b0fd66;delivery archive723869b7460a1278981b29f8c0d536ca4425ff3fc72c0e4e4cae2f4cd349c512. All artifacts are under private/theme-default-small-20261219/. `native-and-live.png` shows original left,current user VM right.

## Defect discovery and held attempts

The first API harness incorrectly assumed ExtractIconEx returned1 when requesting both sizes;native returned2 with valid large/small handles. That attempt produced no accepted grid and restored the VM. The corrected harness validates both handles and actual dimensions. Another private launcher had a syntax error before execution;it was corrected before normal guest interaction.

The first default workflow fixture wrongly required the chooser to reopen on the named theme. The existing ThemeSession contract intentionally starts at Current while preserving effects/history. The fixture now checks actual icon bytes,persistent effects and mask state,then explicitly selects the named theme for its native comparison. Product semantics were not changed to satisfy the fixture.

A subsequent fixture completed its effect checks but raced temporary-home deletion against asynchronous Wine prefix preparation. dev/owned_x11.py now stops/waits only Wine prefixes inside its owned temporary fixture before display/home teardown;redirected or unowned paths and failed shutdown are rejected. Five ownership regressions pass;the completed guest run exits0 at both sizes. No global Wine process kill is used. A later guest audit found no active abandoned fixture prefix roots. Production saver prefetch/close behavior is unchanged;animation preview remains separately deferred.

## Remaining work

Current Windows settings resource aliases/provenance,other theme full-window/native profiles,pointer and sound page completeness,tooltip fidelity,broader app body/font/metric inheritance,the complete30-customization acceptance record,full installer reproduction and functional-level switching remain open. No whole Themes or Control Panel parity is claimed.
