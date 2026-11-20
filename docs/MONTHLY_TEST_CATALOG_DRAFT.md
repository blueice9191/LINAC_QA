# Monthly test catalog draft — Update2

**November 20 update:** the red/purple revision now has 27 workbook-defined sections and 219 tracked fields. See [MONTHLY_MARKED_CATALOG.md](MONTHLY_MARKED_CATALOG.md) for the current label/field bindings and exclusions. The 193-field tables below remain the legacy fallback for earlier workbooks without embedded catalogs.

Updated November 19, 2026. The user reviewed the catalog as generally correct and authorized corrected units, revised purple selections, section-based names and explicit date/physicist links. D1 grouping remains approved. Remaining group details and source-rule questions remain review items; the local monthly importer/report prototype is implemented; clinical validation is not claimed.

## What changed
- B2 ODI and B4.1 symmetric field widths use **cm**, as confirmed by the user.
- C4 tracks **dose-rate ratios** E51/E52/E53/E56/E57, replacing the raw-reading fields.
- Photon energy tracks **monthly PDD ratios** E18/E20/E22/E24/E26, replacing baseline-difference fields. Excel displays these ratios as percentages (about 0.662 as 66.2%); preserve the underlying ratio and the display convention.
- Update2 also selects four B1 laser outcomes. Total: **193 named fields — 178 result members in 19 groups, plus 15 shared context fields**.
- Names now use a section-specific sequence. This is an explicit one-time identity migration; [TRACKING_NAME_MIGRATION_V2.json](TRACKING_NAME_MIGRATION_V2.json) preserves old-to-new mappings and distinguishes replaced metrics from continuing fields. Old workbooks are unchanged.

## Section-based naming
`QA_Monthly_<section>_<sequence>`, with workbook scope and at least four suffix digits. Each namespace starts at 0001 in this revision. Example: `QA_Monthly_B6_0001`. Future new B6 fields append after `QA_Monthly_B6_0006`, so the next is **QA_Monthly_B6_0007**. Never recycle retired suffixes or renumber existing names.

- `B4_1` and `B4_2` represent B4.1 and B4.2.
- `F_Photon` and `F_Electron` separate the two energy groups without pretending the source has F1/F2 test labels.
- `A_META` through `G_META` hold worksheet-level date/person data; Safety also has the marked machine identity.

**Future discovery:** the name tells the importer which section a candidate belongs to, but cannot tell it the measurement label, unit, energy/axis or whether it is a result versus status. Register that metadata before publishing a new series. Known sections may inherit their configured date/person links. New sections, broken names and conflicting names must be flagged. Name-based preview and unknown-name discovery are implemented. Unknown candidates are flagged for metadata registration, not automatically added to trends.

## Group overview
| Group | Naming section | Numeric / ratio members | Recorded outcomes | Review |
|---|---|---:|---:|---|
| A · Safety outcomes | A | 0 | 4 | Reviewed draft |
| B1 · Laser alignment | B1 | 4 | 4 | Reviewed draft |
| B2 · Optical distance indicator | B2 | 3 | 3 | Reviewed draft |
| B3 · Crosshair centricity | B3 | 4 | 4 | Reviewed draft |
| B4.1 · Symmetric field size | B4_1 | 4 | 0 | Reviewed draft |
| B4.2 · Asymmetric jaw positioning | B4_2 | 4 | 0 | Reviewed draft |
| B5 · Gantry rotation | B5 | 4 | 4 | Reviewed draft |
| B6 · Collimator rotation | B6 | 3 | 3 | Reviewed draft |
| B7 · Couch position indicators | B7 | 3 | 3 | Reviewed draft |
| B9 · Radiation/light field coincidence | B9 | 0 | 2 | Reviewed draft |
| C2 · Photon flatness and symmetry | C2 | 20 | 5 | Reviewed draft |
| C3 · Photon backup monitor | C3 | 10 | 5 | Reviewed draft |
| C4 · Dose-rate output constancy | C4 | 5 | 5 | Reviewed draft |
| D1 · Electron flatness and symmetry | D1 | 16 | 4 | Approved grouping |
| D2 · Electron backup monitor | D2 | 8 | 4 | Reviewed draft |
| E · Baseline-comparison output | E | 9 | 9 | Reviewed draft |
| F · Photon energy check | F_Photon | 5 | 5 | Reviewed draft |
| F · Electron energy check | F_Electron | 4 | 4 | Reviewed draft |
| G · EDW wedge factor | G | 2 | 2 | Reviewed draft |

