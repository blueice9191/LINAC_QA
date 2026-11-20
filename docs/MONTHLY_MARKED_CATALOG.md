# Monthly marked-workbook catalog — November 20, 2026

Current revision: **27 sections, 219 tracked fields (196 result fields + 23 shared context fields), plus 27 section-label names**. All 193 existing tracking identities are preserved; 26 selected fields are added. ISOCal C5, Image QA C3 and VisionRT C5 were excluded as accidental fills, as the user confirmed.

Source: `outputs/01a1eaec-87d7-7953-a5f3-b58413208a05/Purple_Monthly_Updated2_Named.xlsx`. Separate prepared copy: `Monthly_QA_Prepared_2026-11-20.xlsx` in the same folder. The original remains unchanged.

Short labels omit the description after each heading; full sentences remain in Excel. Photon headings now use C1/C2/C3 while historical metric names retain C2/C3/C4. Likewise F1/F2 labels coexist with F_Photon/F_Electron metric names. Explicit workbook metadata owns grouping; prefixes do not silently rename or regroup existing identities.

Only explicit red/purple marking fills were cleared. Other fills/conditional formatting, values, formulas, pictures, controls and links remain. Label names and catalog metadata survive native Excel save/reopen; there are no additional worksheets.

## Sections

| Report label | Excel label name | Results | Measurement date / physicist |
|---|---|---:|---|
| B1 · Laser Alignment Tests | QA_Monthly_B1_Label | 8 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| B2 · Optical Indicator (ODI) Test | QA_Monthly_B2_Label | 6 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| B3 · Crosshair Centricity Test | QA_Monthly_B3_Label | 8 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| B4_1 · Symmetric Field Size Test | QA_Monthly_B4_1_Label | 4 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| B4_2 · Asymmetric Field Size Test | QA_Monthly_B4_2_Label | 4 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| B5 · Gantry Rotation Test | QA_Monthly_B5_Label | 8 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| B6 · Collimator Rotation Test | QA_Monthly_B6_Label | 6 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| B7 · Treatment Couch Position Indicators | QA_Monthly_B7_Label | 6 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| B8 · Accessories Test | QA_Monthly_B8_Label | 5 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| B9 · Radiation Field Vs. Light Field Coincidence | QA_Monthly_B9_Label | 2 | QA_Monthly_B_META_0001 / QA_Monthly_B_META_0002 |
| A · Safety Tests | QA_Monthly_A_Label | 4 | QA_Monthly_A_META_0001 / QA_Monthly_A_META_0002 |
| C1 · Flatness and Symmetry | QA_Monthly_C1_Label | 25 | QA_Monthly_C_META_0001 / QA_Monthly_C_META_0002 |
| C2 · Backup Monitor Constancy | QA_Monthly_C2_Label | 15 | QA_Monthly_C_META_0001 / QA_Monthly_C_META_0002 |
| C3 · Dose Rate Output Constancy | QA_Monthly_C3_Label | 10 | QA_Monthly_C_META_0001 / QA_Monthly_C_META_0002 |
| D1 · Flatness and Symmetry | QA_Monthly_D1_Label | 20 | QA_Monthly_D_META_0001 / QA_Monthly_D_META_0002 |
| D2 · Backup Monitor Constancy | QA_Monthly_D2_Label | 12 | QA_Monthly_D_META_0001 / QA_Monthly_D_META_0002 |
| E · Output Measurements | QA_Monthly_E_Label | 18 | QA_Monthly_E_META_0001 / QA_Monthly_E_META_0002 |
| F1 · Photon Energy Check | QA_Monthly_F1_Label | 10 | QA_Monthly_F_META_0001 / QA_Monthly_F_META_0002 |
| F2 · Electron Energy Check | QA_Monthly_F2_Label | 8 | QA_Monthly_F_META_0001 / QA_Monthly_F_META_0002 |
| G · EDW Wedge Factors | QA_Monthly_G_Label | 4 | QA_Monthly_G_META_0001 / QA_Monthly_G_META_0002 |
| H · DMLC QA | QA_Monthly_H_Label | 7 | QA_Monthly_H_META_0001 / QA_Monthly_H_META_0002 |
| I · ISOCal verification | QA_Monthly_I_Label | 1 | QA_Monthly_I_META_0001 / QA_Monthly_I_META_0003 |
| J1 · KV Imaging | QA_Monthly_J1_Label | 1 | QA_Monthly_J_META_0001 / QA_Monthly_J_META_0003 |
| J2 · MV Imaging | QA_Monthly_J2_Label | 1 | QA_Monthly_J_META_0001 / QA_Monthly_J_META_0003 |
| J3 · CBCT | QA_Monthly_J3_Label | 1 | QA_Monthly_J_META_0001 / QA_Monthly_J_META_0003 |
| K · DAILY QA Review | QA_Monthly_K_Label | 1 | not selected / not selected |
| L · Vision RT | QA_Monthly_L_Label | 1 | QA_Monthly_L_META_0001 / QA_Monthly_L_META_0003 |

