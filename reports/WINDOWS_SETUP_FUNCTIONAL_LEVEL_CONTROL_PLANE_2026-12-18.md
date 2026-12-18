# Windows Setup functional-level control-plane increment — 18 December 2026

Private tested candidate; not deployed. No shared source, frozen Calculator baseline, guest, package or original-VM changes. Scope: `private/functional-level-control-plane-20261218/scope.json`.

## Audited facts

| Dimension | Actual model/catalogue status | Evidence limit |
|---|---|---|
| Windows release | The working-tree FunctionalProfile model retains rtm, retail_sp1, osr1, osr2, osr2_1 and osr2_5 separately. | This module is ABSENT from the pinned deployed/system-polish and frozen Calculator setup-polish source. It is unshipped helper code, not an existing working release selector. |
| Plus95 | Separate boolean in that model; ledger separately tracks pack and optional component inventory. | A true pack flag is not acceptance or installation of every Plus component. Unknown component inventories remain unknown. |
| IE4 Desktop Update | Separate boolean; model configure_window can set toolbar/address bar/WebView fields, but no deployed global profile activation wires it. | It is a shell component dimension, not a synonym for OSR2.5 or a generic installed IE browser. Classic menu/chrome and all consumers are unfinished. |
| Active Desktop | Separate boolean requiring Desktop Update. | No delivered complete HTML desktop-content consumer; cannot enable a row from profile metadata. |
| Folder Web View | Separate boolean requiring Desktop Update, independent of Active Desktop. | Existing per-window consumer fields are not a globally verified persisted functional-level switch. |

The design-only `functional-profiles.json` has39 feature rows and4 shell-generation/Plus presets. It has no release dimension in preset definitions, and no explicit ActiveDesktop/WebView preset values. The labels therefore cannot select or accept RTM/OSR releases. All43 current rows are intentionally unavailable; none currently claims user_selectable+global_binding accepted.

The pinned planning-ledger snapshot validates:33 features,14 profiles,3 prepared references, missing variant default not_tested. Prepared configurations are osr2_5-classic, osr2_5-ie4 and osr2_5-ie4-plus95. ActiveDesktop/WebView fields for prepared IE4 profiles are None, not independently qualified true/false states. Plus component inventory may be None. RTM, retail SP1, OSR1, OSR2 and OSR2.1 and the missing classic+Plus variants do not inherit prepared/accepted evidence. A prepared reference is not a passed feature gate. No native release/build numbers or absent-media workflows were invented.

## Small implemented safety increment

The existing Catalogue.from_data comment says catalogue metadata cannot grant a runtime capability. Its implementation contradicted that: changing only `user_selectable` to true and `global_binding` to the string accepted made an unbound feature available. A test reproduced this before modification (`before-model-pinned.log`).

The private candidate changes ONE module, `control_panel/addremove_preferences.py` SHA256 `000cf80a4a6829e8ef7c8e7a73b05b9f053d975ac36ff559fdc6aa0f3db46bcd`: design metadata always produces unavailable rows with the existing explanatory reason. Real package backends remain responsible for constructing enabled leaves after authoritative service/payload readback. The Diagnostics binder test verifies its real leaf can still be enabled while a metadata-only accepted claim remains unavailable. Calculator's frozen source was copied as this candidate's baseline and remains unchanged in its original directory.

Current catalogue rendering/control availability is unchanged because all43 current rows were already unavailable. This is a concrete prevention of false capability visibility, not another installed component, a release-switch delivery or an excuse to enable all rows. The feature ledger remains planning/test data; no applet imports it.

## Tests and next actual functionality gate

Five new tests pass (`after.log`), including the metadata-acceptance failure/fix, real binder preservation, all96 release/Plus/DesktopUpdate/ActiveDesktop/WebView combinations (60 valid round trips,36 dependency-invalid cases), missing/incomplete/unknown profile data and synthetic exact-profile evidence with no inheritance across the other13 ledger profiles. The model is copied into test-inputs with its source hash because it is unshipped; it is NOT added to candidate runtime. The ledger snapshot is also a test input only. Initial missing-module receipt is retained rather than pretending deployed availability.

102 existing Add/Remove, Setup, component activation and runtime tests pass against pinned private modules (`regression.log`). No new visuals/controls were introduced and no native/physical/guest claim is made. No new runtime dependency/service/asset was added.

Smallest next genuinely functional profile increment remains a separately named, typed Folder Web View default binding: first inventory its ordinary per-window creation/open/reopen paths and intentional per-window overrides, then make pending/Cancel side-effect free, Apply update+verify affected current/new owners, persist/reopen with failure rollback and explicit disabled dependencies. It must not be labeled a complete IE4/classic/OSR/Plus switch. Folder-surface ownership work is still independently held; do not wire global activation while it can raise the fullscreen canvas or overwrite per-folder choices. Original classic/IE4 reference gates, actual keyboard/pointer and resolution checks are required before delivery. Active Desktop/whole-release/whole-Plus controls remain unbound until their real consumers exist.

For native Windows Setup component progress, retain the independently tested Diagnostics and pending Calculator package path and add real package bindings one at a time. Do not conflate native optional Accessories/Games groups with the catalogue's compatibility axes, or generic DEB installation with Have Disk. Full applet parity remains incomplete.