## Explicit report attribution links
Use the measurement date and recorded physicist below for each section’s report. They are not the global reporting period or today’s date. Sharing one physical worksheet metadata cell avoids contradictory aliases; names do not authenticate a signature.

| Group | Measurement date name | Physicist name | Scope |
|---|---|---|---|
| A · Safety outcomes | QA_Monthly_A_META_0001 | QA_Monthly_A_META_0002 | Shared source worksheet |
| B1 · Laser alignment | QA_Monthly_B_META_0001 | QA_Monthly_B_META_0002 | Shared source worksheet |
| B2 · Optical distance indicator | QA_Monthly_B_META_0001 | QA_Monthly_B_META_0002 | Shared source worksheet |
| B3 · Crosshair centricity | QA_Monthly_B_META_0001 | QA_Monthly_B_META_0002 | Shared source worksheet |
| B4.1 · Symmetric field size | QA_Monthly_B_META_0001 | QA_Monthly_B_META_0002 | Shared source worksheet |
| B4.2 · Asymmetric jaw positioning | QA_Monthly_B_META_0001 | QA_Monthly_B_META_0002 | Shared source worksheet |
| B5 · Gantry rotation | QA_Monthly_B_META_0001 | QA_Monthly_B_META_0002 | Shared source worksheet |
| B6 · Collimator rotation | QA_Monthly_B_META_0001 | QA_Monthly_B_META_0002 | Shared source worksheet |
| B7 · Couch position indicators | QA_Monthly_B_META_0001 | QA_Monthly_B_META_0002 | Shared source worksheet |
| B9 · Radiation/light field coincidence | QA_Monthly_B_META_0001 | QA_Monthly_B_META_0002 | Shared source worksheet |
| C2 · Photon flatness and symmetry | QA_Monthly_C_META_0001 | QA_Monthly_C_META_0002 | Shared source worksheet |
| C3 · Photon backup monitor | QA_Monthly_C_META_0001 | QA_Monthly_C_META_0002 | Shared source worksheet |
| C4 · Dose-rate output constancy | QA_Monthly_C_META_0001 | QA_Monthly_C_META_0002 | Shared source worksheet |
| D1 · Electron flatness and symmetry | QA_Monthly_D_META_0001 | QA_Monthly_D_META_0002 | Shared source worksheet |
| D2 · Electron backup monitor | QA_Monthly_D_META_0001 | QA_Monthly_D_META_0002 | Shared source worksheet |
| E · Baseline-comparison output | QA_Monthly_E_META_0001 | QA_Monthly_E_META_0002 | Shared source worksheet |
| F · Photon energy check | QA_Monthly_F_META_0001 | QA_Monthly_F_META_0002 | Shared source worksheet |
| F · Electron energy check | QA_Monthly_F_META_0001 | QA_Monthly_F_META_0002 | Shared source worksheet |
| G · EDW wedge factor | QA_Monthly_G_META_0001 | QA_Monthly_G_META_0002 | Shared source worksheet |

If tests on the same worksheet are performed by different people or on different days, the current single date/person pair cannot represent that distinction. Add separately marked date/person cells (for example B6_META), give them unique names, and explicitly override B6’s report_context; do not infer a performer or date from unrelated tests.

## Clarification: source tolerances and setup
This means the workbook’s **written instructions, formulas and measurement context may disagree**. It does not mean the purple selections are wrong. We retain recorded statuses, do not repair formulas, and avoid publishing unsupported tolerance bands.

