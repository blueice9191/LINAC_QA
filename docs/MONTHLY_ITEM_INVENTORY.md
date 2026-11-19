# Monthly QA item inventory

November 18, 2026. Read-only item inventory authorized by the user, starting with baseline-comparison output and then source tab order. User accepted separate handling of embedded-picture evidence. No source workbook or application changes were made.

## Coverage meaning
- **Indexed**: source cell addresses/types or worksheet sections identified. This is not semantic verification of every box.
- **Inventoried**: each logical item is assigned a proposed tracking purpose and source range; extraction is not implemented.
- **Verified output**: eight saved output values/statuses matched native Excel recalculation in the prior assessment. This does not verify every formula, input or workflow on those sheets.
- **Pending**: confirm field semantics, blank/error handling and native Excel behavior before publishing extracted trends.

The structural index [MONTHLY_CELL_COVERAGE.json](MONTHLY_CELL_COVERAGE.json) lists every serialized cell in substantive rows, including serialized blanks, without copying measurements or staff values. Empty formatted rows, implicit blank cells, shapes and picture contents are not enumerated as measurement fields. This prevents false claims that a cell count equals a complete test inventory.

## Baseline-comparison output: complete logical item inventory
Sheet: `E. Output (BaselineCompare)`. Roles: **trend** numeric repeated measurements; **status** recorded outcomes; **support** identity/setup/provenance; **reference** baseline/configuration; **instruction** headings or procedure text. Supporting values are retained with each revision even if they are not graphed.

| Item | Source | Tracking purpose | Verification / handling |
|---|---|---|---|
| Procedure and setup instructions | A1, A18:A19, A31:H32, A37:H38 | Instruction / context | Retain text/setup with master version, not independent numeric results |
| Measurement date; physicist; machine | B3:B5 | Support | Validate against platform identity/period; source author text is not an authenticated signature |
| Chamber identity / calibration date | B8:B9 | Support / reference | Preserve exactly; no factor, radius or due date is inferred |
| Phantom; chamber warning | F8:F9 | Support / status | Warning uses the source two-year/60-day rule, not the earlier web warning policy |
| Electrometer identity / calibration date | B10:B11 | Support / reference | Preserve recorded identity; no serial/range/factor is inferred |
| Electrometer bias and warning | F10:F11 | Support / status | Preserve bias text and source warning; policy alignment pending |
| Baseline measurement date / QA date | B14, D14 | Reference / support | D14 links to B3; do not treat these as independent dates |
| Baseline temperature / pressure | B15:B16 | Reference | Source labels C and mmHg; retain units and exact values |
| Current temperature / pressure | D15:D16 | Support / optional trend | Repeated environment inputs; missing is not zero |
| Energy label / depth / raw baseline / corrected baseline / TG-51 factor | A20:E29 | Reference | Ten energy rows retained; derived baselines and method provenance included |
| Raw reading 1, 2, 3 for each energy | B33:D36, B39:D44 | Trend / measurement provenance | Each reading is separately addressable; blank third readings remain blank |
| Mean raw reading | E33:E36, E39:E44 | Trend / derived result | Preserve formula result and error state; not proof all three readings exist |
| TP-corrected mean | F33:F36, F39:F44 | Trend / derived result | Units follow reviewed reading method; do not guess charge units |
| Monthly output | G33:G36, G39:G44 | Trend | User confirmed normalized ratio, reference 1.0; eight populated values natively checked |
| Recorded output status | H33:H36, H39:H44 | Status | Preserve source Yes/No/errors; never convert errors to PASS |
| Energy disposition annotations | I43:I44 | Support / disposition | Explicit Decommissioned labels accompany saved errors; retain both |
| Headers, empty styled cells and merged presentation | See cell index and source | Instruction / layout or unresolved | Formatting and protection alone cannot identify input boxes |