K has no selected date/physicist fields; reports retain that absence rather than guessing attribution. New VisionRT results use mm, explicitly stated in its worksheet label. New image/DMLC fields are recorded outcomes, not automatically extracted picture measurements.

## Field bindings

### B1 · Laser Alignment Tests

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B1_0001 | Ceiling variation | numeric measurement / mm | B. Mechanical Tests B11 |
| QA_Monthly_B1_0002 | Sagittal variation | numeric measurement / mm | B. Mechanical Tests C11 |
| QA_Monthly_B1_0003 | Left variation | numeric measurement / mm | B. Mechanical Tests D11 |
| QA_Monthly_B1_0004 | Right variation | numeric measurement / mm | B. Mechanical Tests E11 |
| QA_Monthly_B1_0005 | Ceiling recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests B12 |
| QA_Monthly_B1_0006 | Sagittal recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests C12 |
| QA_Monthly_B1_0007 | Left recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests D12 |
| QA_Monthly_B1_0008 | Right recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests E12 |

### B2 · Optical Indicator (ODI) Test

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B2_0001 | Optical distance at source setting 110 | numeric measurement / cm | B. Mechanical Tests D18 |
| QA_Monthly_B2_0002 | Optical distance at source setting 100 | numeric measurement / cm | B. Mechanical Tests E18 |
| QA_Monthly_B2_0003 | Optical distance at source setting 95 | numeric measurement / cm | B. Mechanical Tests F18 |
| QA_Monthly_B2_0004 | Recorded outcome at source setting 110 | recorded outcome / not numeric / provisional | B. Mechanical Tests D19 |
| QA_Monthly_B2_0005 | Recorded outcome at source setting 100 | recorded outcome / not numeric / provisional | B. Mechanical Tests E19 |
| QA_Monthly_B2_0006 | Recorded outcome at source setting 95 | recorded outcome / not numeric / provisional | B. Mechanical Tests F19 |

### B3 · Crosshair Centricity Test

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B3_0001 | Back difference | numeric measurement / mm | B. Mechanical Tests D26 |
| QA_Monthly_B3_0002 | Front difference | numeric measurement / mm | B. Mechanical Tests E26 |
| QA_Monthly_B3_0003 | Left difference | numeric measurement / mm | B. Mechanical Tests F26 |
| QA_Monthly_B3_0004 | Right difference | numeric measurement / mm | B. Mechanical Tests G26 |
| QA_Monthly_B3_0005 | Back recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests D27 |
| QA_Monthly_B3_0006 | Front recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests E27 |
| QA_Monthly_B3_0007 | Left recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests F27 |
| QA_Monthly_B3_0008 | Right recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests G27 |

### B4_1 · Symmetric Field Size Test

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B4_1_0001 | Y width at 4 x 4 | numeric measurement / cm | B. Mechanical Tests D37 |
| QA_Monthly_B4_1_0002 | X width at 4 x 4 | numeric measurement / cm | B. Mechanical Tests G37 |
| QA_Monthly_B4_1_0003 | Y width at 20 x 20 | numeric measurement / cm | B. Mechanical Tests D38 |
| QA_Monthly_B4_1_0004 | X width at 20 x 20 | numeric measurement / cm | B. Mechanical Tests G38 |

### B4_2 · Asymmetric Field Size Test

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B4_2_0001 | X1 measured position | numeric measurement / cm | B. Mechanical Tests C43 |
| QA_Monthly_B4_2_0002 | X2 measured position | numeric measurement / cm | B. Mechanical Tests F43 |
| QA_Monthly_B4_2_0003 | Y1 measured position | numeric measurement / cm | B. Mechanical Tests C44 |
| QA_Monthly_B4_2_0004 | Y2 measured position | numeric measurement / cm | B. Mechanical Tests F44 |