| Item | Current corrected named source | Status |
|---|---|---|
| B2 ODI | G15 now says ±0.2 cm; D19 still checks ABS(D18-D17)<=2 | Formula/heading discrepancy remains; user correction needed. |
| B1 laser | User added ABS; B12 inspected | Prior signed-comparison question addressed by user. |
| C2 photon flatness | Heading now ±1% from baseline | Prior heading mismatch addressed. |
| D1 electron flatness/symmetry | User added ABS; F31 inspected | Prior signed-comparison question addressed by user. |
| Setup notes | User identifies them as outdated | Exclude these notes from trend/report content; do not add them as tracked items. |

The previous questions about B2/B4.1 **value units** and C4 selection are resolved by your decisions. For photon energy, percentage formatting validly handles display scaling; absence of x100 alone was not evidence of a formula defect. Your new selection tracks the monthly ratio rather than its baseline difference. The ODI **outcome formula** is a separate newly identified issue. C4’s formerly blank raw reading is now unselected; Update2’s selected E53 ratio is populated, while F53 remains a manually recorded Yes.

## Presentation and comparison rules
Show group results together, then separate compatible numeric trends by metric, energy/setup and unit; recorded outcomes use a separate timeline. Do not average energies or infer a new overall group PASS. Preserve blanks/errors. A ratio must not be concatenated to the historical raw-reading or baseline-difference series it replaced. Photon PDD outcomes in H still depend on the source baseline-difference logic, not a standalone threshold on the new ratio series.

## Exact group membership
Initial coordinates below are provenance only; resolve the Excel name after rows/columns move.

### A · Safety outcomes
draft for user review.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_A_0001 | C9 | Warning lights | Not applicable | recorded outcome |
| QA_Monthly_A_0002 | C11 | Intercom | Not applicable | recorded outcome |
| QA_Monthly_A_0003 | C13 | Video monitor | Not applicable | recorded outcome |
| QA_Monthly_A_0004 | C15 | Door interlock | Not applicable | recorded outcome |

### B1 · Laser alignment
draft for user review.
- Update2 explicitly adds four marked recorded laser outcomes. Preserve the signed-comparison discrepancy R2 rather than inferring corrected PASS values.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_B1_0001 | B11 | Ceiling variation | mm | numeric measurement |
| QA_Monthly_B1_0002 | C11 | Sagittal variation | mm | numeric measurement |
| QA_Monthly_B1_0003 | D11 | Left variation | mm | numeric measurement |
| QA_Monthly_B1_0004 | E11 | Right variation | mm | numeric measurement |
| QA_Monthly_B1_0005 | B12 | Ceiling recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_B1_0006 | C12 | Sagittal recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_B1_0007 | D12 | Left recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_B1_0008 | E12 | Right recorded outcome | Not applicable | recorded outcome |

### B2 · Optical distance indicator
draft for user review.
- User confirmed cm and corrected ODI heading to +/-0.2 cm. D19 still compares ABS(D18-D17)<=2; formula/heading discrepancy remains unresolved. No formula is repaired.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_B2_0001 | D18 | Optical distance at source setting 110 | cm | numeric measurement |
| QA_Monthly_B2_0004 | D19 | Recorded outcome at source setting 110 | Not applicable | recorded outcome |
| QA_Monthly_B2_0002 | E18 | Optical distance at source setting 100 | cm | numeric measurement |
| QA_Monthly_B2_0005 | E19 | Recorded outcome at source setting 100 | Not applicable | recorded outcome |
| QA_Monthly_B2_0003 | F18 | Optical distance at source setting 95 | cm | numeric measurement |
| QA_Monthly_B2_0006 | F19 | Recorded outcome at source setting 95 | Not applicable | recorded outcome |

### B3 · Crosshair centricity
draft for user review.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_B3_0001 | D26 | Back difference | mm | numeric measurement |
| QA_Monthly_B3_0005 | D27 | Back recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_B3_0002 | E26 | Front difference | mm | numeric measurement |
| QA_Monthly_B3_0006 | E27 | Front recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_B3_0003 | F26 | Left difference | mm | numeric measurement |
| QA_Monthly_B3_0007 | F27 | Left recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_B3_0004 | G26 | Right difference | mm | numeric measurement |
| QA_Monthly_B3_0008 | G27 | Right recorded outcome | Not applicable | recorded outcome |

