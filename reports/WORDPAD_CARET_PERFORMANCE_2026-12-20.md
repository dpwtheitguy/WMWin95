# WordPad caret phases and repaint cost — 20 December 2026

Incomplete app/theme acceptance. Visible test VM remains V38; no session restart, release activation or user-file changes. This checkpoint implements the numeric field caret and fixes two repaint costs. It does not complete WordPad, Themes, Control Panel, functional levels or modern-display acceptance.

## Native behavior and implementation

Three independently captured OSR2.5 configurations (classic, IE4 and Plus) show a blinking caret both at a plain insertion point and at the end of selected field text. Native GetCaretBlinkTime returns500ms; GetPixel/GetTickCount sampling in these VMs observes transitions around549–550ms. Captures, raw samples, OS/component versions, fonts/metrics, colors, pointer policy, probe/build receipts and verified zero-difference VM restorations are under `private/wordpad-theme-colors-20261219/native-combo-caret1/`. These are not RTM/OSR1 references.

`control_panel/caret.py` schedules one active phase timer. Focus loss, unmapping, dismissal and destruction stop it; stale callbacks cannot revive a replaced source. `apps/entry_caret.py` binds that clock to the existing Entry, its owned popup and live GTK session preferences. Selected text now retains its native end caret. No timer polls inactive controls, no font/asset preparation occurs on a tick, and settings/signal hooks are disconnected on teardown.

Real non-admin guest input verifies both phases,500ms and200ms configured intervals, blink disabled, Escape, peer focus loss, hide/show and parent destruction. These are controlled session-preference tests, not Keyboard Properties Apply/Cancel/persistence acceptance. The new field follows existing session settings; aligning a fresh session's default rate with the recorded native500ms remains separate work. Linux interval measurements are not claimed equal to native VM timer quantization.

## Repaint defects found and corrected

The first animated candidate converted the full600×411 window on every field redraw. In the unaccelerated bundle,16-color conversion consumed about17.76ms of CPU per second. The pointwise16-color/RGB565 paths now quantize the damage region plus a sampling guard. The256-color path retains its previous whole-window color-count and qualified-pixel semantics.

Initial tight cropping failed fractional-scale pixel tests. The corrected code retains the full-window source geometry while quantizing only damage pixels, preserving Cairo edge/filter behavior, including RGB565 rounding. Four tests cover50 pixel-preservation combinations plus conversion bounds, unchanged256-color behavior and empty clips. This is preservation against the previous filter, not independent native acceptance of every transformed scale.

A further4K test found that an interior child redraw allocated a full-window dynamic frame coverage mask even though the four-pixel border had no pixels to paint. `frame_damage_visible` now checks the clip before that allocation, with a device-pixel guard; ambiguous/sheared cases keep the ordinary path. Two regressions cover output preservation under transforms, guarded edges and avoiding the allocation for client-only damage. Caption/border damage still uses the existing frame painter.

## Engine identity and controlled performance

The earlier209-file QA bundles omitted the optional palette accelerator normally built by guest setup. Their older captures did not record a loaded-engine fingerprint; their bundle measurements cannot accept an installed engine profile. They must not stand in for the installed accelerated profile. Actual V38 readback finds the installed library at `/opt/win95lx/releases/72f13a0751dbfdfa/src/win95lx/assets/libpalette.so`, SHA256 `ed8e64174a901253cd57abc14da519ca9f028d0c5ff95d759670db3fd081d6c0`.

The same C source was independently compiled with the guest Ubuntu13.3 compiler and the setup flags. Source hashes match V38; the new binary is **not** byte-identical to V38. Its SHA256 is `78b964e8af37e5882da2bf734b22fab02fa762a8df222c0361e511b37418d8d4`, ABI1. Candidate30 adds only that library to the complete source29 inventory. Candidate31 changes only frame damage handling from candidate30. Each accelerated GUI job records the loaded library path/hash/ABI. Compiler/package versions and derivation are in `native-engine1-build.log`, `native-engine1-receipt.json`, `source30-parent-diff.json` and `source31-parent-diff.json`. No binary or original asset is committed publicly; setup dependencies and validation inputs are inventoried.

Same-protocol measurements use three3-second samples per active/inactive condition, fixed500ms session caret, the same VM and exact source/assets. CPU values below are median application CPU milliseconds per elapsed second, not total-machine utilization. Display-server CPU is recorded separately. Other VMs remain running; these short samples do not prove zero cost or hardware latency.