### B5 · Gantry Rotation Test

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B5_0001 | Measured angle at 0 degrees | numeric measurement / deg | B. Mechanical Tests C53 |
| QA_Monthly_B5_0002 | Measured angle at 90 degrees | numeric measurement / deg | B. Mechanical Tests D53 |
| QA_Monthly_B5_0003 | Measured angle at 180 degrees | numeric measurement / deg | B. Mechanical Tests E53 |
| QA_Monthly_B5_0004 | Measured angle at 270 degrees | numeric measurement / deg | B. Mechanical Tests F53 |
| QA_Monthly_B5_0005 | Recorded outcome at 0 degrees | recorded outcome / not numeric / provisional | B. Mechanical Tests C54 |
| QA_Monthly_B5_0006 | Recorded outcome at 90 degrees | recorded outcome / not numeric / provisional | B. Mechanical Tests D54 |
| QA_Monthly_B5_0007 | Recorded outcome at 180 degrees | recorded outcome / not numeric / provisional | B. Mechanical Tests E54 |
| QA_Monthly_B5_0008 | Recorded outcome at 270 degrees | recorded outcome / not numeric / provisional | B. Mechanical Tests F54 |

### B6 · Collimator Rotation Test

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B6_0001 | Measured angle at 0 degrees | numeric measurement / deg | B. Mechanical Tests C60 |
| QA_Monthly_B6_0002 | Measured angle at 90 degrees | numeric measurement / deg | B. Mechanical Tests D60 |
| QA_Monthly_B6_0003 | Measured angle at 270 degrees | numeric measurement / deg | B. Mechanical Tests E60 |
| QA_Monthly_B6_0004 | Recorded outcome at 0 degrees | recorded outcome / not numeric / provisional | B. Mechanical Tests C61 |
| QA_Monthly_B6_0005 | Recorded outcome at 90 degrees | recorded outcome / not numeric / provisional | B. Mechanical Tests D61 |
| QA_Monthly_B6_0006 | Recorded outcome at 270 degrees | recorded outcome / not numeric / provisional | B. Mechanical Tests E61 |

### B7 · Treatment Couch Position Indicators

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B7_0001 | Vertical measured distance | numeric measurement / cm | B. Mechanical Tests C67 |
| QA_Monthly_B7_0002 | Vertical recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests D67 |
| QA_Monthly_B7_0003 | Lateral measured distance | numeric measurement / cm | B. Mechanical Tests C68 |
| QA_Monthly_B7_0004 | Lateral recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests D68 |
| QA_Monthly_B7_0005 | Longitudinal measured distance | numeric measurement / cm | B. Mechanical Tests C69 |
| QA_Monthly_B7_0006 | Longitudinal recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests D69 |

### B8 · Accessories Test

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B8_0001 | 6e | recorded outcome / not numeric / provisional | B. Mechanical Tests B75 |
| QA_Monthly_B8_0002 | 9e | recorded outcome / not numeric / provisional | B. Mechanical Tests B76 |
| QA_Monthly_B8_0003 | 12e | recorded outcome / not numeric / provisional | B. Mechanical Tests B77 |
| QA_Monthly_B8_0004 | 15e | recorded outcome / not numeric / provisional | B. Mechanical Tests B78 |
| QA_Monthly_B8_0005 | 20e | recorded outcome / not numeric / provisional | B. Mechanical Tests B79 |

### B9 · Radiation Field Vs. Light Field Coincidence

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_B9_0001 | photon.6mv recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests C84 |
| QA_Monthly_B9_0002 | photon.10mv recorded outcome | recorded outcome / not numeric / provisional | B. Mechanical Tests C86 |

### A · Safety Tests

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_A_0001 | Warning lights | recorded outcome / not numeric / provisional | A. Safety Tests C9 |
| QA_Monthly_A_0002 | Intercom | recorded outcome / not numeric / provisional | A. Safety Tests C11 |
| QA_Monthly_A_0003 | Video monitor | recorded outcome / not numeric / provisional | A. Safety Tests C13 |
| QA_Monthly_A_0004 | Door interlock | recorded outcome / not numeric / provisional | A. Safety Tests C15 |

