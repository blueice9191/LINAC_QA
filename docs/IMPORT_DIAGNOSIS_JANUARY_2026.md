# January 2026 import matching diagnosis

Read-only comparison of Master_T36.xlsx with TrueBeam_SN5717_Monthly_After2025Annual_01.xlsx, November 27, 2026. No workbook or application code changes.

Raw comparison before the authorized label-normalization stage proposes **138 of 234 names** and leaves **96 unresolved**. The output date is recognized as **2026-01-08**. Names include measurements, outcomes, metadata and section labels; these counts are not counts of clinical tests.

## Verified reasons and examples

| Case | Template | January source | Why it is missed |
|---|---|---|---|
| 6X normalized output | E. Output (BaselineCompare)!G31 | Same sheet G33, saved ratio 0.99616411973085373 | 6X occurs at A20 (baseline) and A31 (monthly); source A20 and A33. The algorithm drops duplicated energy anchors before separating tables. G/H headings also repeat for photon/electron tables. Photon aliases are working, but cannot resolve the repeated table roles. |
| Photon flatness/symmetry | C. Photon Tests!B13:E16 | Corresponding cells B13:E16 visibly exist | 6MV is repeated at A13/A20/A27/A37/B47. Row/section-level hierarchy is missing; a human sees the table structure, but the matcher rejects repeated labels. |
| Electron flatness/symmetry | D. Electron Tests!C13:F16 | Corresponding first table C13:F16 exists; later tables have additional energies/shifted rows | Repeated electron-energy labels are discarded. Matching must distinguish the separate tables before resolving energies. |
| EDW factor | G. EDW!I22 and I23 | Same cells I22 and I23, values 1.009604649332585 and 1.0028451551021853 | Both rows have the text 60 EDW (15x15), while energy 6/10 is numeric in B22/B23. Current anchors ignore numeric cells, so the distinguishing energy is lost. J19 also changed Pass? to Sat?. |
| PASS/result cells | Mechanical outcomes, K. Daily QA Review!A6 | Same outcomes exist; daily review A6 contains PASS | PASS/Yes/No are deliberately excluded as structural anchors. The algorithm does not reliably link an outcome row to the measurement/header row above it. |
| Electron energy | F. Energy (scanning and markus)!G29/H29 | Corresponding source G28/H28 | Template adds F.1/F.2 section headings; January lacks those literal headings and has a one-row shift in the electron table. Section boundaries and energy rows need structural matching. |
| ISOCal | Date B5, physicist B6, result B14 | Date B2, physicist B3, result B12 | Section title moved from template A1 to source A9, below the metadata; current section scoping excludes the old metadata above the title. |
| MV imaging summary | J. Image QA!A10/C10 | Same cells exist | MV Imaging also appears at A48. The matcher treats the summary label as ambiguous rather than separating summary and detailed evidence. |

The current generic message “missing cell or ambiguous layout” conflates a genuinely absent cell with a present cell for which the matching evidence was rejected. Most of the examples above are matcher limitations, not absent measurements.

## Genuine absences and meaning differences
- L. VisionRT has no populated cells in January: its four selected template names should remain absent.
- The template selects a 15MV dose-rate ratio/outcome at E49/F49; January has no 15MV row there. The template values themselves are #REF!. Do not fill from a different energy or treat this as a numeric result.
- ODI labels say cm in the current template and mm in January, while the January readings are 110, 100, 95.1. The intended unit needs user confirmation; no automatic conversion was performed.
- Photon flatness criteria differ: January says ±3%, whereas the current template says ±1% from baseline. Numeric fields can still be located, but the historical outcome must not be recalculated or presented as if evaluated against the new criterion.
- All eight selected photon PDD ratio/outcome names are currently proposed successfully at E18/H18, E20/H20, E22/H22 and E24/H24. Photon output is the separate repeated-table problem above.

## Recommended next design (not implemented)
Match a hierarchy: worksheet → test section → table role → beam/row identity → measurement column. Support merged/multi-row headers, validated numeric identifiers (energy, angle, source setting), outcome rows linked to their measurement row and approved header aliases. Separate missing, ambiguous, unsupported layout and unit/method warnings in the review UI. Validate an explicit expected-cell list against this January example before applying the method to other files. Do not use unrestricted nearest-cell or same-coordinate guessing.

## Per-worksheet coverage