### B4.1 · Symmetric field size
draft for user review.
- User confirmed selected jaw-pair widths are in cm; no area-unit inference or conversion is used.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_B4_1_0001 | D37 | Y width at 4 x 4 | cm | numeric measurement |
| QA_Monthly_B4_1_0002 | G37 | X width at 4 x 4 | cm | numeric measurement |
| QA_Monthly_B4_1_0003 | D38 | Y width at 20 x 20 | cm | numeric measurement |
| QA_Monthly_B4_1_0004 | G38 | X width at 20 x 20 | cm | numeric measurement |

### B4.2 · Asymmetric jaw positioning
draft for user review.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_B4_2_0001 | C43 | X1 measured position | cm | numeric measurement |
| QA_Monthly_B4_2_0002 | F43 | X2 measured position | cm | numeric measurement |
| QA_Monthly_B4_2_0003 | C44 | Y1 measured position | cm | numeric measurement |
| QA_Monthly_B4_2_0004 | F44 | Y2 measured position | cm | numeric measurement |

### B5 · Gantry rotation
draft for user review.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_B5_0001 | C53 | Measured angle at 0 degrees | deg | numeric measurement |
| QA_Monthly_B5_0005 | C54 | Recorded outcome at 0 degrees | Not applicable | recorded outcome |
| QA_Monthly_B5_0002 | D53 | Measured angle at 90 degrees | deg | numeric measurement |
| QA_Monthly_B5_0006 | D54 | Recorded outcome at 90 degrees | Not applicable | recorded outcome |
| QA_Monthly_B5_0003 | E53 | Measured angle at 180 degrees | deg | numeric measurement |
| QA_Monthly_B5_0007 | E54 | Recorded outcome at 180 degrees | Not applicable | recorded outcome |
| QA_Monthly_B5_0004 | F53 | Measured angle at 270 degrees | deg | numeric measurement |
| QA_Monthly_B5_0008 | F54 | Recorded outcome at 270 degrees | Not applicable | recorded outcome |

### B6 · Collimator rotation
draft for user review.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_B6_0001 | C60 | Measured angle at 0 degrees | deg | numeric measurement |
| QA_Monthly_B6_0004 | C61 | Recorded outcome at 0 degrees | Not applicable | recorded outcome |
| QA_Monthly_B6_0002 | D60 | Measured angle at 90 degrees | deg | numeric measurement |
| QA_Monthly_B6_0005 | D61 | Recorded outcome at 90 degrees | Not applicable | recorded outcome |
| QA_Monthly_B6_0003 | E60 | Measured angle at 270 degrees | deg | numeric measurement |
| QA_Monthly_B6_0006 | E61 | Recorded outcome at 270 degrees | Not applicable | recorded outcome |

### B7 · Couch position indicators
draft for user review.
- Measured distances are in cm; source tolerance is in mm. Do not convert tolerance bands or manufacture deviations from untracked references.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_B7_0001 | C67 | Vertical measured distance | cm | numeric measurement |
| QA_Monthly_B7_0002 | D67 | Vertical recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_B7_0003 | C68 | Lateral measured distance | cm | numeric measurement |
| QA_Monthly_B7_0004 | D68 | Lateral recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_B7_0005 | C69 | Longitudinal measured distance | cm | numeric measurement |
| QA_Monthly_B7_0006 | D69 | Longitudinal recorded outcome | Not applicable | recorded outcome |

### B9 · Radiation/light field coincidence
draft for user review.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_B9_0001 | C84 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_B9_0002 | C86 | photon.10mv recorded outcome | Not applicable | recorded outcome |