### C1 · Flatness and Symmetry

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_C2_0001 | photon.6mv X flatness | numeric measurement / % | C. Photon Tests B13 |
| QA_Monthly_C2_0002 | photon.6mv X symmetry | numeric measurement / % | C. Photon Tests C13 |
| QA_Monthly_C2_0003 | photon.6mv Y flatness | numeric measurement / % | C. Photon Tests D13 |
| QA_Monthly_C2_0004 | photon.6mv Y symmetry | numeric measurement / % | C. Photon Tests E13 |
| QA_Monthly_C2_0005 | photon.6mv_fff X flatness | numeric measurement / % | C. Photon Tests B14 |
| QA_Monthly_C2_0006 | photon.6mv_fff X symmetry | numeric measurement / % | C. Photon Tests C14 |
| QA_Monthly_C2_0007 | photon.6mv_fff Y flatness | numeric measurement / % | C. Photon Tests D14 |
| QA_Monthly_C2_0008 | photon.6mv_fff Y symmetry | numeric measurement / % | C. Photon Tests E14 |
| QA_Monthly_C2_0009 | photon.10mv X flatness | numeric measurement / % | C. Photon Tests B15 |
| QA_Monthly_C2_0010 | photon.10mv X symmetry | numeric measurement / % | C. Photon Tests C15 |
| QA_Monthly_C2_0011 | photon.10mv Y flatness | numeric measurement / % | C. Photon Tests D15 |
| QA_Monthly_C2_0012 | photon.10mv Y symmetry | numeric measurement / % | C. Photon Tests E15 |
| QA_Monthly_C2_0013 | photon.10mv_fff X flatness | numeric measurement / % | C. Photon Tests B16 |
| QA_Monthly_C2_0014 | photon.10mv_fff X symmetry | numeric measurement / % | C. Photon Tests C16 |
| QA_Monthly_C2_0015 | photon.10mv_fff Y flatness | numeric measurement / % | C. Photon Tests D16 |
| QA_Monthly_C2_0016 | photon.10mv_fff Y symmetry | numeric measurement / % | C. Photon Tests E16 |
| QA_Monthly_C2_0017 | photon.15mv X flatness | numeric measurement / % | C. Photon Tests B17 |
| QA_Monthly_C2_0018 | photon.15mv X symmetry | numeric measurement / % | C. Photon Tests C17 |
| QA_Monthly_C2_0019 | photon.15mv Y flatness | numeric measurement / % | C. Photon Tests D17 |
| QA_Monthly_C2_0020 | photon.15mv Y symmetry | numeric measurement / % | C. Photon Tests E17 |
| QA_Monthly_C2_0021 | photon.6mv combined recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F29 |
| QA_Monthly_C2_0022 | photon.6mv_fff combined recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F30 |
| QA_Monthly_C2_0023 | photon.10mv combined recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F31 |
| QA_Monthly_C2_0024 | photon.10mv_fff combined recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F32 |
| QA_Monthly_C2_0025 | photon.15mv combined recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F33 |

### C2 · Backup Monitor Constancy

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_C3_0001 | photon.6mv MU1 reading | numeric measurement / MU | C. Photon Tests C40 |
| QA_Monthly_C3_0002 | photon.6mv MU2 reading | numeric measurement / MU | C. Photon Tests D40 |
| QA_Monthly_C3_0003 | photon.6mv recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F40 |
| QA_Monthly_C3_0004 | photon.6mv_fff MU1 reading | numeric measurement / MU | C. Photon Tests C41 |
| QA_Monthly_C3_0005 | photon.6mv_fff MU2 reading | numeric measurement / MU | C. Photon Tests D41 |
| QA_Monthly_C3_0006 | photon.6mv_fff recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F41 |
| QA_Monthly_C3_0007 | photon.10mv MU1 reading | numeric measurement / MU | C. Photon Tests C42 |
| QA_Monthly_C3_0008 | photon.10mv MU2 reading | numeric measurement / MU | C. Photon Tests D42 |
| QA_Monthly_C3_0009 | photon.10mv recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F42 |
| QA_Monthly_C3_0010 | photon.10mv_fff MU1 reading | numeric measurement / MU | C. Photon Tests C43 |
| QA_Monthly_C3_0011 | photon.10mv_fff MU2 reading | numeric measurement / MU | C. Photon Tests D43 |
| QA_Monthly_C3_0012 | photon.10mv_fff recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F43 |
| QA_Monthly_C3_0013 | photon.15mv MU1 reading | numeric measurement / MU | C. Photon Tests C44 |
| QA_Monthly_C3_0014 | photon.15mv MU2 reading | numeric measurement / MU | C. Photon Tests D44 |
| QA_Monthly_C3_0015 | photon.15mv recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F44 |