| Bundle / window / palette | Active CPU ms/s | Inactive CPU ms/s | Conversion CPU ms/s while active |
| --- | ---: | ---: | ---: |
| Source28,600×411,16-color,unaccelerated bundle |59.94|40.46|17.76|
| Source29,600×411,16-color,damage conversion |42.56|41.32|0.20|
| Source30,3740×2060,256-color,accelerator |66.59|28.03|5.86|
| Source31,3740×2060,256-color,accelerator/frame skip |38.93|28.82|6.33|
| Source31,3740×2060,16-color,accelerator/frame skip |34.21|29.15|0.07|

The final4K256-color active-minus-inactive increment is about10.11ms/s (roughly1% of one CPU core), down from38.56ms/s before the frame skip. It is not zero. The remaining full-window256-color scan is a concrete optimization opportunity. Every inactive sample has no caret timer and no accessory redraw.16-color conversion processes54×26 pixels for this field damage instead of the full window. Large probes run on actual owned1920×1080 and3840×2160 Xvfb screens, under1536MiB memory limits and no swap, without changing the visible guest resolution. They are performance probes, not physical-display or native-large-resolution parity acceptance.

## Evidence and validation

All private paths in this section are under `private/wordpad-theme-colors-20261219/` in the primary checkout.

- `unit31-targeted.txt`:132 passing targeted unit tests. Counts are tests, not the repeated pixel-preservation subcases.
- `config/entry-caret-reference.json` pins45 native inputs. `tools/check_entry_caret.py` verifies both field phases, native/guest conditions and an explicitly recorded accelerator identity; missing engine evidence cannot accept that profile.
- `evidence31*/capture`, `matrix31-receipt.json`: normal launcher, non-admin owned-display input/palette tests at800×600 and1280×720, fresh native-sequence fixtures and4K performance job all finish successfully. Complete210-file source and3,101-file/3,100-record asset inventories are checked in the guest before and after runs.
- Native800 captures are matched at Linux800. Repeating the same600×411 window in Linux1280 is a fixed-region invariance check, **not** matched native1280 or whole-screen acceptance. No native larger-resolution evidence is inherited.
- `caret-performance-analysis2.json`, `caret-modern-performance-analysis1.json` and the source30/source31 performance exports preserve the earlier attempts and raw CPU, conversion dimensions, frame counts and timer states. Source29 large unaccelerated costs remain open; no performance completion is inferred from the accelerated profile.
- Source31 package SHA256 `5650bc69e505fdf197f5b3681e853b244e5ea5d8d56d059e48124e217fc89cf1`. Assets6 manifest remains `576f59fd55893aeed4ae9ef2269b9182e8024e48f7b997384a9054412ab4301d`. `exports31.json` seals individual exports and successful terminal receipts.

Final source31 gates pass108/108 full600×411-window comparisons,26,632,800 compared pixels and zero differences/masks:24 both-phase comparisons in `caret-gate3/result.json`,24 initial mouse states in `official31-summary.json`, and60 extended custom/key states in `official31-fresh-summary.json`. Exactly54 match the native800 viewport;54 are fixed-region checks in Linux1280 against native800. They are comparisons, not108 distinct features.

`caret-before-regression1/report.json` proves the native on-phase check fails against source27 with the original13 missing pixels. `frame-damage-regression1.json` proves the old source30 path allocates coverage for client-only damage while source31 skips it. The132-test targeted suite includes13 new scheduling/binding/damage tests, with earlier native-frame and failed-crop evidence preserved. Earlier failed reports are not overwritten.

## Remaining acceptance work

All13 preset/color/font/metric combinations, nonuniform caret brushes, selected ranges whose caret lies inside the highlight, long-field scrolling, clipboard/modifier/Page-key and menu-grab caret behavior, effective popup pointer shape, scrollbar repeat/autoscroll, persistence and physical pointing/DPI/viewer scaling remain incomplete. WordPad's family control is still limited. Keyboard default-rate alignment, native larger-resolution captures, efficient256-color large/fallback repaint and installer-engine profile acceptance remain explicit follow-ups. Continue the all-app/applet theme matrix after these shared-control findings; do not mark Themes or WordPad complete from these results.

Local visual evidence: [before,13 missing caret pixels](/home/dwilson/Documents/Windows95/private/wordpad-theme-colors-20261219/caret-before-regression1/comparison.png) and [after,exact native/actual comparison](/home/dwilson/Documents/Windows95/private/wordpad-theme-colors-20261219/caret-after-proof1/comparison.png). These original-derived panels remain private; they show the measured Dangerous palette state rather than accepting all presets.


Follow-up:source33 qualifies the measured menu-loop pause/focus sequence and three staged popup pointer schemes;see WORDPAD_MENU_FOCUS_2026-12-20.md. It retains84 exact earlier full-window states with recorded engine identity. This does not accept all schemes/presets,remaining workflows or whole-app parity.