### C2 · Photon flatness and symmetry
draft for user review.
- Five photon energies, including added 15 MV. User corrected flatness heading to +/-1% from baseline. Outdated setup notes are excluded from trend/report content.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_C2_0001 | B13 | photon.6mv X flatness | % | numeric measurement |
| QA_Monthly_C2_0002 | C13 | photon.6mv X symmetry | % | numeric measurement |
| QA_Monthly_C2_0003 | D13 | photon.6mv Y flatness | % | numeric measurement |
| QA_Monthly_C2_0004 | E13 | photon.6mv Y symmetry | % | numeric measurement |
| QA_Monthly_C2_0021 | F29 | photon.6mv combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C2_0005 | B14 | photon.6mv_fff X flatness | % | numeric measurement |
| QA_Monthly_C2_0006 | C14 | photon.6mv_fff X symmetry | % | numeric measurement |
| QA_Monthly_C2_0007 | D14 | photon.6mv_fff Y flatness | % | numeric measurement |
| QA_Monthly_C2_0008 | E14 | photon.6mv_fff Y symmetry | % | numeric measurement |
| QA_Monthly_C2_0022 | F30 | photon.6mv_fff combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C2_0009 | B15 | photon.10mv X flatness | % | numeric measurement |
| QA_Monthly_C2_0010 | C15 | photon.10mv X symmetry | % | numeric measurement |
| QA_Monthly_C2_0011 | D15 | photon.10mv Y flatness | % | numeric measurement |
| QA_Monthly_C2_0012 | E15 | photon.10mv Y symmetry | % | numeric measurement |
| QA_Monthly_C2_0023 | F31 | photon.10mv combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C2_0013 | B16 | photon.10mv_fff X flatness | % | numeric measurement |
| QA_Monthly_C2_0014 | C16 | photon.10mv_fff X symmetry | % | numeric measurement |
| QA_Monthly_C2_0015 | D16 | photon.10mv_fff Y flatness | % | numeric measurement |
| QA_Monthly_C2_0016 | E16 | photon.10mv_fff Y symmetry | % | numeric measurement |
| QA_Monthly_C2_0024 | F32 | photon.10mv_fff combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C2_0017 | B17 | photon.15mv X flatness | % | numeric measurement |
| QA_Monthly_C2_0018 | C17 | photon.15mv X symmetry | % | numeric measurement |
| QA_Monthly_C2_0019 | D17 | photon.15mv Y flatness | % | numeric measurement |
| QA_Monthly_C2_0020 | E17 | photon.15mv Y symmetry | % | numeric measurement |
| QA_Monthly_C2_0025 | F33 | photon.15mv combined recorded outcome | Not applicable | recorded outcome |

### C3 · Photon backup monitor
draft for user review.
- Track marked MU1/MU2 readings and recorded outcome per energy. Percent-difference cells are unmarked and are not additional trend series.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_C3_0001 | C40 | photon.6mv MU1 reading | MU | numeric measurement |
| QA_Monthly_C3_0002 | D40 | photon.6mv MU2 reading | MU | numeric measurement |
| QA_Monthly_C3_0003 | F40 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C3_0004 | C41 | photon.6mv_fff MU1 reading | MU | numeric measurement |
| QA_Monthly_C3_0005 | D41 | photon.6mv_fff MU2 reading | MU | numeric measurement |
| QA_Monthly_C3_0006 | F41 | photon.6mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C3_0007 | C42 | photon.10mv MU1 reading | MU | numeric measurement |
| QA_Monthly_C3_0008 | D42 | photon.10mv MU2 reading | MU | numeric measurement |
| QA_Monthly_C3_0009 | F42 | photon.10mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C3_0010 | C43 | photon.10mv_fff MU1 reading | MU | numeric measurement |
| QA_Monthly_C3_0011 | D43 | photon.10mv_fff MU2 reading | MU | numeric measurement |
| QA_Monthly_C3_0012 | F43 | photon.10mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C3_0013 | C44 | photon.15mv MU1 reading | MU | numeric measurement |
| QA_Monthly_C3_0014 | D44 | photon.15mv MU2 reading | MU | numeric measurement |
| QA_Monthly_C3_0015 | F44 | photon.15mv recorded outcome | Not applicable | recorded outcome |

