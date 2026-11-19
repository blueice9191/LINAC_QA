# Monthly test catalog draft

November 18, 2026. The user approved the D1 grouping and requested the same pattern for the remaining purple-selected fields. **Only D1 grouping is approved; all other groups below are drafts.** Existing names, workbooks and application remain unchanged.

## Proposed navigation
Monthly QA → worksheet section → test group → energy / angle / side / motion → metric and recorded outcome. Show grouped results first, then separate comparable numeric trends and recorded-outcome timelines. There is no overall group PASS inferred by this catalog.

**Coverage: all 189 selected names exactly once — 174 result members in 19 groups, plus 15 shared metadata fields.** Names are not regenerated. No unmarked metrics, comments or PASS cells are added.

| Group | Selected numeric fields | Recorded outcomes | Proposed presentation | Approval |
|---|---:|---:|---|---|
| A · Safety outcomes | 0 | 4 | Outcome timeline by test / setup | Draft |
| B1 · Laser alignment | 4 | 0 | laser variation | Draft |
| B2 · Optical distance indicator | 3 | 3 | optical distance | Draft |
| B3 · Crosshair centricity | 4 | 4 | crosshair difference | Draft |
| B4.1 · Symmetric field size | 4 | 0 | jaw pair width | Draft |
| B4.2 · Asymmetric jaw positioning | 4 | 0 | jaw position | Draft |
| B5 · Gantry rotation | 4 | 4 | measured angle | Draft |
| B6 · Collimator rotation | 3 | 3 | measured angle | Draft |
| B7 · Couch position indicators | 3 | 3 | measured distance | Draft |
| B9 · Radiation/light field coincidence | 0 | 2 | Outcome timeline by test / setup | Draft |
| C2 · Photon flatness and symmetry | 20 | 5 | x flatness, x symmetry, y flatness, y symmetry | Draft |
| C3 · Photon backup monitor | 10 | 5 | monitor reading | Draft |
| C4 · Dose-rate output constancy | 5 | 5 | first rate reading | Draft |
| D1 · Electron flatness and symmetry | 16 | 4 | x flatness, x symmetry, y flatness, y symmetry | Approved grouping |
| D2 · Electron backup monitor | 8 | 4 | monitor reading | Draft |
| E · Baseline-comparison output | 9 | 9 | normalized output | Draft |
| F · Photon energy check | 5 | 5 | pdd ratio difference | Draft |
| F · Electron energy check | 4 | 4 | pdd shift | Draft |
| G · EDW wedge factor | 2 | 2 | measured standard ratio | Draft |

## Shared context
Each marked worksheet date and physicist is retained once and linked to its groups. Safety also has a selected machine identity. Other unmarked machine labels can be read for identity validation, but are not additional tracked fields. Participant text is not an authenticated signature.

## Decisions before charting
1. **B2 ODI:** confirm distance scale/units; source says mm but source settings are 110/100/95. No unit conversion is applied.
2. **B4.1 symmetric field widths:** distinguish selected X/Y width sums from the cm2 field-area header; confirm length units.
3. **C4 dose-rate readings:** confirm raw reading units. Only the first-rate readings are marked, not the source ratio. The selected 15 MV reading is blank while its status says Yes. Present missing numeric evidence beside the recorded outcome.
4. **Photon energy difference:** source header says %, while the formula stores a difference of ratios. Confirm display scaling before building the trend; keep separate from electron shifts in mm.
5. **Source tolerances/setup:** R1/R2/R3 and detector/depth/baseline differences remain open. No repaired formulas, new tolerance bands or clinical validation are included.

## Detailed group membership
Every entry below uses its existing Excel name. Initial cells are a review aid only; import must resolve the name after structural edits. Metric and dimension labels are proposed semantic catalog labels, not newly calculated measurements.

### A · Safety outcomes
draft for user review.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0004 | C9 | Warning lights | Not applicable | recorded outcome |
| QA_Monthly_0005 | C11 | Intercom | Not applicable | recorded outcome |
| QA_Monthly_0006 | C13 | Video monitor | Not applicable | recorded outcome |
| QA_Monthly_0007 | C15 | Door interlock | Not applicable | recorded outcome |

