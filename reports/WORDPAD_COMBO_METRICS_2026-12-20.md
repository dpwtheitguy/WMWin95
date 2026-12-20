# WordPad birth scrollbar metrics — 20 December 2026

Status: scoped improvement validated; WordPad and Desktop Themes remain incomplete. Visible user VM remains V38.

## Change and original evidence

New WordPad combo controls use the scrollbar width at creation. Existing controls retain their width after a theme change. A 16px control and a freshly constructed 13px control have different button edges and arrow glyphs; scaling the old glyph would be wrong.

`native-scroll13/{classic,ie4,plus}-scroll1` under the private WordPad packet records independent stock and two contrasting color vectors at width/height13. All three OSR2.5 references agree. The producer derives two additional coordinate-role planes bound to the unchanged original family/size PNGs. It verifies dimensions, source identity, native conditions, birth metrics and per-profile agreement before publishing. Unknown fixed pixels still have to match the source. No resized or duplicate original bitmap is introduced.

The window selects only its birth-metric variant during construction, so warm paints and live color changes do not load assets or reconstruct metrics. Unsupported widths stay explicitly unqualified, with safe stock drawing bounds. A missing 13px plane cannot silently count as accepted. Text-edit clipping follows the selected button width.

The Plus `native-theme-fresh1/plus-fresh1` probe applies Dangerous Creatures Colors/Fonts/Metrics through the original Themes UI, then closes and reopens an empty WordPad. Snapshot restoration has zero framebuffer differences and unchanged media. Full native colors, fonts and metrics, including icon-font settings, match the actual guest. This fixes the earlier fresh-reference condition gap. These are OSR2.5 component configurations, not RTM/OSR1 evidence.

## Tests, packaging and composed windows

- WordPad unit suite:33 passing tests, including metric-variant selection and refusal to publish mismatched native metrics. An initial invocation omitted PYTHONPATH and failed to import the package; the corrected run passes. That harness failure is not a product failure.
- Native art gate4:981 comparisons,1061622 pixels,zero differences;525 native palette API answers are counted separately.
- Complete assets6:3101 files/3100 records,363 native pins. Manifest SHA256 `576f59fd55893aeed4ae9ef2269b9182e8024e48f7b997384a9054412ab4301d`. Two standalone frozen-producer reproductions agree on all36 outputs. The first standalone import exposed an omitted LiveContext source dependency; its frozen closure and setup/cache inventory were corrected before both successful reproductions. Inherited source artwork is unchanged.
- Frozen candidate15:205 source files,3101 assets. Archive SHA256 `b255865c77f2e225cf0963da2483d8d0ce2dc5bc965da35d4fd8ddf16b16d18f`. Guest source, full asset inventory and internal provenance pass before launch. Source/assets remain isolated from the visible release.
- UID1001 guest tests at800×600 and1280×720 pass arrow click, Escape dismissal, adjacent entry focus, File→Edit hover transfer, editor typing and Ctrl+A/C. A second live theme preserves text, selection, focus, pending style and undo history. Input evidence is XTest in owned displays; it does not replace hardware/tablet tests.

`official15-{existing,fresh}` and `official15-1280-{existing,fresh}` each compare the entire600×411 window:246600 pixels,zero differences,zero masks. Existing-window reference SHA256 `4abcaa8190b7000897b9890e493b2f68500fe0e50be12239860c088567b09274`; fresh reference `58e6e54c8aee9ecf4e4ac5b907fd40494d056cd31b570a408108e29fdf45b354`. Each directory has `report.json` and `comparison.png`. Original desktop is800×600; the larger guest run checks identical logical window geometry, not a native1280 desktop or fractional/viewer scaling. Original depth8; guest X11 depth24 with indexed brush rendering. Full conditions: `fresh15-conditions.json`.

Guest archives:800 `d9a88b2bfb72dd2205edd394a35a584b3748a6b8a8b6006a3337b27875288cd4`;1280 `fc579313ba5129977cb0d2b4db7e97d362555e980b6d45431a6169ea58c92692`.

## Defect discovery, performance and next work