No N_D,W_60, r_cav, explicit calibration-due dates or charge/current range selectors appear as dedicated fields on this selected output sheet. Other tabs contain different calibration fields. Do not inject or substitute values from another method without an agreed master redesign.

### Every output energy row
| Stable energy | Energy/depth/baseline | Individual readings | Mean/corrected/result/status | Treatment |
|---|---|---|---|---|
| photon.6x | A20:E20 | B33, C33, D33 | E33, F33, G33, H33 | Saved result/status natively checked; other fields inventoried |
| photon.6xfff | A21:E21 | B34, C34, D34 | E34, F34, G34, H34 | Saved result/status natively checked; other fields inventoried |
| photon.10x | A22:E22 | B35, C35, D35 | E35, F35, G35, H35 | Saved result/status natively checked; other fields inventoried |
| photon.10xfff | A23:E23 | B36, C36, D36 | E36, F36, G36, H36 | Saved result/status natively checked; other fields inventoried |
| electron.6mev | A24:E24 | B39, C39, D39 | E39, F39, G39, H39 | Saved result/status natively checked; other fields inventoried |
| electron.9mev | A25:E25 | B40, C40, D40 | E40, F40, G40, H40 | Saved result/status natively checked; other fields inventoried |
| electron.12mev | A26:E26 | B41, C41, D41 | E41, F41, G41, H41 | Saved result/status natively checked; other fields inventoried |
| electron.15mev | A27:E27 | B42, C42, D42 | E42, F42, G42, H42 | Saved result/status natively checked; other fields inventoried |
| electron.18mev | A28:E28 | B43, C43, D43 | E43, F43, G43, H43 | Decommissioned annotation; retain error, exclude from numeric series |
| electron.20mev | A29:E29 | B44, C44, D44 | E44, F44, G44, H44 | Decommissioned annotation; retain error, exclude from numeric series |

## Shared Safety review
The Mapping review page now shows A. Safety Tests and baseline-comparison output. Safety proposals: four recorded statuses C9/C11/C13/C15; separate comments E9/E11/E13/E15; measurement date B3, recorded physicist B4 and machine B5. All remain proposed pending the user’s page-by-page review. Source summary outcomes are not new QA, and no numeric safety trend is inferred. Cover/checklist pages remain administrative context.

## Next worksheets in source order
All tabs remain in the retained workbook, including excluded legacy variants. The following section inventories candidate test families; it does not claim cell-by-cell semantic validation. Each energy, axis, setup, angle or repeated reading becomes a separate result key only after its mapping is verified.