### B1 · Laser alignment
draft for user review.
- Only four marked variations are tracked; unmarked PASS cells are not added. Existing discrepancy R2 concerns the source signed-comparison rule.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0010 | B11 | Ceiling variation | mm | numeric measurement |
| QA_Monthly_0011 | C11 | Sagittal variation | mm | numeric measurement |
| QA_Monthly_0012 | D11 | Left variation | mm | numeric measurement |
| QA_Monthly_0013 | E11 | Right variation | mm | numeric measurement |

### B2 · Optical distance indicator
draft for user review.
- Source labels distance as mm, while setup values 110/100/95 suggest a scale/unit question. Preserve raw units and confirm before comparing or converting.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0014 | D18 | Optical distance at source setting 110 | To confirm | numeric measurement |
| QA_Monthly_0017 | D19 | Recorded outcome at source setting 110 | Not applicable | recorded outcome |
| QA_Monthly_0015 | E18 | Optical distance at source setting 100 | To confirm | numeric measurement |
| QA_Monthly_0018 | E19 | Recorded outcome at source setting 100 | Not applicable | recorded outcome |
| QA_Monthly_0016 | F18 | Optical distance at source setting 95 | To confirm | numeric measurement |
| QA_Monthly_0019 | F19 | Recorded outcome at source setting 95 | Not applicable | recorded outcome |

### B3 · Crosshair centricity
draft for user review.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0020 | D26 | Back difference | mm | numeric measurement |
| QA_Monthly_0024 | D27 | Back recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0021 | E26 | Front difference | mm | numeric measurement |
| QA_Monthly_0025 | E27 | Front recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0022 | F26 | Left difference | mm | numeric measurement |
| QA_Monthly_0026 | F27 | Left recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0023 | G26 | Right difference | mm | numeric measurement |
| QA_Monthly_0027 | G27 | Right recorded outcome | Not applicable | recorded outcome |

### B4.1 · Symmetric field size
draft for user review.
- Only selected X1+X2/Y1+Y2 totals are tracked. Header mentions field area (cm2), while selected sums represent widths; confirm length units before plotting.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0028 | D37 | Y width at 4 x 4 | To confirm | numeric measurement |
| QA_Monthly_0029 | G37 | X width at 4 x 4 | To confirm | numeric measurement |
| QA_Monthly_0030 | D38 | Y width at 20 x 20 | To confirm | numeric measurement |
| QA_Monthly_0031 | G38 | X width at 20 x 20 | To confirm | numeric measurement |

### B4.2 · Asymmetric jaw positioning
draft for user review.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0032 | C43 | X1 measured position | cm | numeric measurement |
| QA_Monthly_0033 | F43 | X2 measured position | cm | numeric measurement |
| QA_Monthly_0034 | C44 | Y1 measured position | cm | numeric measurement |
| QA_Monthly_0035 | F44 | Y2 measured position | cm | numeric measurement |

### B5 · Gantry rotation
draft for user review.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0036 | C53 | Measured angle at 0 degrees | deg | numeric measurement |
| QA_Monthly_0040 | C54 | Recorded outcome at 0 degrees | Not applicable | recorded outcome |
| QA_Monthly_0037 | D53 | Measured angle at 90 degrees | deg | numeric measurement |
| QA_Monthly_0041 | D54 | Recorded outcome at 90 degrees | Not applicable | recorded outcome |
| QA_Monthly_0038 | E53 | Measured angle at 180 degrees | deg | numeric measurement |
| QA_Monthly_0042 | E54 | Recorded outcome at 180 degrees | Not applicable | recorded outcome |
| QA_Monthly_0039 | F53 | Measured angle at 270 degrees | deg | numeric measurement |
| QA_Monthly_0043 | F54 | Recorded outcome at 270 degrees | Not applicable | recorded outcome |

