# Control Panel parity work index — 18 December 2026

The current guest is b715036645a8f032 (complete 157-file source audit and verified working checkpoint). There are 20 catalogue entries, 14 registered applet routes and 6 unregistered software gaps. **No whole applet has recorded 100% acceptance across all requested releases and component combinations.** Registered does not mean complete. The table is a source/evidence work index, not replacement acceptance evidence.

Current independent work streams are composite functional-level preferences in Windows Setup, the measured 50-locale Regional roster and normal-window Run/global-key ownership. Calculator package install/remove/reinstall and close-first protection, Regional per-page commits and Keyboard read-only information have bounded actual guest acceptance; see REGIONAL_KEYBOARD_DELIVERY_2026-12-18.md and CALCULATOR_ACTUAL_PACKAGE_GATE_2026-12-18.md. Date/Time modifier routing and Accessibility radio mnemonic fixes have been delivered; see APPLET_KEYBOARD_DELIVERY_2026-12-18.md. Desktop and shared modal lifecycle fixes are also delivered separately. Reuse unchanged measurements and validate only affected consumers before the final full-window/physical-input gate.

| Applet | Available scope | Remaining work to qualify |
|---|---|---|
| Accessibility Options | StickyKeys, Slow/Bounce, MouseKeys and idle reset use XKB. | SoundSentry, test edits, modifier routing, speed controls and advanced filtering remain incomplete. |
| Add New Hardware | No registered Add New Hardware route. | Device discovery wizard, rescan, driver inventory and supported setup actions. |
| Add/Remove Programs | Install/Uninstall, local DEB maintenance and actual Diagnostics/Calculator component integration. | The remaining Windows Setup choices, Have Disk, Startup Disk and functional profile activation need real consumers. |
| Date/Time | Calendar, clock and time zone controls with transactional backend. | Normal-session authorization, actual guest time and zone rollback and release-specific DST lists remain unqualified. |
| Desktop Themes | Plus presets, Save/Delete and import have bounded evidence. | Preview remains held with 11 of 13 presets mismatching. Need full visual and apply/reopen checks for installed components. |
| Display | Background, settings and screen saver paths. | Monitor power timers, complete appearance options and live mode recovery need qualification. |
| Fonts | Fontconfig inventory, preview, personal install and removal. | Install New Font opens a single file chooser. Native multi-selection, toolbar, properties, print and Undo remain unfinished. |
| Internet | No registered Internet route. | Browser-dependent pages, home/search settings, proxy, connection and certificate integrations. |
| Keyboard | XKB repeat and language preferences with taskbar indicator. | Driver replacement, physical device behavior and full language/indicator focus and layout coverage. |
| Modems | No registered Modems route. | Port discovery, speed and dialing controls, diagnostics, driver policy and absence handling. |
| Mouse | X11 mapping and speed, cursor library, custom scheme save/replace/delete. | Pointer trails, device-driver integration and profile-specific asset and visual checks remain. |
| Multimedia | Endpoint selection, volume and mute with readback. | Recording formats, application routing, video size, MIDI and analog CD controls are unfinished. |
| Network | Read-only inventory in delivered route and separate scoped secondary-adapter experiments. | Read/write policy delivery, wireless UI, binding, WINS and enterprise support remain bounded. |
| Passwords | No registered Passwords route. | Account password and profile policy integration. Raw tab names alone cannot verify which dialog was captured. |
| Power | Original APM resources identified, no registered route. | Battery, mains, power policy and capability-specific APM equivalents. Power sheet visibility was not established. |
| Printers | Queue inspection, own job cancellation, default, test page and create-only wizard. | Print properties, port setup, queue administration and physical printer checks. |
| Regional Settings | User number, date, time and currency formats consumed by selected applications; native per-page save and active-page Cancel delivered. | Field mnemonics, remaining fixed-list keyboard actions and editable focus lifecycle, preview/text variants, additional calendars and broader consumers. The historical 50-locale roster and formatting have bounded delivered evidence. |
| Sounds | Event mapping, scheme management and WAV decoding. | Real audible output and complete event and scheme UI coverage still need checks. |
| System | Real PCI, block, network and input device inventory with performance information. | Category expansion, radio mnemonics and stable selection are delivered; connection mode still flattens devices. Removal, printing, boot profiles and configurable performance pages remain separate gaps. |
| Users | No registered Users route. | Local profile creation, copying, removal and login policy. |

## Functional levels and acceptance

Track Windows release (RTM, retail SP1, OSR1, OSR2, OSR2.1, OSR2.5), shell generation, Plus95 components, IE4 Desktop Update, Active Desktop and folder Web View separately. The prepared classic, IE4 and Plus VMs are three OSR2.5 configurations. They cannot establish RTM/OSR1 behavior. Missing reference profiles remain not_tested; do not enable a release selector just because preference serialization exists. There is no OSR3 profile in the project model.

Each applet requires an explicit inventory of native controls, tabs and child workflows; feasible Linux effects; keyboard mnemonics and focus order; default, Escape, Enter, Tab/Shift+Tab, Ctrl+Tab and arrow behavior; Apply/Cancel/reopen persistence; real failure recovery; measured reference images and real guest pointer tests. Disabled controls need an accessible reason distinguishing missing software from absent hardware. Do not count a stored preference as a working effect.

The private audited matrix records 20 applets ×14 exact evidence profiles, 46 authored tab surfaces and additional child/wizard windows: private/applet-profile-audit-20261218/control-panel-parity.json. It preserves source identity and marks applicability unknown where a release was not inspected. The keyboard source inventory has 27 page/class groups; it uses a different grouping and does not claim every native page is present. Both are linked from detailed reports and the feature ledger, not loaded on a click/render path.