| Worksheet | Proposed | Unresolved |
|---|---:|---:|
| A. Safety Tests | 8 | 0 |
| B. Mechanical Tests | 48 | 21 |
| C. Photon Tests | 25 | 22 |
| D. Electron Tests | 16 | 20 |
| E. Output (BaselineCompare) | 11 | 8 |
| F. Energy (scanning and markus) | 10 | 10 |
| G. EDW | 3 | 4 |
| H. DMLC | 10 | 0 |
| I. ISOCal | 1 | 3 |
| J. Image QA | 5 | 3 |
| K. Daily QA Review | 1 | 1 |
| L. VisionRT | 0 | 4 |

## Unresolved names in this comparison

| Name | Template cell | Catalog description |
|---|---|---|
| QA_Monthly_B1_0005 | B. Mechanical Tests!B12 | Ceiling recorded outcome |
| QA_Monthly_B1_0006 | B. Mechanical Tests!C12 | Sagittal recorded outcome |
| QA_Monthly_B1_0007 | B. Mechanical Tests!D12 | Left recorded outcome |
| QA_Monthly_B1_0008 | B. Mechanical Tests!E12 | Right recorded outcome |
| QA_Monthly_B2_0001 | B. Mechanical Tests!D18 | Optical distance at source setting 110 |
| QA_Monthly_B2_0002 | B. Mechanical Tests!E18 | Optical distance at source setting 100 |
| QA_Monthly_B2_0003 | B. Mechanical Tests!F18 | Optical distance at source setting 95 |
| QA_Monthly_B2_0004 | B. Mechanical Tests!D19 | Recorded outcome at source setting 110 |
| QA_Monthly_B2_0005 | B. Mechanical Tests!E19 | Recorded outcome at source setting 100 |
| QA_Monthly_B2_0006 | B. Mechanical Tests!F19 | Recorded outcome at source setting 95 |
| QA_Monthly_B3_0005 | B. Mechanical Tests!D27 | Back recorded outcome |
| QA_Monthly_B3_0006 | B. Mechanical Tests!E27 | Front recorded outcome |
| QA_Monthly_B3_0007 | B. Mechanical Tests!F27 | Left recorded outcome |
| QA_Monthly_B3_0008 | B. Mechanical Tests!G27 | Right recorded outcome |
| QA_Monthly_B5_0005 | B. Mechanical Tests!C54 | Recorded outcome at 0 degrees |
| QA_Monthly_B5_0006 | B. Mechanical Tests!D54 | Recorded outcome at 90 degrees |
| QA_Monthly_B5_0007 | B. Mechanical Tests!E54 | Recorded outcome at 180 degrees |
| QA_Monthly_B5_0008 | B. Mechanical Tests!F54 | Recorded outcome at 270 degrees |
| QA_Monthly_B6_0004 | B. Mechanical Tests!C61 | Recorded outcome at 0 degrees |
| QA_Monthly_B6_0005 | B. Mechanical Tests!D61 | Recorded outcome at 90 degrees |
| QA_Monthly_B6_0006 | B. Mechanical Tests!E61 | Recorded outcome at 270 degrees |
| QA_Monthly_C2_0001 | C. Photon Tests!B13 | photon.6mv X flatness |
| QA_Monthly_C2_0002 | C. Photon Tests!C13 | photon.6mv X symmetry |
| QA_Monthly_C2_0003 | C. Photon Tests!D13 | photon.6mv Y flatness |
| QA_Monthly_C2_0004 | C. Photon Tests!E13 | photon.6mv Y symmetry |
| QA_Monthly_C2_0005 | C. Photon Tests!B14 | photon.6mv_fff X flatness |
| QA_Monthly_C2_0006 | C. Photon Tests!C14 | photon.6mv_fff X symmetry |
| QA_Monthly_C2_0007 | C. Photon Tests!D14 | photon.6mv_fff Y flatness |
| QA_Monthly_C2_0008 | C. Photon Tests!E14 | photon.6mv_fff Y symmetry |
| QA_Monthly_C2_0009 | C. Photon Tests!B15 | photon.10mv X flatness |
| QA_Monthly_C2_0010 | C. Photon Tests!C15 | photon.10mv X symmetry |
| QA_Monthly_C2_0011 | C. Photon Tests!D15 | photon.10mv Y flatness |
| QA_Monthly_C2_0012 | C. Photon Tests!E15 | photon.10mv Y symmetry |
| QA_Monthly_C2_0013 | C. Photon Tests!B16 | photon.10mv_fff X flatness |
| QA_Monthly_C2_0014 | C. Photon Tests!C16 | photon.10mv_fff X symmetry |
| QA_Monthly_C2_0015 | C. Photon Tests!D16 | photon.10mv_fff Y flatness |
| QA_Monthly_C2_0016 | C. Photon Tests!E16 | photon.10mv_fff Y symmetry |
| QA_Monthly_C2_0021 | C. Photon Tests!F27 | photon.6mv combined recorded outcome |
| QA_Monthly_C2_0022 | C. Photon Tests!F28 | photon.6mv_fff combined recorded outcome |
| QA_Monthly_C2_0023 | C. Photon Tests!F29 | photon.10mv combined recorded outcome |
| QA_Monthly_C2_0024 | C. Photon Tests!F30 | photon.10mv_fff combined recorded outcome |
| QA_Monthly_C4_0005 | C. Photon Tests!E49 | photon.15mv dose-rate ratio |
| QA_Monthly_C4_0006 | C. Photon Tests!F49 | photon.15mv recorded outcome |
| QA_Monthly_D1_0001 | D. Electron Tests!C13 | electron.6mev X flatness |
| QA_Monthly_D1_0002 | D. Electron Tests!D13 | electron.6mev X symmetry |
| QA_Monthly_D1_0003 | D. Electron Tests!E13 | electron.6mev Y flatness |
| QA_Monthly_D1_0004 | D. Electron Tests!F13 | electron.6mev Y symmetry |
| QA_Monthly_D1_0005 | D. Electron Tests!C14 | electron.9mev X flatness |
| QA_Monthly_D1_0006 | D. Electron Tests!D14 | electron.9mev X symmetry |
| QA_Monthly_D1_0007 | D. Electron Tests!E14 | electron.9mev Y flatness |
| QA_Monthly_D1_0008 | D. Electron Tests!F14 | electron.9mev Y symmetry |
| QA_Monthly_D1_0009 | D. Electron Tests!C15 | electron.12mev X flatness |
| QA_Monthly_D1_0010 | D. Electron Tests!D15 | electron.12mev X symmetry |
| QA_Monthly_D1_0011 | D. Electron Tests!E15 | electron.12mev Y flatness |
| QA_Monthly_D1_0012 | D. Electron Tests!F15 | electron.12mev Y symmetry |
| QA_Monthly_D1_0013 | D. Electron Tests!C16 | electron.15mev X flatness |
| QA_Monthly_D1_0014 | D. Electron Tests!D16 | electron.15mev X symmetry |
| QA_Monthly_D1_0015 | D. Electron Tests!E16 | electron.15mev Y flatness |
| QA_Monthly_D1_0016 | D. Electron Tests!F16 | electron.15mev Y symmetry |
| QA_Monthly_D1_0017 | D. Electron Tests!F27 | electron.6mev combined recorded outcome |
| QA_Monthly_D1_0018 | D. Electron Tests!F28 | electron.9mev combined recorded outcome |
| QA_Monthly_D1_0019 | D. Electron Tests!F29 | electron.12mev combined recorded outcome |
| QA_Monthly_D1_0020 | D. Electron Tests!F30 | electron.15mev combined recorded outcome |
| QA_Monthly_E_0001 | E. Output (BaselineCompare)!G31 | photon.6mv normalized output |
| QA_Monthly_E_0002 | E. Output (BaselineCompare)!H31 | photon.6mv recorded outcome |
| QA_Monthly_E_0003 | E. Output (BaselineCompare)!G32 | photon.6mv_fff normalized output |
| QA_Monthly_E_0004 | E. Output (BaselineCompare)!H32 | photon.6mv_fff recorded outcome |
| QA_Monthly_E_0005 | E. Output (BaselineCompare)!G33 | photon.10mv normalized output |
| QA_Monthly_E_0006 | E. Output (BaselineCompare)!H33 | photon.10mv recorded outcome |
| QA_Monthly_E_0007 | E. Output (BaselineCompare)!G34 | photon.10mv_fff normalized output |
| QA_Monthly_E_0008 | E. Output (BaselineCompare)!H34 | photon.10mv_fff recorded outcome |
| QA_Monthly_F_Electron_0001 | F. Energy (scanning and markus)!G29 | electron.6mev PDD shift |
| QA_Monthly_F_Electron_0002 | F. Energy (scanning and markus)!H29 | electron.6mev recorded outcome |
| QA_Monthly_F_Electron_0003 | F. Energy (scanning and markus)!G31 | electron.9mev PDD shift |
| QA_Monthly_F_Electron_0004 | F. Energy (scanning and markus)!H31 | electron.9mev recorded outcome |
| QA_Monthly_F_Electron_0005 | F. Energy (scanning and markus)!G33 | electron.12mev PDD shift |
| QA_Monthly_F_Electron_0006 | F. Energy (scanning and markus)!H33 | electron.12mev recorded outcome |
| QA_Monthly_F_Electron_0007 | F. Energy (scanning and markus)!G35 | electron.15mev PDD shift |
| QA_Monthly_F_Electron_0008 | F. Energy (scanning and markus)!H35 | electron.15mev recorded outcome |
| QA_Monthly_F1_Label | F. Energy (scanning and markus)!A15 | F.1 Photon Energy Check |
| QA_Monthly_F2_Label | F. Energy (scanning and markus)!A26 | F.2 Electron Energy Check |
| QA_Monthly_G_0001 | G. EDW!I22 | photon.6mv measured/standard factor |
| QA_Monthly_G_0002 | G. EDW!J22 | photon.6mv recorded outcome |
| QA_Monthly_G_0003 | G. EDW!I23 | photon.10mv measured/standard factor |
| QA_Monthly_G_0004 | G. EDW!J23 | photon.10mv recorded outcome |
| QA_Monthly_I_0001 | I. ISOCal!B14 | Result — recorded outcome |
| QA_Monthly_I_META_0001 | I. ISOCal!B5 | Measurement date |
| QA_Monthly_I_META_0002 | I. ISOCal!B6 | Recorded physicist |
| QA_Monthly_J1_0001 | J. Image QA!C8 | J1: KV Imaging — recorded outcome |
| QA_Monthly_J2_0001 | J. Image QA!C10 | J2: MV Imaging — recorded outcome |
| QA_Monthly_J2_Label | J. Image QA!A10 | J2: MV Imaging |
| QA_Monthly_K_0001 | K. Daily QA Review!A6 | Result — recorded outcome |
| QA_Monthly_L_0001 | L. VisionRT!B13 | Result (mm): |
| QA_Monthly_L_Label | L. VisionRT!A2 | Part L: Vision RT |
| QA_Monthly_L_META_0001 | L. VisionRT!B5 | Measurement date |
| QA_Monthly_L_META_0002 | L. VisionRT!B6 | Recorded physicist |

