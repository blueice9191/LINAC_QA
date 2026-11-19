# Current source tolerance/setup review

Updated November 19, 2026 against the user-corrected `outputs/01a1eaec-87d7-7953-a5f3-b58413208a05/Purple_Monthly_Updated2_Named.xlsx`, now the monthly golden. This records source decisions, not clinical validation. The platform has not repaired formulas.

- B2 ODI and B4.1 symmetric field widths use cm. C4 tracks ratios; photon energy tracks monthly PDD ratios. These selection/unit questions are resolved.
- User corrected laser and D1 checks with ABS. Representative B12 and F31 formulas were inspected. Photon flatness heading now says ±1% from baseline, addressing the earlier heading mismatch.
- **Remaining ODI discrepancy:** G15 heading says ±0.2 cm, but D19 still checks `ABS(D18-D17)<=2`. Correcting the heading alone does not change this outcome formula. Preserve the workbook-recorded outcome; do not claim its rule is independently verified.
- User identifies setup notes as outdated. Exclude those notes from trend/report content. They do not add tracking targets or block Templates file organization. Later comparisons still require compatible metric/unit definitions.
- C4’s raw C53 is unselected; its selected E53 ratio is populated and F53 remains a recorded Yes. Photon PDD outcomes still use baseline comparison; keep outcomes separate from the ratio series.

Keep source-recorded outcomes distinct from independently computed checks. Do not invent tolerance bands or convert blank/error values into PASS. All 193 stable names and section date/person links remain as specified in the catalog.