### C3 · Dose Rate Output Constancy

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_C4_0001 | photon.6mv dose-rate ratio | numeric measurement / ratio | C. Photon Tests E51 |
| QA_Monthly_C4_0002 | photon.6mv recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F51 |
| QA_Monthly_C4_0003 | photon.10mv dose-rate ratio | numeric measurement / ratio | C. Photon Tests E52 |
| QA_Monthly_C4_0004 | photon.10mv recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F52 |
| QA_Monthly_C4_0005 | photon.15mv dose-rate ratio | numeric measurement / ratio | C. Photon Tests E53 |
| QA_Monthly_C4_0006 | photon.15mv recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F53 |
| QA_Monthly_C4_0007 | photon.6mv_fff dose-rate ratio | numeric measurement / ratio | C. Photon Tests E56 |
| QA_Monthly_C4_0008 | photon.6mv_fff recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F56 |
| QA_Monthly_C4_0009 | photon.10mv_fff dose-rate ratio | numeric measurement / ratio | C. Photon Tests E57 |
| QA_Monthly_C4_0010 | photon.10mv_fff recorded outcome | recorded outcome / not numeric / provisional | C. Photon Tests F57 |

### D1 · Flatness and Symmetry

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_D1_0001 | electron.6mev X flatness | numeric measurement / % | D. Electron Tests C13 |
| QA_Monthly_D1_0002 | electron.6mev X symmetry | numeric measurement / % | D. Electron Tests D13 |
| QA_Monthly_D1_0003 | electron.6mev Y flatness | numeric measurement / % | D. Electron Tests E13 |
| QA_Monthly_D1_0004 | electron.6mev Y symmetry | numeric measurement / % | D. Electron Tests F13 |
| QA_Monthly_D1_0005 | electron.9mev X flatness | numeric measurement / % | D. Electron Tests C14 |
| QA_Monthly_D1_0006 | electron.9mev X symmetry | numeric measurement / % | D. Electron Tests D14 |
| QA_Monthly_D1_0007 | electron.9mev Y flatness | numeric measurement / % | D. Electron Tests E14 |
| QA_Monthly_D1_0008 | electron.9mev Y symmetry | numeric measurement / % | D. Electron Tests F14 |
| QA_Monthly_D1_0009 | electron.12mev X flatness | numeric measurement / % | D. Electron Tests C15 |
| QA_Monthly_D1_0010 | electron.12mev X symmetry | numeric measurement / % | D. Electron Tests D15 |
| QA_Monthly_D1_0011 | electron.12mev Y flatness | numeric measurement / % | D. Electron Tests E15 |
| QA_Monthly_D1_0012 | electron.12mev Y symmetry | numeric measurement / % | D. Electron Tests F15 |
| QA_Monthly_D1_0013 | electron.15mev X flatness | numeric measurement / % | D. Electron Tests C16 |
| QA_Monthly_D1_0014 | electron.15mev X symmetry | numeric measurement / % | D. Electron Tests D16 |
| QA_Monthly_D1_0015 | electron.15mev Y flatness | numeric measurement / % | D. Electron Tests E16 |
| QA_Monthly_D1_0016 | electron.15mev Y symmetry | numeric measurement / % | D. Electron Tests F16 |
| QA_Monthly_D1_0017 | electron.6mev combined recorded outcome | recorded outcome / not numeric / provisional | D. Electron Tests F31 |
| QA_Monthly_D1_0018 | electron.9mev combined recorded outcome | recorded outcome / not numeric / provisional | D. Electron Tests F32 |
| QA_Monthly_D1_0019 | electron.12mev combined recorded outcome | recorded outcome / not numeric / provisional | D. Electron Tests F33 |
| QA_Monthly_D1_0020 | electron.15mev combined recorded outcome | recorded outcome / not numeric / provisional | D. Electron Tests F34 |

