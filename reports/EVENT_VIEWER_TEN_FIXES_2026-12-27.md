# Event Viewer: ten shared theme targets

Status: implemented, partial acceptance. Not a completed Event Viewer or native
Windows pixel-parity claim. Main/browser-controlled test VM is unchanged.

| ID | Target | Shared correction |
| --- | --- | --- |
| E01 | Root, pane, status and heading surfaces | ButtonFace/ButtonText and explicit bevel/header roles. |
| E02 | Search entry and caret | Window/WindowText, highlight selection and semantic inset edges. |
| E03 | Filter fields/arrows | Shared Window field, ButtonFace arrow and semantic edges; existing ChoicePopup retained. |
| E04 | Active table/tree selection | Hilight/HilightText. |
| E05 | Inactive selection | ButtonFace/ButtonText instead of fixed gray/black. |
| E06 | General/Details text views | Window/WindowText and shared text selection. |
| E07 | Notebook tabs/stack | Face/text/bevel roles rather than fixed gray/white. |
| E08 | Actions sidebar and links | Window/text, highlighted hover/active, GrayText disabled. |
| E09 | Standard/header buttons | Face/text/bevel, pressed edges and disabled ink roles. |
| E10 | Event Properties | Shared SystemDialog, semantic caption roles and redraw listener with destruction cleanup. |

## Implementation and reusable boundary

`SystemWindow` and `SystemDialog(variant='console')` share a pure semantic CSS
builder in `control_panel/gtk_theme_css.py`. The default prompt variant is
preserved; the console variant preserves its existing layout/font CSS. Event
Viewer owns geometry, not a second fixed RGB palette. The map, reuse guard and
consumer registration recognize the shared window host. Registration does not
accept its pixels. No runtime dependency or private asset was added.

## Passed

- Host scoped runner:475 passed,0 failures/errors,1 skipped optional GTK/Pycairo
  module. The runner now records a module-level SkipTest instead of crashing.
- Actual GTK-capable guest:48 Event Viewer/model/route/CSS tests passed, including
  the module skipped on the host. These overlap the host suite; do not add the
  two totals as unique tests.
- Frozen candidate:220 assertions at800×600 and221 at1280×720. True Color themes
  cover stock,all13 shipped presets and a custom independent palette, live
  existing-window query/selection retention, fresh-window body/field styles,
  Properties keyboard close/focus and listener cleanup. Representative search
  and Details Window colors are checked in actual root-framebuffer pixels, not
  only CSS. Full-window, fresh-window and Properties captures are preserved.
- Input regression uses XTest for filtering, open/close, sorting, menus, clipboard,
  save/export, actual Save As Enter/Escape, retry, close during read, large log
  filtering and popup destruction. Log input is synthetic; this is not normal
  authenticated-desktop/backend authorization acceptance.
-110 existing shared-prompt assertions pass after extracting the standard CSS.
- GTK reuse/new-color and consumer-registration guards pass. The authored-code
  audit reports783 unreviewed production occurrences vs861 on the prior source,
  with0 new undocumented occurrences. These are review sites, not defect counts.

## Failed / unaccepted

-256-color final-frame fidelity: Dangerous Creatures search background has
  computed/resolved Window184,184,184 but actual framebuffer188,188,188. The
  accessory palette conversion changes an unqualified GTK surface. The failing
  run is retained. No whole-widget palette bypass or RGB-based preservation was
  introduced. True Color passes do not accept this mode.
- Scrollbar stippling: both sealed older Linux source and candidate render solid
  gray in the sampled exposed tracks, failing the older stipple expectation.
  The new fixture labels this as a Linux baseline comparison, never native
  scrollbar acceptance. Full scrollbar geometry/state qualification remains open.
- Stock Linux before/after open and selected crops differ at4387 of325600 pixels
  each, including text fringes across fields,headers and Details. No exact-match claim. Native
  font/geometry, all button/selection/hover/pressed pixels, live-open Properties
  recoloring and whole-control Windows2000 reference acceptance remain open.
- Event Viewer did not ship with Windows95. No fabricated Win95 Event Viewer
  reference/profile acceptance; RTM/OSR1/other release evidence is not inherited.

## Evidence and performance

Private root:`private/event-ten-20261227/`. Runtime source/art are frozen under
`/opt/win95lx/qa/event-ten-20261227-v1` in the guarded isolated KVM guest. Each
actor runs as win95 under a bounded service, private HOME/runtime/bus and owned
Xvfb. It never controls the main VM or the host desktop. Source/art inventories
are checked before and after. Earlier failed runs are diagnostic, not passes.

- `unit-final-v2/result.json`:host results and input hashes.
- `../clock-vm-20261220/event-ten-guest-units.log`:48 guest unit checks.
- `evidence/event-ten-20261227-v8`:passing two-size
  input/theme matrix; `capture/report.json`, `themes.json`, full PNG captures.
- `evidence/event-ten-20261227-prompts`:110 shared-prompt checks.
- `evidence/event-ten-20261227-baseline-v3`:sealed older Linux stipple failure;
  `evidence/event-ten-20261227-matching-baseline`:stock capture with matching
  pointer parking; `evidence/linux-stock-diff-matching.json`:unmasked stock comparisons.
- `evidence/event-ten-20261227-256-probe`:retained failing256-color regression.
  Set WIN95LX_EVENT_PALETTE=1 in the owned actor environment to reproduce.
- `evidence/event-ten-20261227-meta`:frozen actor/source/art inventories.

Loading10000 synthetic events took0.771s/0.908s at the two sizes. UI heartbeat
worst observed gaps were33.5ms/37.7ms;44/49 ticks occurred. These are fixture
measurements, not a startup benchmark or proof of no performance regression.

## Follow-up order

1. Qualify semantic GTK paint operations through the indexed palette boundary;
   add a retained failing256-color probe before changing conversion behavior.
2. Compare stock text fringes/fonts and full control states against the separate
   period Event Viewer reference. Keep appearance and geometry results separate.
3. Resolve scrollbar profile/stipple discrepancy through the shared scrollbar
   workflow. Do not change every consumer based on one narrow track sample.
4. Only after those gates, promote the candidate for ordinary desktop testing.