### B6 · Collimator rotation
draft for user review.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0044 | C60 | Measured angle at 0 degrees | deg | numeric measurement |
| QA_Monthly_0047 | C61 | Recorded outcome at 0 degrees | Not applicable | recorded outcome |
| QA_Monthly_0045 | D60 | Measured angle at 90 degrees | deg | numeric measurement |
| QA_Monthly_0048 | D61 | Recorded outcome at 90 degrees | Not applicable | recorded outcome |
| QA_Monthly_0046 | E60 | Measured angle at 270 degrees | deg | numeric measurement |
| QA_Monthly_0049 | E61 | Recorded outcome at 270 degrees | Not applicable | recorded outcome |

### B7 · Couch position indicators
draft for user review.
- Measured distances are in cm; source tolerance is in mm. Do not convert tolerance bands or manufacture deviations from untracked references.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0050 | C67 | Vertical measured distance | cm | numeric measurement |
| QA_Monthly_0051 | D67 | Vertical recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0052 | C68 | Lateral measured distance | cm | numeric measurement |
| QA_Monthly_0053 | D68 | Lateral recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0054 | C69 | Longitudinal measured distance | cm | numeric measurement |
| QA_Monthly_0055 | D69 | Longitudinal recorded outcome | Not applicable | recorded outcome |

### B9 · Radiation/light field coincidence
draft for user review.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0056 | C84 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0057 | C86 | photon.10mv recorded outcome | Not applicable | recorded outcome |

### C2 · Photon flatness and symmetry
draft for user review.
- Five photon energies, including added 15 MV. R1: written flatness tolerance and formula threshold differ. Detector/baseline notes require compatibility review.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0060 | B13 | photon.6mv X flatness | % | numeric measurement |
| QA_Monthly_0061 | C13 | photon.6mv X symmetry | % | numeric measurement |
| QA_Monthly_0062 | D13 | photon.6mv Y flatness | % | numeric measurement |
| QA_Monthly_0063 | E13 | photon.6mv Y symmetry | % | numeric measurement |
| QA_Monthly_0080 | F29 | photon.6mv combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0064 | B14 | photon.6mv_fff X flatness | % | numeric measurement |
| QA_Monthly_0065 | C14 | photon.6mv_fff X symmetry | % | numeric measurement |
| QA_Monthly_0066 | D14 | photon.6mv_fff Y flatness | % | numeric measurement |
| QA_Monthly_0067 | E14 | photon.6mv_fff Y symmetry | % | numeric measurement |
| QA_Monthly_0081 | F30 | photon.6mv_fff combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0068 | B15 | photon.10mv X flatness | % | numeric measurement |
| QA_Monthly_0069 | C15 | photon.10mv X symmetry | % | numeric measurement |
| QA_Monthly_0070 | D15 | photon.10mv Y flatness | % | numeric measurement |
| QA_Monthly_0071 | E15 | photon.10mv Y symmetry | % | numeric measurement |
| QA_Monthly_0082 | F31 | photon.10mv combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0072 | B16 | photon.10mv_fff X flatness | % | numeric measurement |
| QA_Monthly_0073 | C16 | photon.10mv_fff X symmetry | % | numeric measurement |
| QA_Monthly_0074 | D16 | photon.10mv_fff Y flatness | % | numeric measurement |
| QA_Monthly_0075 | E16 | photon.10mv_fff Y symmetry | % | numeric measurement |
| QA_Monthly_0083 | F32 | photon.10mv_fff combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0076 | B17 | photon.15mv X flatness | % | numeric measurement |
| QA_Monthly_0077 | C17 | photon.15mv X symmetry | % | numeric measurement |
| QA_Monthly_0078 | D17 | photon.15mv Y flatness | % | numeric measurement |
| QA_Monthly_0079 | E17 | photon.15mv Y symmetry | % | numeric measurement |
| QA_Monthly_0084 | F33 | photon.15mv combined recorded outcome | Not applicable | recorded outcome |