### D2 · Backup Monitor Constancy

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_D2_0001 | electron.6mev MU1 reading | numeric measurement / MU | D. Electron Tests C44 |
| QA_Monthly_D2_0002 | electron.6mev MU2 reading | numeric measurement / MU | D. Electron Tests D44 |
| QA_Monthly_D2_0003 | electron.6mev recorded outcome | recorded outcome / not numeric / provisional | D. Electron Tests F44 |
| QA_Monthly_D2_0004 | electron.9mev MU1 reading | numeric measurement / MU | D. Electron Tests C45 |
| QA_Monthly_D2_0005 | electron.9mev MU2 reading | numeric measurement / MU | D. Electron Tests D45 |
| QA_Monthly_D2_0006 | electron.9mev recorded outcome | recorded outcome / not numeric / provisional | D. Electron Tests F45 |
| QA_Monthly_D2_0007 | electron.12mev MU1 reading | numeric measurement / MU | D. Electron Tests C46 |
| QA_Monthly_D2_0008 | electron.12mev MU2 reading | numeric measurement / MU | D. Electron Tests D46 |
| QA_Monthly_D2_0009 | electron.12mev recorded outcome | recorded outcome / not numeric / provisional | D. Electron Tests F46 |
| QA_Monthly_D2_0010 | electron.15mev MU1 reading | numeric measurement / MU | D. Electron Tests C47 |
| QA_Monthly_D2_0011 | electron.15mev MU2 reading | numeric measurement / MU | D. Electron Tests D47 |
| QA_Monthly_D2_0012 | electron.15mev recorded outcome | recorded outcome / not numeric / provisional | D. Electron Tests F47 |

### E · Output Measurements

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_E_0001 | photon.6mv normalized output | numeric measurement / ratio | E. Output (BaselineCompare) G34 |
| QA_Monthly_E_0002 | photon.6mv recorded outcome | recorded outcome / not numeric / provisional | E. Output (BaselineCompare) H34 |
| QA_Monthly_E_0003 | photon.6mv_fff normalized output | numeric measurement / ratio | E. Output (BaselineCompare) G35 |
| QA_Monthly_E_0004 | photon.6mv_fff recorded outcome | recorded outcome / not numeric / provisional | E. Output (BaselineCompare) H35 |
| QA_Monthly_E_0005 | photon.10mv normalized output | numeric measurement / ratio | E. Output (BaselineCompare) G36 |
| QA_Monthly_E_0006 | photon.10mv recorded outcome | recorded outcome / not numeric / provisional | E. Output (BaselineCompare) H36 |
| QA_Monthly_E_0007 | photon.10mv_fff normalized output | numeric measurement / ratio | E. Output (BaselineCompare) G37 |
| QA_Monthly_E_0008 | photon.10mv_fff recorded outcome | recorded outcome / not numeric / provisional | E. Output (BaselineCompare) H37 |
| QA_Monthly_E_0009 | photon.15mv normalized output | numeric measurement / ratio | E. Output (BaselineCompare) G38 |
| QA_Monthly_E_0010 | photon.15mv recorded outcome | recorded outcome / not numeric / provisional | E. Output (BaselineCompare) H38 |
| QA_Monthly_E_0011 | electron.6mev normalized output | numeric measurement / ratio | E. Output (BaselineCompare) G41 |
| QA_Monthly_E_0012 | electron.6mev recorded outcome | recorded outcome / not numeric / provisional | E. Output (BaselineCompare) H41 |
| QA_Monthly_E_0013 | electron.9mev normalized output | numeric measurement / ratio | E. Output (BaselineCompare) G42 |
| QA_Monthly_E_0014 | electron.9mev recorded outcome | recorded outcome / not numeric / provisional | E. Output (BaselineCompare) H42 |
| QA_Monthly_E_0015 | electron.12mev normalized output | numeric measurement / ratio | E. Output (BaselineCompare) G43 |
| QA_Monthly_E_0016 | electron.12mev recorded outcome | recorded outcome / not numeric / provisional | E. Output (BaselineCompare) H43 |
| QA_Monthly_E_0017 | electron.15mev normalized output | numeric measurement / ratio | E. Output (BaselineCompare) G44 |
| QA_Monthly_E_0018 | electron.15mev recorded outcome | recorded outcome / not numeric / provisional | E. Output (BaselineCompare) H44 |