| Worksheet | Items / proposed tracking | Current status / next check |
|---|---|---|
| Coversheet | A10:A30 part descriptions; facility/title and procedure context | Indexed; administrative context, not test measurements; one embedded picture |
| Checklist | Safety, mechanical, photon, electron, output, energy, EDW; DMLC PF/DRGS/speed; ISOCal; kV/MV/CBCT; daily review | Indexed; completion controls/shapes need mapping; do not infer checkbox state from nearby text |
| A. Safety Tests | Warning lights C9; intercom C11; video C13; door interlock C15; identity/date B3:B5; comments under source comment column | Inventoried status candidates; literal PASS entries are historical recorded data; save/reimport mapping pending |
| B. Mechanical Tests | B1 laser coincidence; B2 ODI; B3 crosshair centricity; B4.1 symmetric jaw field sizes and B4.2 asymmetric jaws; B5 gantry angles; B6 collimator angles; B7 couch vertical/lateral/longitudinal; B8 accessories/cones; B9 light/radiation coincidence | Indexed families; per-axis/angle/jaw/repeat numeric and status mapping pending; signed-tolerance discrepancy R2 |
| C. Photon Tests | C2 X/Y flatness/symmetry for four beam rows, baseline and differences; C3 backup monitor MU/readings; C4 output constancy at listed dose rates | Indexed families; per-energy/metric/rate mapping pending; tolerance discrepancy R1 |
| D. Electron Tests | D1 depth and X/Y flatness/symmetry for six energy rows, baselines and differences; D2 backup monitor constancy | Indexed families; energy activity and signed-difference discrepancy R3 need review |
| E. Output (BaselineCompare) | All logical items and ten energy rows listed above | Inventoried; eight normalized output values/statuses verified; importer not implemented |
| F. Energy (scanning and markus) | Photon paired-depth readings; electron depths/paired readings; baseline offset-ratio table; lower Old section | Indexed families; select scanning subregion explicitly; separate Markus/Old regions; external dependency and saved errors pending |
| G. EDW | Summary C10/C12 and comment column; open and wedged 6/10 MV readings D20:E23; mean F; measured factor G; standard H; ratio I; satisfaction J | Inventoried candidate families; per-cell formulas and missing second readings need verification |
| H. DMLC | Dose-rate/gantry-speed and dose-rate/MLC maximum/mean deviation, tolerance and status; rotational-average and four-angle picket-fence passing rate, maximum/median error and leaf/picket locations | Inventoried candidate families; some recorded Pass cells have missing numeric details; keep missing metrics explicit, report evidence separate |
| I. ISOCal | Date B2; physicist B3; machine B4; recorded result B12 | Inventoried status candidate; image-based evidence/actual positioning metric not inferred from PASS |
| J. Image QA | Summary kV C8, MV C10 and CBCT C12; comment/report references E8/E10/E12; MV/pelvis section labels; two embedded pictures | Summary status candidates inventoried; picture contents not mapped; need reviewed machine-readable export or future analysis |
| K. Daily QA Review | Review instruction and recorded result A6 | Inventoried status candidate; do not infer reviewer identity/date or external DQA3 results |
| L. VisionRT | No substantive cell content in this file | Explicitly empty, not missing imported measurements; agree scope before adding tests |
| Key | Machine/staff/result/OK lookup ranges and dropdown references | Indexed support only; no staff names copied into this document; external lookup references need validation |
| E. Output (scanning chamber) | Environment, NDw60/Pelec labels, energy depth/PDD/correction-factor rows, readings and derived output | Legacy method inventoried at family level; excluded from selected extraction until explicitly authorized |
| E. Output | Alternate environment/calibration/correction/readings/output layout | Legacy method indexed; not merged with baseline comparison by similar labels |
| F. Energy | Photon/electron readings, baseline ionization-ratio offsets and lower Old section | Legacy method indexed; external links/errors retained; excluded pending method agreement |
| F. Energy (Markus for e) | Photon/electron paired-depth readings; TPS and ionization baseline-ratio tables; lower Old section | Legacy method indexed; explicitly separate TPS/ionization methods; excluded pending agreement |

## Verification checklist
- [x] Original source hash unchanged; all 19 worksheets represented in structural coverage.
- [x] Baseline-comparison output logical fields, repeated readings, references and ten energy rows inventoried.
- [x] Safety, EDW, DMLC and summary image-status candidates identified; remaining test families indexed.
- [x] Separate embedded pictures, source instructions, lookup/support fields and legacy method variants.
- [ ] Verify every non-output test field/box against labels, formulas, merges and intended workflow, in worksheet order.
- [ ] Agree stable per-item/energy/setup IDs and units before extraction; preserve manual status and missing numeric inputs separately.
- [ ] Test save/reimport, wrong machine/period, changed structure, missing caches and source errors for each implemented mapping.
- [ ] Review picture-based evidence and optional direct analysis exports; never claim every pictured measurement is cell-readable.

See [MONTHLY_PILOT_ASSESSMENT.md](MONTHLY_PILOT_ASSESSMENT.md) for native Excel evidence, [MONTHLY_OUTPUT_MAPPING.json](MONTHLY_OUTPUT_MAPPING.json) for the initial eight-result contract, and [WORKBOOK_REVIEW.md](WORKBOOK_REVIEW.md) for unresolved source rules. No clinical validation or automated importer is claimed.