### C4 · Dose-rate output constancy
draft for user review.
- User changed selection from raw first-rate readings to dose-rate ratios E51/E52/E53/E56/E57. Unit is ratio; do not join the retired raw-reading series to these ratio series.
- Conventional-beam ratios are 600/300 MU/min; FFF ratios are 1400/600 MU/min. Recorded outcome remains separate.
- Update2 now supplies a numeric 15 MV ratio at E53; the prior blank C53 is no longer a tracked field. F53 is a literal recorded Yes, not proof of independent calculation verification.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_C4_0001 | E51 | photon.6mv dose-rate ratio | ratio | numeric measurement |
| QA_Monthly_C4_0002 | F51 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C4_0003 | E52 | photon.10mv dose-rate ratio | ratio | numeric measurement |
| QA_Monthly_C4_0004 | F52 | photon.10mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C4_0005 | E53 | photon.15mv dose-rate ratio | ratio | numeric measurement |
| QA_Monthly_C4_0006 | F53 | photon.15mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C4_0007 | E56 | photon.6mv_fff dose-rate ratio | ratio | numeric measurement |
| QA_Monthly_C4_0008 | F56 | photon.6mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_C4_0009 | E57 | photon.10mv_fff dose-rate ratio | ratio | numeric measurement |
| QA_Monthly_C4_0010 | F57 | photon.10mv_fff recorded outcome | Not applicable | recorded outcome |

### D1 · Electron flatness and symmetry
grouping approved.
- User approved grouping. R3 signed-difference rule and differing current/baseline depths/detector context remain unresolved; approval is not formula validation.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_D1_0001 | C13 | electron.6mev X flatness | % | numeric measurement |
| QA_Monthly_D1_0002 | D13 | electron.6mev X symmetry | % | numeric measurement |
| QA_Monthly_D1_0003 | E13 | electron.6mev Y flatness | % | numeric measurement |
| QA_Monthly_D1_0004 | F13 | electron.6mev Y symmetry | % | numeric measurement |
| QA_Monthly_D1_0017 | F31 | electron.6mev combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_D1_0005 | C14 | electron.9mev X flatness | % | numeric measurement |
| QA_Monthly_D1_0006 | D14 | electron.9mev X symmetry | % | numeric measurement |
| QA_Monthly_D1_0007 | E14 | electron.9mev Y flatness | % | numeric measurement |
| QA_Monthly_D1_0008 | F14 | electron.9mev Y symmetry | % | numeric measurement |
| QA_Monthly_D1_0018 | F32 | electron.9mev combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_D1_0009 | C15 | electron.12mev X flatness | % | numeric measurement |
| QA_Monthly_D1_0010 | D15 | electron.12mev X symmetry | % | numeric measurement |
| QA_Monthly_D1_0011 | E15 | electron.12mev Y flatness | % | numeric measurement |
| QA_Monthly_D1_0012 | F15 | electron.12mev Y symmetry | % | numeric measurement |
| QA_Monthly_D1_0019 | F33 | electron.12mev combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_D1_0013 | C16 | electron.15mev X flatness | % | numeric measurement |
| QA_Monthly_D1_0014 | D16 | electron.15mev X symmetry | % | numeric measurement |
| QA_Monthly_D1_0015 | E16 | electron.15mev Y flatness | % | numeric measurement |
| QA_Monthly_D1_0016 | F16 | electron.15mev Y symmetry | % | numeric measurement |
| QA_Monthly_D1_0020 | F34 | electron.15mev combined recorded outcome | Not applicable | recorded outcome |

### D2 · Electron backup monitor
draft for user review.
- Track marked MU1/MU2 readings and recorded outcome per energy. Percent-difference cells are unmarked and are not additional trend series.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_D2_0001 | C44 | electron.6mev MU1 reading | MU | numeric measurement |
| QA_Monthly_D2_0002 | D44 | electron.6mev MU2 reading | MU | numeric measurement |
| QA_Monthly_D2_0003 | F44 | electron.6mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_D2_0004 | C45 | electron.9mev MU1 reading | MU | numeric measurement |
| QA_Monthly_D2_0005 | D45 | electron.9mev MU2 reading | MU | numeric measurement |
| QA_Monthly_D2_0006 | F45 | electron.9mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_D2_0007 | C46 | electron.12mev MU1 reading | MU | numeric measurement |
| QA_Monthly_D2_0008 | D46 | electron.12mev MU2 reading | MU | numeric measurement |
| QA_Monthly_D2_0009 | F46 | electron.12mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_D2_0010 | C47 | electron.15mev MU1 reading | MU | numeric measurement |
| QA_Monthly_D2_0011 | D47 | electron.15mev MU2 reading | MU | numeric measurement |
| QA_Monthly_D2_0012 | F47 | electron.15mev recorded outcome | Not applicable | recorded outcome |