### F1 · Photon Energy Check

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_F_Photon_0001 | photon.6mv monthly PDD ratio | numeric measurement / ratio | F. Energy (scanning and markus) E18 |
| QA_Monthly_F_Photon_0002 | photon.6mv recorded outcome | recorded outcome / not numeric / provisional | F. Energy (scanning and markus) H18 |
| QA_Monthly_F_Photon_0003 | photon.6mv_fff monthly PDD ratio | numeric measurement / ratio | F. Energy (scanning and markus) E20 |
| QA_Monthly_F_Photon_0004 | photon.6mv_fff recorded outcome | recorded outcome / not numeric / provisional | F. Energy (scanning and markus) H20 |
| QA_Monthly_F_Photon_0005 | photon.10mv monthly PDD ratio | numeric measurement / ratio | F. Energy (scanning and markus) E22 |
| QA_Monthly_F_Photon_0006 | photon.10mv recorded outcome | recorded outcome / not numeric / provisional | F. Energy (scanning and markus) H22 |
| QA_Monthly_F_Photon_0007 | photon.10mv_fff monthly PDD ratio | numeric measurement / ratio | F. Energy (scanning and markus) E24 |
| QA_Monthly_F_Photon_0008 | photon.10mv_fff recorded outcome | recorded outcome / not numeric / provisional | F. Energy (scanning and markus) H24 |
| QA_Monthly_F_Photon_0009 | photon.15mv monthly PDD ratio | numeric measurement / ratio | F. Energy (scanning and markus) E26 |
| QA_Monthly_F_Photon_0010 | photon.15mv recorded outcome | recorded outcome / not numeric / provisional | F. Energy (scanning and markus) H26 |

### F2 · Electron Energy Check

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_F_Electron_0001 | electron.6mev PDD shift | numeric measurement / mm | F. Energy (scanning and markus) G31 |
| QA_Monthly_F_Electron_0002 | electron.6mev recorded outcome | recorded outcome / not numeric / provisional | F. Energy (scanning and markus) H31 |
| QA_Monthly_F_Electron_0003 | electron.9mev PDD shift | numeric measurement / mm | F. Energy (scanning and markus) G33 |
| QA_Monthly_F_Electron_0004 | electron.9mev recorded outcome | recorded outcome / not numeric / provisional | F. Energy (scanning and markus) H33 |
| QA_Monthly_F_Electron_0005 | electron.12mev PDD shift | numeric measurement / mm | F. Energy (scanning and markus) G35 |
| QA_Monthly_F_Electron_0006 | electron.12mev recorded outcome | recorded outcome / not numeric / provisional | F. Energy (scanning and markus) H35 |
| QA_Monthly_F_Electron_0007 | electron.15mev PDD shift | numeric measurement / mm | F. Energy (scanning and markus) G37 |
| QA_Monthly_F_Electron_0008 | electron.15mev recorded outcome | recorded outcome / not numeric / provisional | F. Energy (scanning and markus) H37 |

### G · EDW Wedge Factors

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_G_0001 | photon.6mv measured/standard factor | numeric measurement / ratio | G. EDW I22 |
| QA_Monthly_G_0002 | photon.6mv recorded outcome | recorded outcome / not numeric / provisional | G. EDW J22 |
| QA_Monthly_G_0003 | photon.10mv measured/standard factor | numeric measurement / ratio | G. EDW I23 |
| QA_Monthly_G_0004 | photon.10mv recorded outcome | recorded outcome / not numeric / provisional | G. EDW J23 |

### H · DMLC QA

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_H_0001 | Dose Rate & Gantry Speed — recorded outcome | recorded outcome / not numeric / provisional | H. DMLC E11 |
| QA_Monthly_H_0002 | Dose Rate & MLC — recorded outcome | recorded outcome / not numeric / provisional | H. DMLC E12 |
| QA_Monthly_H_0003 | Rotational Average — recorded outcome | recorded outcome / not numeric / provisional | H. DMLC H16 |
| QA_Monthly_H_0004 | Gantry 0 — recorded outcome | recorded outcome / not numeric / provisional | H. DMLC H17 |
| QA_Monthly_H_0005 | Gantry 90 — recorded outcome | recorded outcome / not numeric / provisional | H. DMLC H18 |
| QA_Monthly_H_0006 | Gantry 180 — recorded outcome | recorded outcome / not numeric / provisional | H. DMLC H19 |
| QA_Monthly_H_0007 | Gantry 270 — recorded outcome | recorded outcome / not numeric / provisional | H. DMLC H20 |

