# Purple monthly tracking names — section scheme v2

Updated November 19, 2026. Current source: Purple_Monthly_Updated2.xlsx. Delivered named copy: Purple_Monthly_Updated2_Named.xlsx. Original and previous workbooks are unchanged.

**193 unique logical fields from 217 purple positions, across seven selected worksheets.** Merged followers share the value cell’s name. Only explicit purple RGB 7030A0 selections are tracked.

## Names and reporting context
Use QA_Monthly_<section>_<sequence>, starting from 0001 per namespace in this explicitly authorized migration. B4_1/B4_2 represent dotted subsections, F_Photon/F_Electron distinguish energy groups, and A_META through G_META hold shared worksheet context. Do not renumber existing v2 names after changes.

The catalog explicitly links every test group to its worksheet’s named measurement date and physicist; see the Report attribution table in [MONTHLY_TEST_CATALOG_DRAFT.md](MONTHLY_TEST_CATALOG_DRAFT.md). If a group needs a different date/person, give it separately selected metadata and an explicit override.

## Preservation and verification
All 193 names resolve to the correct sheet/value anchor in desktop Excel. Row/column insertion, cut/move, save/reopen and deletion-to-#REF! were verified on a disposable copy. Only xl/workbook.xml differs between the supplied Update2 and named output; every other package part is byte-identical. No source values, formulas, styles, controls, images, print settings or external links were changed. No clinical recalculation/validation is claimed.

A v1-to-v2 [identity migration crosswalk](TRACKING_NAME_MIGRATION_V2.json) retains 179 continued fields, 10 retired tracking selections and 14 newly selected fields. Replaced raw-reading/difference metrics must not be joined to the new ratio series.

| Worksheet | Purple positions | Named fields |
|---|---:|---:|
| Coversheet | 0 | 0 |
| Checklist | 0 | 0 |
| A. Safety Tests | 7 | 7 |
| B. Mechanical Tests | 55 | 54 |
| C. Photon Tests | 53 | 52 |
| D. Electron Tests | 35 | 34 |
| E. Output (BaselineCompare) | 21 | 20 |
| F. Energy (scanning and markus) | 39 | 20 |
| G. EDW | 7 | 6 |
| H. DMLC | 0 | 0 |
| I. ISOCal | 0 | 0 |
| J. Image QA | 0 | 0 |
| K. Daily QA Review | 0 | 0 |
| L. VisionRT | 0 | 0 |
| Key | 0 | 0 |
| E. Output (scanning chamber) | 0 | 0 |
| E. Output | 0 | 0 |
| F. Energy | 0 | 0 |
| F. Energy (Markus for e) | 0 | 0 |

## Full registry
Initial addresses are provenance only. Future imports resolve names and validate semantic metadata; the current platform importer is not yet implemented.