### C3 · Photon backup monitor
draft for user review.
- Track marked MU1/MU2 readings and recorded outcome per energy. Percent-difference cells are unmarked and are not additional trend series.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0085 | C40 | photon.6mv MU1 reading | MU | numeric measurement |
| QA_Monthly_0086 | D40 | photon.6mv MU2 reading | MU | numeric measurement |
| QA_Monthly_0087 | F40 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0088 | C41 | photon.6mv_fff MU1 reading | MU | numeric measurement |
| QA_Monthly_0089 | D41 | photon.6mv_fff MU2 reading | MU | numeric measurement |
| QA_Monthly_0090 | F41 | photon.6mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0091 | C42 | photon.10mv MU1 reading | MU | numeric measurement |
| QA_Monthly_0092 | D42 | photon.10mv MU2 reading | MU | numeric measurement |
| QA_Monthly_0093 | F42 | photon.10mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0094 | C43 | photon.10mv_fff MU1 reading | MU | numeric measurement |
| QA_Monthly_0095 | D43 | photon.10mv_fff MU2 reading | MU | numeric measurement |
| QA_Monthly_0096 | F43 | photon.10mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0097 | C44 | photon.15mv MU1 reading | MU | numeric measurement |
| QA_Monthly_0098 | D44 | photon.15mv MU2 reading | MU | numeric measurement |
| QA_Monthly_0099 | F44 | photon.15mv recorded outcome | Not applicable | recorded outcome |

### C4 · Dose-rate output constancy
draft for user review.
- Only the marked first-rate reading and recorded outcome are tracked; second-rate readings and ratio columns are unmarked. The reading charge/unit needs confirmation. C53 is a selected blank while F53 records Yes: retain both and flag incomplete supporting data, never invent a value.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0100 | C51 | photon.6mv first-rate reading | To confirm | numeric measurement |
| QA_Monthly_0101 | F51 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0102 | C52 | photon.10mv first-rate reading | To confirm | numeric measurement |
| QA_Monthly_0103 | F52 | photon.10mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0104 | C53 | photon.15mv first-rate reading | To confirm | numeric measurement — selected blank |
| QA_Monthly_0105 | F53 | photon.15mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0106 | C56 | photon.6mv_fff first-rate reading | To confirm | numeric measurement |
| QA_Monthly_0107 | F56 | photon.6mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0108 | C57 | photon.10mv_fff first-rate reading | To confirm | numeric measurement |
| QA_Monthly_0109 | F57 | photon.10mv_fff recorded outcome | Not applicable | recorded outcome |

### D1 · Electron flatness and symmetry
grouping approved.
- User approved grouping. R3 signed-difference rule and differing current/baseline depths/detector context remain unresolved; approval is not formula validation.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0112 | C13 | electron.6mev X flatness | % | numeric measurement |
| QA_Monthly_0113 | D13 | electron.6mev X symmetry | % | numeric measurement |
| QA_Monthly_0114 | E13 | electron.6mev Y flatness | % | numeric measurement |
| QA_Monthly_0115 | F13 | electron.6mev Y symmetry | % | numeric measurement |
| QA_Monthly_0128 | F31 | electron.6mev combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0116 | C14 | electron.9mev X flatness | % | numeric measurement |
| QA_Monthly_0117 | D14 | electron.9mev X symmetry | % | numeric measurement |
| QA_Monthly_0118 | E14 | electron.9mev Y flatness | % | numeric measurement |
| QA_Monthly_0119 | F14 | electron.9mev Y symmetry | % | numeric measurement |
| QA_Monthly_0129 | F32 | electron.9mev combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0120 | C15 | electron.12mev X flatness | % | numeric measurement |
| QA_Monthly_0121 | D15 | electron.12mev X symmetry | % | numeric measurement |
| QA_Monthly_0122 | E15 | electron.12mev Y flatness | % | numeric measurement |
| QA_Monthly_0123 | F15 | electron.12mev Y symmetry | % | numeric measurement |
| QA_Monthly_0130 | F33 | electron.12mev combined recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0124 | C16 | electron.15mev X flatness | % | numeric measurement |
| QA_Monthly_0125 | D16 | electron.15mev X symmetry | % | numeric measurement |
| QA_Monthly_0126 | E16 | electron.15mev Y flatness | % | numeric measurement |
| QA_Monthly_0127 | F16 | electron.15mev Y symmetry | % | numeric measurement |
| QA_Monthly_0131 | F34 | electron.15mev combined recorded outcome | Not applicable | recorded outcome |