### E · Baseline-comparison output
draft for user review.
- User confirmed normalized ratio with reference 1.0. This revision has nine marked energy results including 15 MV; old eight-result coordinate mapping is superseded.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_E_0001 | G34 | photon.6mv normalized output | ratio | numeric measurement |
| QA_Monthly_E_0002 | H34 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_E_0003 | G35 | photon.6mv_fff normalized output | ratio | numeric measurement |
| QA_Monthly_E_0004 | H35 | photon.6mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_E_0005 | G36 | photon.10mv normalized output | ratio | numeric measurement |
| QA_Monthly_E_0006 | H36 | photon.10mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_E_0007 | G37 | photon.10mv_fff normalized output | ratio | numeric measurement |
| QA_Monthly_E_0008 | H37 | photon.10mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_E_0009 | G38 | photon.15mv normalized output | ratio | numeric measurement |
| QA_Monthly_E_0010 | H38 | photon.15mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_E_0011 | G41 | electron.6mev normalized output | ratio | numeric measurement |
| QA_Monthly_E_0012 | H41 | electron.6mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_E_0013 | G42 | electron.9mev normalized output | ratio | numeric measurement |
| QA_Monthly_E_0014 | H42 | electron.9mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_E_0015 | G43 | electron.12mev normalized output | ratio | numeric measurement |
| QA_Monthly_E_0016 | H43 | electron.12mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_E_0017 | G44 | electron.15mev normalized output | ratio | numeric measurement |
| QA_Monthly_E_0018 | H44 | electron.15mev recorded outcome | Not applicable | recorded outcome |

### F · Photon energy check
draft for user review.
- User changed selection to monthly PDD ratios E18/E20/E22/E24/E26, not differences G18/G20/G22/G24/G26. Unit is ratio; do not multiply by 100 or join these to historical difference-series data.
- The recorded outcome in H still uses the baseline-difference logic in the workbook. Retain that status separately; it is not a direct pass/fail threshold on the PDD ratio alone.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_F_Photon_0001 | E18 | photon.6mv monthly PDD ratio | ratio | numeric measurement |
| QA_Monthly_F_Photon_0002 | H18 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_F_Photon_0003 | E20 | photon.6mv_fff monthly PDD ratio | ratio | numeric measurement |
| QA_Monthly_F_Photon_0004 | H20 | photon.6mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_F_Photon_0005 | E22 | photon.10mv monthly PDD ratio | ratio | numeric measurement |
| QA_Monthly_F_Photon_0006 | H22 | photon.10mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_F_Photon_0007 | E24 | photon.10mv_fff monthly PDD ratio | ratio | numeric measurement |
| QA_Monthly_F_Photon_0008 | H24 | photon.10mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_F_Photon_0009 | E26 | photon.15mv monthly PDD ratio | ratio | numeric measurement |
| QA_Monthly_F_Photon_0010 | H26 | photon.15mv recorded outcome | Not applicable | recorded outcome |

### F · Electron energy check
draft for user review.
- Proposed subgroup ID: source has no F2 label. Track selected PDD shifts separately in mm; baseline offset table is context, not tracked series.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_F_Electron_0001 | G30 | electron.6mev PDD shift | mm | numeric measurement |
| QA_Monthly_F_Electron_0002 | H30 | electron.6mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_F_Electron_0003 | G32 | electron.9mev PDD shift | mm | numeric measurement |
| QA_Monthly_F_Electron_0004 | H32 | electron.9mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_F_Electron_0005 | G34 | electron.12mev PDD shift | mm | numeric measurement |
| QA_Monthly_F_Electron_0006 | H34 | electron.12mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_F_Electron_0007 | G36 | electron.15mev PDD shift | mm | numeric measurement |
| QA_Monthly_F_Electron_0008 | H36 | electron.15mev recorded outcome | Not applicable | recorded outcome |

