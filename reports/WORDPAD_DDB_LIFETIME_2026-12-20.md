# WordPad DDB lifetime and first exact full-window states — 20 December 2026

**Scoped success, incomplete app/themes.** The real guest WordPad's empty restored600×411 settled Dangerous Creatures window now matches the original at800×600 and1280×720:246600 pixels,zero differences,no masks per comparison. The empty stock window also matches the Plus stock reference exactly. This does not accept typed-document glyphs, all themes, larger caption metrics, fresh-window parity or full app functionality. Visible V38 remains unchanged.

## Defects and reusable corrections

1. The editor marker extends one row beyond the old2px artwork. Its9-pixel fringe retains birth ButtonText device indices. Existing/fresh/green→red/custom→default native sequences independently qualify that operation in each prepared configuration. PreparedFrames now publishes immutable extra sprites with the main frame; failed groups retain the prior complete set. Each blit is bounded, including Cairo SOURCE contexts. The SOURCE test is a guard, not the cause claimed for the later caret defect.
2. The editor's bottom row uses ButtonLight,with ButtonShadow/Hilight corner pixels. A first ButtonFace implementation passed named themes but failed six contrasting vectors590 pixels each. The failed typography-gate3 is preserved; typography-gate4 passes90 comparisons/727848 pixels.
3. The source16px WordPad icon has24 blue191 pixels. Native8-bit loading converts them to the closest entry in the current default20-entry palette, then retains device indices. This was previously affected accidentally by the whole-window256-color shortcut. The original source PNG remains unchanged. New source-bound PaletteIcon prepares conversion at creation and recolors cached indices on later palette changes; painting only consumes prepared surfaces.
4. A native custom-blue test distinguishes old versus fresh icons: existing128,fresh183 under Face180. Reverting after custom birth yields physical(167,200,240),proving stored index9 rather than a fixed RGB snapshot. Independent GetNearestPaletteIndex data covers175 logical-palette cases per configuration,including nearest/tie cases:525 native API answers agree. Microsoft documents the closest-logical-palette operation at https://learn.microsoft.com/en-us/windows/win32/api/wingdi/nf-wingdi-getnearestpaletteindex ; API documentation alone is not pixel evidence. The runtime source/size/palette scope is explicit; arbitrary icon sources, truecolor and cross-depth lifetime remain unqualified.
5. The remaining caret pixels were not just a blink-phase discrepancy. Actual GDK diagnostics found x93 versus native x95. Text-window origin86 plus margin7 was wrong; margin9 restores x95. Root screenshots confirmed a visible caret at93 during the failed wait. The actor now records focus, caret geometry, cursor-visible property and normal blink settings, then waits for the requested natural phase. Blinking remains enabled at1200ms; no fake caret or image mask is introduced.

The icon model, artwork and CSS are prepared before the new public surfaces are installed in the synchronous appearance callback. Teardown releases icon/art references. No new timer, runtime package, service or click-handler dependency installation.

## Original evidence and setup

Evidence root: `/home/dwilson/Documents/Windows95/private/wordpad-theme-colors-20261219`.

Native icon palette/near/cache and logical-palette API captures completed independently on classic,IE4 and Plus OSR2.5 references. Every completed capture restored framebuffer0 differences and unchanged media. All have the measured WordPad4.0.950.0/GDI4.0.950 identities; this does not establish RTM/OSR1 or other unavailable profiles.

`config/wordpad-color-role-reference.json` binds the source icon, birth fringe, all native states and API records. Installer/cache inventories include the new private inputs and source asset; unchanged cached originals cannot silently satisfy a different reference hash. Full asset reconciliation has3099 files/3098 records,333 native pins,two agreeing setup reproductions. ManifestSHA256 `e61c5fb11fd2e42e80d4b24a548b1be68808ebfec4da57a0b0561ad1fc678e2d`; only the inherited manifest changes. Runtime fallback paths are not treated as native acceptance.