## User confirmation and corrected example
The user confirmed the January ODI readings are cm; mm headings are outdated. QA outcome Yes means Pass, No means Fail. This applies to outcomes, not calibration-due indicators or other Yes/No flags.

A separate corrected copy is at output/corrections/2026_01/QA_2026_01_Corrected.xlsx: two ODI headings corrected, 130 outcome/legend cells updated (including formula output labels in currently blank/N/A cells), and 12 matching conditional-format label checks updated so outcome colors continue to work. Numeric measurements, formula thresholds and unrelated native package parts were preserved. Calibration-due flags were preserved. The source file and application importer were not changed.

ODI formulas still contain their historical numeric threshold 2. Changing that to 0.2 cm is a separate tolerance correction; no such recalculation/correction was performed here.

Automatic import normalization is now implemented separately from hierarchical matching. For all 11 January–November pending uploads, originals remain immutable and effective previews include the authorized label corrections; January proposes 141/234 names after cm label correction. The remaining structural matching limitations described above are not repaired by label normalization.

Follow-up: November mechanical outcome matching was fixed using guarded formula links, recovering 18 outcomes and reaching 69/69 mechanical fields. This does not implement the broader table-hierarchy proposals above. See docs/HISTORICAL_IMPORT.md for current limits and evidence.

The subsequent energy-table content matcher implements the table-role/energy/quantity/setup approach for the provided D/E/F/G layouts. November verification now reaches D 36/36, E 19/19, F 20/20 and G 7/7; overall 221/234. See docs/HISTORICAL_IMPORT.md for measured evidence and remaining limits.