### D2 · Electron backup monitor
draft for user review.
- Track marked MU1/MU2 readings and recorded outcome per energy. Percent-difference cells are unmarked and are not additional trend series.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0132 | C44 | electron.6mev MU1 reading | MU | numeric measurement |
| QA_Monthly_0133 | D44 | electron.6mev MU2 reading | MU | numeric measurement |
| QA_Monthly_0134 | F44 | electron.6mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0135 | C45 | electron.9mev MU1 reading | MU | numeric measurement |
| QA_Monthly_0136 | D45 | electron.9mev MU2 reading | MU | numeric measurement |
| QA_Monthly_0137 | F45 | electron.9mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0138 | C46 | electron.12mev MU1 reading | MU | numeric measurement |
| QA_Monthly_0139 | D46 | electron.12mev MU2 reading | MU | numeric measurement |
| QA_Monthly_0140 | F46 | electron.12mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0141 | C47 | electron.15mev MU1 reading | MU | numeric measurement |
| QA_Monthly_0142 | D47 | electron.15mev MU2 reading | MU | numeric measurement |
| QA_Monthly_0143 | F47 | electron.15mev recorded outcome | Not applicable | recorded outcome |

### E · Baseline-comparison output
draft for user review.
- User confirmed normalized ratio with reference 1.0. This revision has nine marked energy results including 15 MV; old eight-result coordinate mapping is superseded.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0146 | G34 | photon.6mv normalized output | ratio | numeric measurement |
| QA_Monthly_0147 | H34 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0148 | G35 | photon.6mv_fff normalized output | ratio | numeric measurement |
| QA_Monthly_0149 | H35 | photon.6mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0150 | G36 | photon.10mv normalized output | ratio | numeric measurement |
| QA_Monthly_0151 | H36 | photon.10mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0152 | G37 | photon.10mv_fff normalized output | ratio | numeric measurement |
| QA_Monthly_0153 | H37 | photon.10mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0154 | G38 | photon.15mv normalized output | ratio | numeric measurement |
| QA_Monthly_0155 | H38 | photon.15mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0156 | G41 | electron.6mev normalized output | ratio | numeric measurement |
| QA_Monthly_0157 | H41 | electron.6mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0158 | G42 | electron.9mev normalized output | ratio | numeric measurement |
| QA_Monthly_0159 | H42 | electron.9mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0160 | G43 | electron.12mev normalized output | ratio | numeric measurement |
| QA_Monthly_0161 | H43 | electron.12mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0162 | G44 | electron.15mev normalized output | ratio | numeric measurement |
| QA_Monthly_0163 | H44 | electron.15mev recorded outcome | Not applicable | recorded outcome |

### F · Photon energy check
draft for user review.
- Proposed subgroup ID: source has no F1 label. Header G17 says percent, but G18/G26 formulas subtract PDD ratios without x100. Keep raw ratio differences; percentage display/scaling needs user agreement. Do not mix with electron shifts.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0166 | G18 | photon.6mv PDD ratio difference | To confirm | numeric measurement |
| QA_Monthly_0167 | H18 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0168 | G20 | photon.6mv_fff PDD ratio difference | To confirm | numeric measurement |
| QA_Monthly_0169 | H20 | photon.6mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0170 | G22 | photon.10mv PDD ratio difference | To confirm | numeric measurement |
| QA_Monthly_0171 | H22 | photon.10mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0172 | G24 | photon.10mv_fff PDD ratio difference | To confirm | numeric measurement |
| QA_Monthly_0173 | H24 | photon.10mv_fff recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0174 | G26 | photon.15mv PDD ratio difference | To confirm | numeric measurement |
| QA_Monthly_0175 | H26 | photon.15mv recorded outcome | Not applicable | recorded outcome |

