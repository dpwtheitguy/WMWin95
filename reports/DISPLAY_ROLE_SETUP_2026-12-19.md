# Display color role setup, 19 December 2026

The Display reader needs eight coordinate planes and one index before the sheet opens. Setup verifies the entire private packet against four stock frame PNGs, then publishes the planes at mode 0644 and replaces the index last. There are no runtime changes, new packages, services or architecture requirements in this work.

## What setup consumes

The source packet is `private/display-body-roles-v1-20261219`. The exact receipt, eight planes and index are listed in `config/asset-stage-dependencies.json`. The installer inventory pins their digests, four upstream PNG digests and the setup producer. `tools/prepare_assets.py` runs `tools/stage_display_roles.py` after both frame producers. The cache key includes all ten private files and the stock frames.

| Existing setup owner | Exact upstream files |
| --- | --- |
| `prepare_base_assets` | `background-frame-clean.png`, `background-frame-clouds.png`, `display-settings.png` |
| `stage_screen_saver_ui` | `display-screen-saver.png` |

The original calibration is private. It used Windows 95 OSR2.5 with IE4 Desktop Update, 96 dpi, 8-bit color and 404 × 448 dialogs. Three palette observations established candidate roles and a fourth served as a holdout. The private recipe `prepare_roles.py` uses `calibration-fresh/ie4-fresh1/c01.jsn`, three classified planes under `calibration-fresh/ie4-fresh1-planes`, and the four stock frames. It separates the monitor preview at (110, 60), size 184 × 170. Plane cells encode system role IDs 0 through 24 or the excluded value 254. Pixels failing the original frame check stay excluded. The enabled Background source excludes 3,694 mismatching body cells and 25 preview cells. Screen Saver excludes 200 body cells.

Reproducing this step requires the authorized calibration inputs in addition to original media. No capture, coordinate plane or Windows asset is included in the public change.

## Evidence and limits

The evidence directory is `private/display-role-setup-20261219`.

- `source-pipeline.json` records a fresh run of both stock frame producers and a separate private recipe replay. The four PNGs, the nine runtime files and the receipt reproduced exactly. A cold cache build and warm reuse passed. A second hit restored a missing index and a damaged plane. Altering each of 14 inputs separately while preserving its timestamp caused rejection before any prior role output changed.
- `candidate/increment.json` records an extension of the verified V21 asset tree. It retains all 2,994 prior payloads, their modes, their original records and all 213 prior setup code pins. The only changed existing file is the generated schema 2 `manifest.json`. The new owner is `display-roles`.
- `candidate/bundle-validation.json` and `independent/bundle-validation.json` cover two separate builds. Both inventories contain 3,003 payload files and the manifest. Both external inventories hash to `cddf8978ae5344ca6d961b16b61a0bfb24724ae6a912eba89b078c0e31537e5d`. The manifest hashes to `47a12b06eebdc8162f5b7600f10e15d88e4eb46694ec7e8449bd1f44615ccdd1`.
- `public-1.log` records 109 passing checks with the private fixtures present, including eight Display stage tests. The installer and feature ledger validators passed.

The two builds reuse the verified V21 tree. A clean rebuild of the entire distribution and Display runtime, UI, persistence and guest acceptance remain separate gates. This setup evidence covers the named IE4 calibration only. Classic, Plus and other Windows releases have no inherited evidence.

For the standalone setup tests run the following from the project root. The authorized-input case skips when the private receipt is unavailable.

```sh
/usr/bin/python3 -B -m unittest discover -s tests -p test_stage_display_roles.py -v
```