### G · EDW wedge factor
draft for user review.
- Only measured/standard ratios and the adjacent recorded outcomes are selected; unmarked summary PASS and raw readings are not added.

| Excel name | Initial cell | Item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_G_0001 | I22 | photon.6mv measured/standard factor | ratio | numeric measurement |
| QA_Monthly_G_0002 | J22 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_G_0003 | I23 | photon.10mv measured/standard factor | ratio | numeric measurement |
| QA_Monthly_G_0004 | J23 | photon.10mv recorded outcome | Not applicable | recorded outcome |

## Shared context registry
| Worksheet | Name | Initial cell | Meaning |
|---|---|---|---|
| A. Safety Tests | QA_Monthly_A_META_0001 | B3 | Measurement date |
| A. Safety Tests | QA_Monthly_A_META_0002 | B4 | Recorded physicist |
| A. Safety Tests | QA_Monthly_A_META_0003 | B5 | Machine identity |
| B. Mechanical Tests | QA_Monthly_B_META_0001 | B3 | Measurement date |
| B. Mechanical Tests | QA_Monthly_B_META_0002 | B4 | Recorded physicist |
| C. Photon Tests | QA_Monthly_C_META_0001 | B3 | Measurement date |
| C. Photon Tests | QA_Monthly_C_META_0002 | B4 | Recorded physicist |
| D. Electron Tests | QA_Monthly_D_META_0001 | B3 | Measurement date |
| D. Electron Tests | QA_Monthly_D_META_0002 | B4 | Recorded physicist |
| E. Output (BaselineCompare) | QA_Monthly_E_META_0001 | B3 | Measurement date |
| E. Output (BaselineCompare) | QA_Monthly_E_META_0002 | B4 | Recorded physicist |
| F. Energy (scanning and markus) | QA_Monthly_F_META_0001 | B3 | Measurement date |
| F. Energy (scanning and markus) | QA_Monthly_F_META_0002 | B4 | Recorded physicist |
| G. EDW | QA_Monthly_G_META_0001 | B3 | Measurement date |
| G. EDW | QA_Monthly_G_META_0002 | B4 | Recorded physicist |

## Verification
- Native Excel resolved all 193 names; names are unique and suffixes are contiguous from 0001 within each namespace in this one-time migration.
- All 19 groups’ date/person links resolve to the selected date/physicist cells on the correct source worksheet; all fields appear once in the result/context catalog.
- Row insertion, column insertion, cut/move, save/reopen and deletion-to-#REF! passed on a disposable copy. Copy/paste replacement still needs semantic validation.
- At initial name generation, only workbook defined-name XML differed between Update2 and the delivered named copy. All other ZIP parts, including cells/formulas/caches/styles/controls/images/external links, are byte-identical. Update2 and prior workbooks remain unchanged.
- No formula repair, clinical validation, live import or trend/report UI implementation was performed.

Files: [machine-readable catalog](MONTHLY_TEST_CATALOG_DRAFT.json), [selection/name registry](PURPLE_MONTHLY_SELECTION.json), [naming guide](TRACKING_NAMING_CONVENTION.md), [tolerance/setup explanation](SOURCE_TOLERANCE_SETUP_REVIEW.md).

## Current monthly golden revision
The user subsequently edited the named output and designated it the monthly golden. Current SHA-256: `81511e867da9f624ffb15cbb7e27cd76a3b55a2aaf96e654b0e24526d4888090`. All 193 tracking names remain. The earlier names-only package comparison describes initial generation, not these later user formula/heading edits. See source review above; no formula was changed by the Templates implementation.

## Local report implementation
Machines & QA now imports registered stable names from returned files, shows grouped previews/issues, selects explicit completed revisions and generates retained monthly trend reports. D1 grouping is approved; other groupings retain their draft labels. The initial names-only verification above is historical; no workbook was edited by the importer/report implementation.