`tools/check_wordpad_art.py` enforces asset/reference identity,complete bundle validation,source hashes and native conditions. Recorded prepared art/fringe/icon gate:963 comparisons/1006812 pixels/zero differences;525 API cases are separate from pixel and unit totals. `tools/check_wordpad_typography.py` adds the editor-bottom row to the existing chrome gate:90 comparisons/727848 pixels exact. Neither gate accepts a composed window by itself.

## Actual guest and exact full-window evidence

Frozen candidate13:205 source files,3099 assets; archiveSHA256 `c1d5ac7070b9758f9ad754d97d61ea5652cf616ed3f0da1697723a98fc1b7431`. Complete inventories/provenance verified on guest. Ordinary Shell launcher in owned non-admin UID1001 displays succeeds with durable child0 at800/1280. XTest File click→Edit hover→Escape and editor typing/Ctrl+A/C pass. Live theme changes preserve text, selection, focus, pending style and undo-entry history.

800 archiveSHA256 `1366f75f62b5d58f3f68bb815cd3abaa6021af0df99f248d89ad092a885d6017`;1280 archiveSHA256 `cdf770d31aaa2a52a6fab85b7611a361578132c6819b3a90085a24157cc96c95`. Full framebuffer sizes are preserved. The larger test compares the same600×411 native window geometry, not a native1280 desktop or viewer/fractional scaling.

Official `tools/compare.py` results:

- `official13-800`: settled existing Dangerous window,246600 compared,0 masked,0 differing.
- `official13-1280`: same recorded window at1280,246600 compared,0 masked,0 differing.
- `official13-stock`: empty default window against the Plus stock capture,246600 compared,0 masked,0 differing.

Native settled referenceSHA256 remains `4abcaa8190b7000897b9890e493b2f68500fe0e50be12239860c088567b09274`. Actual800SHA256 `681e40491f0968c59fdf34d0f701b7d51b17c295c56230873085d4a51d7a8872`;actual1280SHA256 `f435fd1bf500831ce8066e0ff76c411fd215760580458fd1c0b9b85890ec9641`. Comparison images and full reports are preserved; no baseline was overwritten. Default-global icon-font equivalence is not established by the stock WordPad image; the relevant displayed control fonts/geometry are measured separately.

Candidate11/12 caret-phase checks failed and were not accepted. Candidate12 failure archiveSHA256 `d625ca6c06d8b28b90b75e2375f0e7efb5e7aed02bbab780fad3786c735292e5` preserves the diagnostic root_cursor[93,198,0,15] and visible x93 pixels; candidate13 records[95,198,0,15] and passes. Native API harness compilation first rejected an unused function; no reference VM ran that rejected build.

## Remaining work, tests and performance

A fresh themed window still differs149 pixels against the current fresh NCM reference:134 in the two combo arrows plus15 caret-phase pixels. Global icon-font requests also need matching before a fresh full-window claim. The arrow geometry changes with birth scrollbar width13 versus16. Separate native-scroll13 captures now cover default/fresh independent color vectors in all three configurations; all restored exactly. They are reference preparation, not an implemented or accepted13px variant. Next:bind that variant and test actual popup/input hit regions, then all13 presets and larger caption/icon metrics.

Current WordPad suite31 tests,PaletteIcon8,and property frames/producers20 pass. Role-stage cache2 and GTK palette-boundary4 pass. New contracts cover immutable fringe publication/group failure,bounded SOURCE blits,birth palette mapping,ties,transparency,cache reuse,invalid sources and explicitly unqualified depth transitions. API answers, native region comparisons and repeated resolutions are not counted as unit tests.

Candidate13 controlled800 constructor49.13ms/first top-level draw74.81ms (single launch); warm ruler median3.06µs across five100-draw batches. Prior matched V38 baseline69.47ms/83.50ms/49.83µs. No general startup,boot,idle CPU or no-regression conclusion follows from one launch. New bitmap/palette preparation remains outside painting. Broader applets,all presets,document text rasterization,Save/Cancel/persistence,disabled workflows and modern/fractional scaling remain open; no applet completion or visibleVM promotion.