| Name | Namespace | Worksheet | Initial cell / merged range | Source type |
|---|---|---|---|---|
| QA_Monthly_A_META_0001 | A_META | A. Safety Tests | B3 | numeric or date |
| QA_Monthly_A_META_0002 | A_META | A. Safety Tests | B4 | text |
| QA_Monthly_A_META_0003 | A_META | A. Safety Tests | B5 | text |
| QA_Monthly_A_0001 | A | A. Safety Tests | C9 | recorded status |
| QA_Monthly_A_0002 | A | A. Safety Tests | C11 | recorded status |
| QA_Monthly_A_0003 | A | A. Safety Tests | C13 | recorded status |
| QA_Monthly_A_0004 | A | A. Safety Tests | C15 | recorded status |
| QA_Monthly_B_META_0001 | B_META | B. Mechanical Tests | B3 | numeric or date |
| QA_Monthly_B_META_0002 | B_META | B. Mechanical Tests | B4:C4 | text |
| QA_Monthly_B1_0001 | B1 | B. Mechanical Tests | B11 | numeric or date |
| QA_Monthly_B1_0002 | B1 | B. Mechanical Tests | C11 | numeric or date |
| QA_Monthly_B1_0003 | B1 | B. Mechanical Tests | D11 | numeric or date |
| QA_Monthly_B1_0004 | B1 | B. Mechanical Tests | E11 | numeric or date |
| QA_Monthly_B1_0005 | B1 | B. Mechanical Tests | B12 | recorded status (formula) |
| QA_Monthly_B1_0006 | B1 | B. Mechanical Tests | C12 | recorded status (formula) |
| QA_Monthly_B1_0007 | B1 | B. Mechanical Tests | D12 | recorded status (formula) |
| QA_Monthly_B1_0008 | B1 | B. Mechanical Tests | E12 | recorded status (formula) |
| QA_Monthly_B2_0001 | B2 | B. Mechanical Tests | D18 | numeric or date |
| QA_Monthly_B2_0002 | B2 | B. Mechanical Tests | E18 | numeric or date |
| QA_Monthly_B2_0003 | B2 | B. Mechanical Tests | F18 | numeric or date |
| QA_Monthly_B2_0004 | B2 | B. Mechanical Tests | D19 | recorded status (formula) |
| QA_Monthly_B2_0005 | B2 | B. Mechanical Tests | E19 | recorded status (formula) |
| QA_Monthly_B2_0006 | B2 | B. Mechanical Tests | F19 | recorded status (formula) |
| QA_Monthly_B3_0001 | B3 | B. Mechanical Tests | D26 | numeric or date |
| QA_Monthly_B3_0002 | B3 | B. Mechanical Tests | E26 | numeric or date |
| QA_Monthly_B3_0003 | B3 | B. Mechanical Tests | F26 | numeric or date |
| QA_Monthly_B3_0004 | B3 | B. Mechanical Tests | G26 | numeric or date |
| QA_Monthly_B3_0005 | B3 | B. Mechanical Tests | D27 | recorded status (formula) |
| QA_Monthly_B3_0006 | B3 | B. Mechanical Tests | E27 | recorded status (formula) |
| QA_Monthly_B3_0007 | B3 | B. Mechanical Tests | F27 | recorded status (formula) |
| QA_Monthly_B3_0008 | B3 | B. Mechanical Tests | G27 | recorded status (formula) |
| QA_Monthly_B4_1_0001 | B4_1 | B. Mechanical Tests | D37 | numeric or date (formula) |
| QA_Monthly_B4_1_0002 | B4_1 | B. Mechanical Tests | G37 | numeric or date (formula) |
| QA_Monthly_B4_1_0003 | B4_1 | B. Mechanical Tests | D38 | numeric or date (formula) |
| QA_Monthly_B4_1_0004 | B4_1 | B. Mechanical Tests | G38 | numeric or date (formula) |
| QA_Monthly_B4_2_0001 | B4_2 | B. Mechanical Tests | C43 | numeric or date |
| QA_Monthly_B4_2_0002 | B4_2 | B. Mechanical Tests | F43 | numeric or date |
| QA_Monthly_B4_2_0003 | B4_2 | B. Mechanical Tests | C44 | numeric or date |
| QA_Monthly_B4_2_0004 | B4_2 | B. Mechanical Tests | F44 | numeric or date |
| QA_Monthly_B5_0001 | B5 | B. Mechanical Tests | C53 | numeric or date |
| QA_Monthly_B5_0002 | B5 | B. Mechanical Tests | D53 | numeric or date |
| QA_Monthly_B5_0003 | B5 | B. Mechanical Tests | E53 | numeric or date |
| QA_Monthly_B5_0004 | B5 | B. Mechanical Tests | F53 | numeric or date |
| QA_Monthly_B5_0005 | B5 | B. Mechanical Tests | C54 | recorded status (formula) |
| QA_Monthly_B5_0006 | B5 | B. Mechanical Tests | D54 | recorded status (formula) |
| QA_Monthly_B5_0007 | B5 | B. Mechanical Tests | E54 | recorded status (formula) |
| QA_Monthly_B5_0008 | B5 | B. Mechanical Tests | F54 | recorded status (formula) |
| QA_Monthly_B6_0001 | B6 | B. Mechanical Tests | C60 | numeric or date |
| QA_Monthly_B6_0002 | B6 | B. Mechanical Tests | D60 | numeric or date |
| QA_Monthly_B6_0003 | B6 | B. Mechanical Tests | E60 | numeric or date |
| QA_Monthly_B6_0004 | B6 | B. Mechanical Tests | C61 | recorded status (formula) |
| QA_Monthly_B6_0005 | B6 | B. Mechanical Tests | D61 | recorded status (formula) |
| QA_Monthly_B6_0006 | B6 | B. Mechanical Tests | E61 | recorded status (formula) |
| QA_Monthly_B7_0001 | B7 | B. Mechanical Tests | C67 | numeric or date |
| QA_Monthly_B7_0002 | B7 | B. Mechanical Tests | D67 | recorded status (formula) |
| QA_Monthly_B7_0003 | B7 | B. Mechanical Tests | C68 | numeric or date |
| QA_Monthly_B7_0004 | B7 | B. Mechanical Tests | D68 | recorded status (formula) |
| QA_Monthly_B7_0005 | B7 | B. Mechanical Tests | C69 | numeric or date |
| QA_Monthly_B7_0006 | B7 | B. Mechanical Tests | D69 | recorded status (formula) |
| QA_Monthly_B9_0001 | B9 | B. Mechanical Tests | C84 | recorded status |
| QA_Monthly_B9_0002 | B9 | B. Mechanical Tests | C86 | recorded status |
| QA_Monthly_C_META_0001 | C_META | C. Photon Tests | B3 | numeric or date |
| QA_Monthly_C_META_0002 | C_META | C. Photon Tests | B4:C4 | text |
| QA_Monthly_C2_0001 | C2 | C. Photon Tests | B13 | numeric or date |
| QA_Monthly_C2_0002 | C2 | C. Photon Tests | C13 | numeric or date |
| QA_Monthly_C2_0003 | C2 | C. Photon Tests | D13 | numeric or date |
| QA_Monthly_C2_0004 | C2 | C. Photon Tests | E13 | numeric or date |
| QA_Monthly_C2_0005 | C2 | C. Photon Tests | B14 | numeric or date |
| QA_Monthly_C2_0006 | C2 | C. Photon Tests | C14 | numeric or date |
| QA_Monthly_C2_0007 | C2 | C. Photon Tests | D14 | numeric or date |
| QA_Monthly_C2_0008 | C2 | C. Photon Tests | E14 | numeric or date |
| QA_Monthly_C2_0009 | C2 | C. Photon Tests | B15 | numeric or date |
| QA_Monthly_C2_0010 | C2 | C. Photon Tests | C15 | numeric or date |
| QA_Monthly_C2_0011 | C2 | C. Photon Tests | D15 | numeric or date |
| QA_Monthly_C2_0012 | C2 | C. Photon Tests | E15 | numeric or date |
| QA_Monthly_C2_0013 | C2 | C. Photon Tests | B16 | numeric or date |
| QA_Monthly_C2_0014 | C2 | C. Photon Tests | C16 | numeric or date |
| QA_Monthly_C2_0015 | C2 | C. Photon Tests | D16 | numeric or date |
| QA_Monthly_C2_0016 | C2 | C. Photon Tests | E16 | numeric or date |
| QA_Monthly_C2_0017 | C2 | C. Photon Tests | B17 | numeric or date |
| QA_Monthly_C2_0018 | C2 | C. Photon Tests | C17 | numeric or date |
| QA_Monthly_C2_0019 | C2 | C. Photon Tests | D17 | numeric or date |
| QA_Monthly_C2_0020 | C2 | C. Photon Tests | E17 | numeric or date |
| QA_Monthly_C2_0021 | C2 | C. Photon Tests | F29 | recorded status (formula) |
| QA_Monthly_C2_0022 | C2 | C. Photon Tests | F30 | recorded status (formula) |
| QA_Monthly_C2_0023 | C2 | C. Photon Tests | F31 | recorded status (formula) |
| QA_Monthly_C2_0024 | C2 | C. Photon Tests | F32 | recorded status (formula) |
| QA_Monthly_C2_0025 | C2 | C. Photon Tests | F33 | recorded status |
| QA_Monthly_C3_0001 | C3 | C. Photon Tests | C40 | numeric or date |
| QA_Monthly_C3_0002 | C3 | C. Photon Tests | D40 | numeric or date |
| QA_Monthly_C3_0003 | C3 | C. Photon Tests | F40 | recorded status (formula) |
| QA_Monthly_C3_0004 | C3 | C. Photon Tests | C41 | numeric or date |
| QA_Monthly_C3_0005 | C3 | C. Photon Tests | D41 | numeric or date |
| QA_Monthly_C3_0006 | C3 | C. Photon Tests | F41 | recorded status (formula) |
| QA_Monthly_C3_0007 | C3 | C. Photon Tests | C42 | numeric or date |
| QA_Monthly_C3_0008 | C3 | C. Photon Tests | D42 | numeric or date |
| QA_Monthly_C3_0009 | C3 | C. Photon Tests | F42 | recorded status (formula) |
| QA_Monthly_C3_0010 | C3 | C. Photon Tests | C43 | numeric or date |
| QA_Monthly_C3_0011 | C3 | C. Photon Tests | D43 | numeric or date |
| QA_Monthly_C3_0012 | C3 | C. Photon Tests | F43 | recorded status (formula) |
| QA_Monthly_C3_0013 | C3 | C. Photon Tests | C44 | numeric or date |
| QA_Monthly_C3_0014 | C3 | C. Photon Tests | D44 | numeric or date |
| QA_Monthly_C3_0015 | C3 | C. Photon Tests | F44 | recorded status (formula) |
| QA_Monthly_C4_0001 | C4 | C. Photon Tests | E51 | numeric or date (formula) |
| QA_Monthly_C4_0002 | C4 | C. Photon Tests | F51 | recorded status (formula) |
| QA_Monthly_C4_0003 | C4 | C. Photon Tests | E52 | numeric or date (formula) |
| QA_Monthly_C4_0004 | C4 | C. Photon Tests | F52 | recorded status (formula) |
| QA_Monthly_C4_0005 | C4 | C. Photon Tests | E53 | numeric or date (formula) |
| QA_Monthly_C4_0006 | C4 | C. Photon Tests | F53 | recorded status |
| QA_Monthly_C4_0007 | C4 | C. Photon Tests | E56 | numeric or date (formula) |
| QA_Monthly_C4_0008 | C4 | C. Photon Tests | F56 | recorded status (formula) |
| QA_Monthly_C4_0009 | C4 | C. Photon Tests | E57 | numeric or date (formula) |
| QA_Monthly_C4_0010 | C4 | C. Photon Tests | F57 | recorded status (formula) |
| QA_Monthly_D_META_0001 | D_META | D. Electron Tests | B3 | numeric or date |
| QA_Monthly_D_META_0002 | D_META | D. Electron Tests | B4:C4 | text |
| QA_Monthly_D1_0001 | D1 | D. Electron Tests | C13 | numeric or date |
| QA_Monthly_D1_0002 | D1 | D. Electron Tests | D13 | numeric or date |
| QA_Monthly_D1_0003 | D1 | D. Electron Tests | E13 | numeric or date |
| QA_Monthly_D1_0004 | D1 | D. Electron Tests | F13 | numeric or date |
| QA_Monthly_D1_0005 | D1 | D. Electron Tests | C14 | numeric or date |
| QA_Monthly_D1_0006 | D1 | D. Electron Tests | D14 | numeric or date |
| QA_Monthly_D1_0007 | D1 | D. Electron Tests | E14 | numeric or date |
| QA_Monthly_D1_0008 | D1 | D. Electron Tests | F14 | numeric or date |
| QA_Monthly_D1_0009 | D1 | D. Electron Tests | C15 | numeric or date |
| QA_Monthly_D1_0010 | D1 | D. Electron Tests | D15 | numeric or date |
| QA_Monthly_D1_0011 | D1 | D. Electron Tests | E15 | numeric or date |
| QA_Monthly_D1_0012 | D1 | D. Electron Tests | F15 | numeric or date |
| QA_Monthly_D1_0013 | D1 | D. Electron Tests | C16 | numeric or date |
| QA_Monthly_D1_0014 | D1 | D. Electron Tests | D16 | numeric or date |
| QA_Monthly_D1_0015 | D1 | D. Electron Tests | E16 | numeric or date |
| QA_Monthly_D1_0016 | D1 | D. Electron Tests | F16 | numeric or date |
| QA_Monthly_D1_0017 | D1 | D. Electron Tests | F31 | recorded status (formula) |
| QA_Monthly_D1_0018 | D1 | D. Electron Tests | F32 | recorded status (formula) |
| QA_Monthly_D1_0019 | D1 | D. Electron Tests | F33 | recorded status (formula) |
| QA_Monthly_D1_0020 | D1 | D. Electron Tests | F34 | recorded status (formula) |
| QA_Monthly_D2_0001 | D2 | D. Electron Tests | C44 | numeric or date |
| QA_Monthly_D2_0002 | D2 | D. Electron Tests | D44 | numeric or date |
| QA_Monthly_D2_0003 | D2 | D. Electron Tests | F44 | recorded status (formula) |
| QA_Monthly_D2_0004 | D2 | D. Electron Tests | C45 | numeric or date |
| QA_Monthly_D2_0005 | D2 | D. Electron Tests | D45 | numeric or date |
| QA_Monthly_D2_0006 | D2 | D. Electron Tests | F45 | recorded status (formula) |
| QA_Monthly_D2_0007 | D2 | D. Electron Tests | C46 | numeric or date |
| QA_Monthly_D2_0008 | D2 | D. Electron Tests | D46 | numeric or date |
| QA_Monthly_D2_0009 | D2 | D. Electron Tests | F46 | recorded status (formula) |
| QA_Monthly_D2_0010 | D2 | D. Electron Tests | C47 | numeric or date |
| QA_Monthly_D2_0011 | D2 | D. Electron Tests | D47 | numeric or date |
| QA_Monthly_D2_0012 | D2 | D. Electron Tests | F47 | recorded status (formula) |
| QA_Monthly_E_META_0001 | E_META | E. Output (BaselineCompare) | B3 | numeric or date |
| QA_Monthly_E_META_0002 | E_META | E. Output (BaselineCompare) | B4:C4 | text |
| QA_Monthly_E_0001 | E | E. Output (BaselineCompare) | G34 | numeric or date (formula) |
| QA_Monthly_E_0002 | E | E. Output (BaselineCompare) | H34 | recorded status (formula) |
| QA_Monthly_E_0003 | E | E. Output (BaselineCompare) | G35 | numeric or date (formula) |
| QA_Monthly_E_0004 | E | E. Output (BaselineCompare) | H35 | recorded status (formula) |
| QA_Monthly_E_0005 | E | E. Output (BaselineCompare) | G36 | numeric or date (formula) |
| QA_Monthly_E_0006 | E | E. Output (BaselineCompare) | H36 | recorded status (formula) |
| QA_Monthly_E_0007 | E | E. Output (BaselineCompare) | G37 | numeric or date (formula) |
| QA_Monthly_E_0008 | E | E. Output (BaselineCompare) | H37 | recorded status (formula) |
| QA_Monthly_E_0009 | E | E. Output (BaselineCompare) | G38 | numeric or date (formula) |
| QA_Monthly_E_0010 | E | E. Output (BaselineCompare) | H38 | recorded status (formula) |
| QA_Monthly_E_0011 | E | E. Output (BaselineCompare) | G41 | numeric or date (formula) |
| QA_Monthly_E_0012 | E | E. Output (BaselineCompare) | H41 | recorded status (formula) |
| QA_Monthly_E_0013 | E | E. Output (BaselineCompare) | G42 | numeric or date (formula) |
| QA_Monthly_E_0014 | E | E. Output (BaselineCompare) | H42 | recorded status (formula) |
| QA_Monthly_E_0015 | E | E. Output (BaselineCompare) | G43 | numeric or date (formula) |
| QA_Monthly_E_0016 | E | E. Output (BaselineCompare) | H43 | recorded status (formula) |
| QA_Monthly_E_0017 | E | E. Output (BaselineCompare) | G44 | numeric or date (formula) |
| QA_Monthly_E_0018 | E | E. Output (BaselineCompare) | H44 | recorded status (formula) |
| QA_Monthly_F_META_0001 | F_META | F. Energy (scanning and markus) | B3 | numeric or date |
| QA_Monthly_F_META_0002 | F_META | F. Energy (scanning and markus) | B4:C4 | text |
| QA_Monthly_F_Photon_0001 | F_Photon | F. Energy (scanning and markus) | E18:E19 | numeric or date (formula) |
| QA_Monthly_F_Photon_0002 | F_Photon | F. Energy (scanning and markus) | H18:H19 | recorded status (formula) |
| QA_Monthly_F_Photon_0003 | F_Photon | F. Energy (scanning and markus) | E20:E21 | numeric or date (formula) |
| QA_Monthly_F_Photon_0004 | F_Photon | F. Energy (scanning and markus) | H20:H21 | recorded status (formula) |
| QA_Monthly_F_Photon_0005 | F_Photon | F. Energy (scanning and markus) | E22:E23 | numeric or date (formula) |
| QA_Monthly_F_Photon_0006 | F_Photon | F. Energy (scanning and markus) | H22:H23 | recorded status (formula) |
| QA_Monthly_F_Photon_0007 | F_Photon | F. Energy (scanning and markus) | E24:E25 | numeric or date (formula) |
| QA_Monthly_F_Photon_0008 | F_Photon | F. Energy (scanning and markus) | H24:H25 | recorded status (formula) |
| QA_Monthly_F_Photon_0009 | F_Photon | F. Energy (scanning and markus) | E26:E27 | numeric or date (formula) |
| QA_Monthly_F_Photon_0010 | F_Photon | F. Energy (scanning and markus) | H26:H27 | recorded status (formula) |
| QA_Monthly_F_Electron_0001 | F_Electron | F. Energy (scanning and markus) | G30:G31 | numeric or date (formula) |
| QA_Monthly_F_Electron_0002 | F_Electron | F. Energy (scanning and markus) | H30:H31 | recorded status (formula) |
| QA_Monthly_F_Electron_0003 | F_Electron | F. Energy (scanning and markus) | G32:G33 | numeric or date (formula) |
| QA_Monthly_F_Electron_0004 | F_Electron | F. Energy (scanning and markus) | H32:H33 | recorded status (formula) |
| QA_Monthly_F_Electron_0005 | F_Electron | F. Energy (scanning and markus) | G34:G35 | numeric or date (formula) |
| QA_Monthly_F_Electron_0006 | F_Electron | F. Energy (scanning and markus) | H34:H35 | recorded status (formula) |
| QA_Monthly_F_Electron_0007 | F_Electron | F. Energy (scanning and markus) | G36:G37 | numeric or date (formula) |
| QA_Monthly_F_Electron_0008 | F_Electron | F. Energy (scanning and markus) | H36:H37 | recorded status (formula) |
| QA_Monthly_G_META_0001 | G_META | G. EDW | B3 | numeric or date |
| QA_Monthly_G_META_0002 | G_META | G. EDW | B4:C4 | text |
| QA_Monthly_G_0001 | G | G. EDW | I22 | numeric or date (formula) |
| QA_Monthly_G_0002 | G | G. EDW | J22 | recorded status |
| QA_Monthly_G_0003 | G | G. EDW | I23 | numeric or date (formula) |
| QA_Monthly_G_0004 | G | G. EDW | J23 | recorded status |