### I · ISOCal verification

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_I_0001 | Result — recorded outcome | recorded outcome / not numeric / provisional | I. ISOCal B14 |

### J1 · KV Imaging

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_J1_0001 | J1: KV Imaging — recorded outcome | recorded outcome / not numeric / provisional | J. Image QA C8 |

### J2 · MV Imaging

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_J2_0001 | J2: MV Imaging — recorded outcome | recorded outcome / not numeric / provisional | J. Image QA C10 |

### J3 · CBCT

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_J3_0001 | J3: CBCT — recorded outcome | recorded outcome / not numeric / provisional | J. Image QA C12 |

### K · DAILY QA Review

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_K_0001 | Result — recorded outcome | recorded outcome / not numeric / provisional | K. Daily QA Review A6 |

### L · Vision RT

| Excel name | Meaning | Role / unit | Initial cell |
|---|---|---|---|
| QA_Monthly_L_0001 | Result (mm): | numeric measurement / mm | L. VisionRT B13 |

## Shared context

| Excel name | Meaning | Initial cell |
|---|---|---|
| QA_Monthly_B_META_0001 | Measurement date | B. Mechanical Tests B3 |
| QA_Monthly_B_META_0002 | Recorded physicist | B. Mechanical Tests B4 |
| QA_Monthly_A_META_0001 | Measurement date | A. Safety Tests B3 |
| QA_Monthly_A_META_0002 | Recorded physicist | A. Safety Tests B4 |
| QA_Monthly_A_META_0003 | Machine identity | A. Safety Tests B5 |
| QA_Monthly_C_META_0001 | Measurement date | C. Photon Tests B3 |
| QA_Monthly_C_META_0002 | Recorded physicist | C. Photon Tests B4 |
| QA_Monthly_D_META_0001 | Measurement date | D. Electron Tests B3 |
| QA_Monthly_D_META_0002 | Recorded physicist | D. Electron Tests B4 |
| QA_Monthly_E_META_0001 | Measurement date | E. Output (BaselineCompare) B3 |
| QA_Monthly_E_META_0002 | Recorded physicist | E. Output (BaselineCompare) B4 |
| QA_Monthly_F_META_0001 | Measurement date | F. Energy (scanning and markus) B3 |
| QA_Monthly_F_META_0002 | Recorded physicist | F. Energy (scanning and markus) B4 |
| QA_Monthly_G_META_0001 | Measurement date | G. EDW B3 |
| QA_Monthly_G_META_0002 | Recorded physicist | G. EDW B4 |
| QA_Monthly_H_META_0001 | Measurement date | H. DMLC B3 |
| QA_Monthly_H_META_0002 | Recorded physicist | H. DMLC B4 |
| QA_Monthly_I_META_0001 | Measurement date | I. ISOCal B5 |
| QA_Monthly_I_META_0003 | Recorded physicist | I. ISOCal B6 |
| QA_Monthly_J_META_0001 | Measurement date | J. Image QA B3 |
| QA_Monthly_J_META_0003 | Recorded physicist | J. Image QA B4 |
| QA_Monthly_L_META_0001 | Measurement date | L. VisionRT B5 |
| QA_Monthly_L_META_0003 | Recorded physicist | L. VisionRT B6 |

## Verification and provenance

- Native Excel resolved all **246** field/label names; marking fills are clear and all 219 selected saved values remain readable.
- Original native worksheet/object counts preserved; catalog survives save/reopen and a second preparation adds no tracking identities. First-page renderings of all 12 affected worksheets reviewed.
- XML comparison verifies worksheet values/formulas/caches are unchanged beyond selected-cell styles, and unrelated ZIP parts are byte-identical.
- Source SHA-256: `92a070268e50342ffdc46a8c895ba446113ec257ab6596a43ac32503464c46ab`.
- Prepared SHA-256: `ce3f59a1de5703b46abc4c434e5bd331302ff543d537fd88661362ac704d9ad0`.
- This verifies preparation and saved-data handling, not clinical correctness or independent cache freshness. Earlier immutable imports/reports retain their original catalogs.

Machine-readable catalog: [MONTHLY_MARKED_CATALOG.json](MONTHLY_MARKED_CATALOG.json). Legacy fallback: [MONTHLY_TEST_CATALOG_DRAFT.md](MONTHLY_TEST_CATALOG_DRAFT.md).