The actual open size-popup screenshot exposed a remaining GTK escape: white/blue modern list styling, excessive row spacing and inactive-looking owner caption. Passing arrow/Escape/focus checks does not accept popup appearance. Preserve `evidence15/capture/size-popup.png`; replace the dropdown using measured native list geometry/roles and owned input handling. Original stock/live/fresh open-popup probes have been prepared in all three references; all six states per profile completed and restored with zero framebuffer differences and unchanged media. These captures are reference preparation, not implementation acceptance. Check selected10 versus GTK's initial8 as well. Family-font selection is also still a limited implementation, not a hardware restriction.

Candidate15 at800: constructor48.52ms, first top-level draw76.87ms (single launch), warm ruler median2.51µs across five100-draw batches. No new runtime package, service, timer or paint-time I/O. Those measurements do not establish boot performance, idle CPU or a general no-regression guarantee.

Remaining: native popup visuals/focus/held input/teardown, all13 complete presets at both sizes, larger captions/icons, typed document rasterization, truecolor/cross-depth lifetime, Save/Cancel/session persistence, functional applet workflows and modern/fractional scaling. Do not mark either applet complete or promote the visible VM from these empty-window matches alone.


## Follow-up: native size inventory and entry focus

Native `native-combo-vectors1/{classic,ie4,plus}-vector2` records16 numeric sizes:8,9,10,11,12,14,16,18,20,22,24,26,28,36,48,72. Selected10 is index2. Win95 populates this list lazily: the first closed state can report count0. The first probe assumed a positive closed count and failed; all three references restored exactly. Version2 allows unopened emptiness and captures six valid stock/vector closed/open states in each profile; all restore with zero framebuffer differences and unchanged media.

`combo-native-vectors-analysis1.json` finds complete role-coordinate consensus for the50×171 popup across all three profiles, nine comparisons/76950 pixels,zero unknown coordinates. The actual rendered list starts at[336,163],13 visible rows of13px,initial top index2. CB_GETDROPPEDCONTROLRECT reports[336,142,50,197],which is not its actual rendered list rectangle. Do not derive pixel layout from that requested rectangle alone. Scrollbar shades also need their own role evidence;fixed black/white or replacing all light gray with ButtonFace would be wrong. This is preparation for a working popup,not its acceptance.

Candidate17 adds the two omitted sizes22/26,keeps the selected model row synchronized without rewriting a matched Entry value,and preserves custom half-point text outside the list. A real input test then exposed Ctrl+A being routed to the document rather than the focused size Entry. Native `native-combo-edit1/plus-edit1/custom.json` reports selection[0,2] and retains18.5 after Enter;the original input probe also restores exactly. `select_all` now honors Gtk.Editable focus and preserves document selection. It retains the existing document path when no Entry owns focus.

Candidate16 input failures are preserved: `wordpad-colors16-evidence.tar` SHA256 `3014e69b2e13003ab522330e25223b42918724206fa30b8697116be8b062c463`;diagnostic archive `a1c4090e2b37e32c7f1a36e8f7dafe0ded76c943e78ca510f319699063729c2f` records erroneous1018.5 before Enter. Candidate17's first script fixed that case but incorrectly tried its second Entry edit without clicking back after Enter had returned focus to the editor;failed archiveSHA `1973396f59c699c35b793d8f22fa1338ee4cc30d506529d025450e5839ca0f3f`. The corrected input script explicitly clicks and verifies Entry focus for each edit. That second script failure is not counted as another product defect.

Final source17 remains205 files;archiveSHA `d365d161365e89007064bb688d4af675816a941217a537792a8313af61f53092`,same qualified complete assets6. The independently pinned corrected actor runs the unchanged frozen source in owned800/1280 guest jobs. Ctrl+A selects the Entry,18.5 produces pending half_points37 with no stale list row,and returning to10 restores half_points20/active row2. Popup Escape and adjacent-field input,document typing and live-theme preservation pass.36 WordPad unit tests pass,including focus-owner dispatch and exception-safe synchronization.

Passed source17 archives:800 `5769538327dbd03668c9fad660dfd59df3c0ad1b451f19f8e3ce602eb753ea42`;1280 `dd3ee5e682fc095f580846442b0d619b96297d4ec5bb63a03734c5b8e9a6e667`. `official17-{existing,fresh}` and `official17-1280-{existing,fresh}` each retain the exact246600-pixel,zero-mask empty-window comparison. Open popup artwork/owner activation is still failed,not accepted by the input pass. Cut/Copy/Paste focus ownership,all presets and the other remaining applet workflows still require their own checks. No visible VM publication.
