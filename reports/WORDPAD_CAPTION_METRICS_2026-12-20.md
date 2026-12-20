# WordPad variable caption geometry — 20 December 2026

Status: isolated candidate,full visual gate still failing;regular V38 unchanged.
This is not complete caption/icon/pressed-state or app/theme acceptance.

## Native evidence before integration

Private root: `/home/dwilson/Documents/Windows95/private/wordpad-current-20261220`.
Plus13-preset evidence established18/19/20/22/23px caption requests. The normal
Themes launch did not expose a Desktop Themes dialog in classic/IE4 references;
those failed attempts and exact checkpoint restoration are preserved under
native-caption20. They are not acceptance of a Plus feature in those profiles.

`native-caption20-api/{classic,ie4}-caption20api` instead applies the independently
recorded340-byte NCM,76-byte icon metrics and25 colors via native system APIs.
Both existing/fresh states finish and restore the framebuffer exactly,with
unchanged media and running status. They independently report20px caption
request,SM_CYCAPTION21,18px small icons,and menu y90. Menu widths differ from the
Plus profile and are not averaged. The inherited DONE description says13presets;
that wording is inaccurate for this two-state custom-API probe. The source loop,
receipt states,metadata and images establish one custom state/two lifetimes per
profile,not13 themes. These are OSR2.5 configurations,not RTM/OSR1 evidence.

## Implementation and regression

WordPad opts into the existing shared CaptionMetrics layout. The GTK adapter
updates its requested caption height on theme changes,and uses one CaptionLayout
for command painting,pointer targets,icon/text placement and system-menu anchor.
Normal glyphs are preloaded before painting. Other accessories retain their
existing geometry. Preparation adds no package,service or timer.

A regression executes the actual adapter handler at window-local577,21 in a20px
caption. The former fixed18px handler treats it as Maximize;the new layout maps
it to Close. The same actual XTest point fails on frozen year96 source (window
remains realized/maximized) and closes the new candidate at both800 and1280.
All three runs use the same actor and controlled theme selection;the failed
before capture/trace and successful readbacks are preserved in caption1-evidence.

215-file candidate-caption1 differs from the prior frozen source only in
accessories.py,window_caption.py and wordpad.py. The qualified palette binary is
unchanged. Complete source and assets inventories validate before/after guest
runs. Tar's data filter stripped group-write bits from four inherited files;
staging stopped before GUI execution. Content was verified against the trusted
manifest before restoring only those staged modes. The failed stage remains
preserved;no manifest was repaired by hashing unknown outputs.

## Results and limitations

55 targeted tests pass,including the actual-handler regression and command-edge
checks. The existing24 native caption title/command regions remain exact in
caption1-primitive-gate. These are scoped primitives,not all new composed states.

All13 preset retention flows repeat at800×600 and1280×720 with52 screenshots and
two successful Close-edge input tests. `caption1-comparison/summary.json` retains
52 full600×411 comparisons:8 exact,44 failing,no masks. Compared pixels12823200;
differing pixels fall from1233180 to714296. Matched-native800 comparisons and
Linux1280 fixed-window compatibility against native800 remain separate scopes.
All requested font/metric/color values still match native readback.

Fresh Leonardo drops23071→921 differing pixels,Golden Era27051→940,Inside your
Computer22871→278,and Windows95 25736→1000. Stock and Dangerous remain exact.
Sports existing-window count worsens37983→48595 per size;this is preserved in
caption1-before-after.json and keeps promotion held. Its color/lifetime cause
has not been isolated;do not call the whole change regression-free.

The prepared source icon remains16px. Native18/20px icon operations require
qualification;there is no claim of scale-perfect icon rendering. Travel's16×15
caption-command glyph is absent from the prepared catalog;the renderer explicitly
reports an unqualified fallback in both guest runs. Pressed commands,native edge
hit tolerances,remaining menu metrics,existing/fresh brush lifetime,keyboard
system-menu parity,physical/DPI/viewer scaling and performance remain open.
No speedup or zero-cost claim is made. Broad make check-ui was not run against an
unqualified host setup;the source-bound guest and named primitive gates above
are the actual validation. Full promotion remains held.

## Next measured fix

The menu width discrepancy is not explained by requested-font inequality.
`menu-padding-discovery.json` compares78 independently measured native item widths
against complete-label widths plus twice an alphabet-derived character cell:
(width(52ASCII letters)//26+1)//2. All78 width plans agree. Runtime still uses
fixed6px left/right padding. Qualify the whole menu band and classic/IE4 font
profiles before replacing that constant;do not apply per-label pixel offsets.
Then qualify icon18/20 operations,Travel glyphs and creation-time brush behavior.
Other applets,functional levels and whole Themes remain incomplete.