### F · Electron energy check
draft for user review.
- Proposed subgroup ID: source has no F2 label. Track selected PDD shifts separately in mm; baseline offset table is context, not tracked series.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0176 | G30 | electron.6mev PDD shift | mm | numeric measurement |
| QA_Monthly_0177 | H30 | electron.6mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0178 | G32 | electron.9mev PDD shift | mm | numeric measurement |
| QA_Monthly_0179 | H32 | electron.9mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0180 | G34 | electron.12mev PDD shift | mm | numeric measurement |
| QA_Monthly_0181 | H34 | electron.12mev recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0182 | G36 | electron.15mev PDD shift | mm | numeric measurement |
| QA_Monthly_0183 | H36 | electron.15mev recorded outcome | Not applicable | recorded outcome |

### G · EDW wedge factor
draft for user review.
- Only measured/standard ratios and the adjacent recorded outcomes are selected; unmarked summary PASS and raw readings are not added.

| Excel name | Initial cell | Proposed item | Unit | Type |
|---|---|---|---|---|
| QA_Monthly_0186 | I22 | photon.6mv measured/standard factor | ratio | numeric measurement |
| QA_Monthly_0187 | J22 | photon.6mv recorded outcome | Not applicable | recorded outcome |
| QA_Monthly_0188 | I23 | photon.10mv measured/standard factor | ratio | numeric measurement |
| QA_Monthly_0189 | J23 | photon.10mv recorded outcome | Not applicable | recorded outcome |

## Context bindings
| Worksheet | Name | Initial cell | Purpose |
|---|---|---|---|
| A. Safety Tests | QA_Monthly_0001 | B3 | Measurement date |
| A. Safety Tests | QA_Monthly_0002 | B4 | Recorded physicist |
| A. Safety Tests | QA_Monthly_0003 | B5 | Machine identity |
| B. Mechanical Tests | QA_Monthly_0008 | B3 | Measurement date |
| B. Mechanical Tests | QA_Monthly_0009 | B4 | Recorded physicist |
| C. Photon Tests | QA_Monthly_0058 | B3 | Measurement date |
| C. Photon Tests | QA_Monthly_0059 | B4 | Recorded physicist |
| D. Electron Tests | QA_Monthly_0110 | B3 | Measurement date |
| D. Electron Tests | QA_Monthly_0111 | B4 | Recorded physicist |
| E. Output (BaselineCompare) | QA_Monthly_0144 | B3 | Measurement date |
| E. Output (BaselineCompare) | QA_Monthly_0145 | B4 | Recorded physicist |
| F. Energy (scanning and markus) | QA_Monthly_0164 | B3 | Measurement date |
| F. Energy (scanning and markus) | QA_Monthly_0165 | B4 | Recorded physicist |
| G. EDW | QA_Monthly_0184 | B3 | Measurement date |
| G. EDW | QA_Monthly_0185 | B4 | Recorded physicist |

## Verification performed
- Checked all 189 catalog bindings against the actual defined names in the named workbook and the user-selected registry; no duplicates or omissions.
- Confirmed 19 group definitions and the 174/15 result/context split; selected blank preserved and unmarked groups excluded.
- Inspected current source headings, beam/axis/setup labels and relevant formulas; unit ambiguities remain explicitly pending.
- Verified source and named-copy hashes unchanged. No live import, two-period trend, new Excel recalculation or application feature was run.

Machine-readable draft: [MONTHLY_TEST_CATALOG_DRAFT.json](MONTHLY_TEST_CATALOG_DRAFT.json). Approved D1 structure: [D1_GROUPING_DRAFT.md](D1_GROUPING_DRAFT.md). Existing source issues: [WORKBOOK_REVIEW.md](WORKBOOK_REVIEW.md).
