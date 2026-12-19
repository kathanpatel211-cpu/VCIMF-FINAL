# FRPIM v2.2 — Sabarkantha Sub-division 1 (Dholwani, Raigadh, Vijaynagar)

Source: Earth Engine RUN 1 (`scripts/FRPIM_v22_SABARKANTHA_SUBDIV1.js`, ranges split into 4 strips each),
anchors computed over the Sub-division 2 landscape (verified: SD1 anchors reproduce SD2's F2 scores exactly).
RUN 2a done locally (`tools/frpim_prepare_local.py`, beat-mean gap fill: N5 11, F2 2, N4/F3/F7/F8/F9 1 each).

| Option | Scale | Phase 1–2 blocks | Mean reliability of P1–2 |
|---|---|---|---|
| A | SD2 frozen weights, exponents, class breaks; MC breaks from SD2 blocks per draw | 245 | 0.88 |
| **B (adopted, DCF/ACF decision 19-12-2026)** | SD1 own weights check and quantile class breaks | 956 | 0.95 |
| C | All 7 ranges together | — | — |

A vs B: same phase 25 %, within one phase 61 %. A vs C: same phase 61 %, within one phase 95 %.
4,926 blocks; 2,514 excluded (1,572 dense forest C1); 2,412 in the matrix.
Range × phase areas for all three options: `SD1_options_ABC_range_phase.csv`.

Reproduce: `python3 tools/frpim_score_local.py prep_SD1.geojson out.geojson --frozen maps/subdivision2/FRPIM02_blocks_SBK_SD2_log.json --frozen-ref <SD2 prepared blocks>`

Adopted output: `FRPIM02_blocks_SBK_SD1.geojson` + `_log.json` (Option B). Targets are allotted range-wise; each sub-division is ranked within itself.
Note: indicator 0-1 scaling (anchors) is the SD2 landscape one; class breaks, CV guard and collinearity are SD1's own.
