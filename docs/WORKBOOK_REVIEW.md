# Workbook mapping and unresolved rules

November 17, 2026. Read-only inspection; original files remain unchanged. This register records source behavior, not endorsed clinical rules.

## Monthly mapping
| Source worksheet | Prototype role |
|---|---|
| Coversheet, Checklist | Session overview and page navigation |
| A. Safety Tests | Implemented manual safety results |
| B. Mechanical Tests | Planned detailed page; review signed comparisons |
| C. Photon Tests | Planned detailed page; review tolerance mismatch |
| D. Electron Tests | Planned detailed page; review signed comparisons |
| E. Output (BaselineCompare) | Implemented explicit baseline-comparison calculation |
| F. Energy (scanning and markus) | Selected scanning workflow candidate; exact ranges need agreement |
| G. EDW | Planned detailed page |
| H. DMLC | Planned manual analysis-result entry and thresholds; no automated image analysis |
| I. ISOCal | Planned manual result |
| J. Image QA | Planned manual kV/MV/CBCT results |
| K. Daily QA Review | Planned manual review result |
| L. VisionRT | Empty; no fields inferred |
| Key | Reference lookup/configuration data |
| E. Output (scanning chamber), E. Output | Legacy alternative methods, excluded from first implementation |
| F. Energy, F. Energy (Markus for e) | Legacy alternatives; reference only |

All 21 annual worksheets are mapped to individually named planned pages. Cover/equipment/procedures may later share configuration/overview components; no annual calculation is implemented yet. Full page names are retained in the annual session navigation.

## Issues requiring user resolution
| ID | Source | Finding / decision needed |
|---|---|---|
| R1 | Monthly C. Photon Tests A10, F27:F30 | Written flatness tolerance is ±3%; formulas compare all four differences against 1. Confirm intended thresholds for each metric. |
| R2 | Monthly B. Mechanical Tests B12:E12 | Formula compares signed variation to 2; heading says ±2 mm. Confirm whether absolute variation is required. |
| R3 | Monthly D. Electron Tests F31:F36 | Formula compares signed differences to 1, allowing large negative deviations. Confirm intended rule. |
| R4 | Monthly F. Energy (scanning and markus) C114; F. Energy C114; F. Energy (Markus for e) C120 | References an external workbook's Output worksheet. Identify replacement input/dependency or confirm exclusion. |
| R5 | Monthly E. Output (BaselineCompare) E43:H44; E. Output (scanning chamber) E30:H31; energy variants | Saved division errors occur in unused/decommissioned or missing-input areas. New forms distinguish missing inputs from zero and exclude decommissioned energies according to the session snapshot. Do not reproduce saved errors as results. |
| R6 | Annual defined names a, aaa, abc, ar, b, bb, cee, d, diam, e, Enom, f, g, h | Names contain #REF!. Determine whether any translated calculations need them; do not infer replacements. |
| R7 | Annual Electron PDDs G21; Photon OF I16 and other threshold formulas | Strict versus inclusive boundaries vary. Preserve approved rule per test; no global normalization. |
| R8 | Manual PASS values across both workbooks | Example PASS values are historical data, not defaults for new sessions. New results start unmeasured. |
| R9 | Annual Monthly Baseline and Photon/Electron TG-51 | Define whether and how annual output can be promoted to future monthly baseline versions. No automatic update. |

## Implemented output calculation provenance
`qa/calculations.py` implements monthly `E. Output (BaselineCompare)` D20:D29 and E33:H44: mean of present readings, temperature/pressure correction in mmHg, corrected monthly / corrected baseline × TG-51 output ratio, and inclusive ±0.02 around 1. Inputs are preserved as decimal text in session entries and converted to Decimal for server calculation. Display rounding does not control pass/fail. Sample temperatures/reference readings are clearly labeled example data. New sessions do not inherit source monthly measurements or PASS results.

Instrument coefficients are captured with provenance but are not additionally multiplied into this particular calculation: the selected source method does not do so. Other methods must define their own coefficient requirements explicitly.

## Update2 review, November 19, 2026
The original mapping above remains historical. User confirmed B2/B4.1 numeric units as cm and changed selections to C4 dose-rate ratios and photon monthly PDD ratios. See SOURCE_TOLERANCE_SETUP_REVIEW.md for current coordinates and explanations of R1/R2/R3. Additional question R10: Update2 ODI labels are cm, but D19-style formulas allow ABS(distance difference)<=2 while G15 says ±2 mm (equivalent to 0.2 cm if that written limit is intended). No source repair is authorized or applied.
