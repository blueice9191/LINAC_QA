# What “source tolerances/setup” means

November 19, 2026. This explanation concerns the supplied Update2 workbook’s existing formulas and labels. It does not question the purple selections or establish a clinical failure. No formulas were changed in the named deliverable.

## Decisions already resolved
- B2 ODI numeric values use **cm**, confirmed by the user and corrected in Update2’s labels.
- B4.1 symmetric field widths use **cm**, confirmed by the user.
- C4 tracks **dose-rate ratios**, not raw readings. The previously blank C53 is no longer a tracked field; Update2 has a populated E53 ratio. Its F53 outcome is still a literal Yes, retained as recorded.
- Photon energy tracks **monthly PDD ratios**, not baseline differences. Excel stores these ratios as fractions and formats them as percentages; for example 0.662 displays as 66.2%. Absence of x100 alone was not evidence of a formula defect; the earlier concern did not account for this formatting. Your new selection changes the tracked metric from difference to monthly ratio. Source status H still uses baseline-difference logic; it remains a separate recorded outcome.

## Tolerance means the rule used to decide Yes/No
A heading and an Excel formula can specify different rules. Reading a saved Yes is not evidence that the intended rule was applied.

| Test | Written rule / source cells | Existing formula behavior | Review needed |
|---|---|---|---|
| B2 ODI | G15 says ±2 mm; A17/A18 now say distance is cm | D19 checks ABS(D18-D17)<=2, so it permits 2 cm (20 mm) | If the written ±2 mm limit is intended, its numerical equivalent in cm is 0.2. Confirm the intended rule before any correction. |
| B1 laser (R2) | A8 says ±2 mm | B12:E12 compare signed variation <=2; e.g. -5 would satisfy that comparison | Confirm whether variations are signed or always magnitudes, and whether an absolute-value comparison is intended. |
| C2 photon flatness/symmetry (R1) | A10 says flatness ±3%, symmetry ±1% | F29-style formula checks ABS(difference)<=1 for all four flatness/symmetry differences | Confirm whether flatness uses 3 or 1 and whether any beam-specific exceptions apply. |
| D1 electron flatness/symmetry (R3) | A10 includes symmetry ±1% from baseline | F31 compares all four signed differences <=1, without ABS; a large negative value can still satisfy it | Confirm the intended signed/absolute rule for each metric. |

These are concrete formula/label questions, not proposed new tolerances. Until resolved, the platform should preserve the workbook-recorded outcome and avoid presenting newly invented pass/fail logic or authoritative tolerance bands.

## Setup means what was measured and how
A trend is meaningful only when its context is understood. D1’s current depth B13 is 1.4 cm, while the corresponding baseline depth F22 is 2.12 cm. Source setup text A9 mentions MapCheck, while B28 says the baseline was updated using IC Profiler; the photon sheet has a similar note.

Those differences may be intentional, may refer to different definitions/normalizations, or may be old notes. They are not proof of an incorrect measurement. Please confirm the intended method/conditions before we interpret a change between months as machine drift. The catalog can retain method/baseline context and mark changes or separate incompatible series.

Unmarked setup/baseline cells can be read for validation context, but are not silently added to the user’s tracked fields. No source instruction is executed as an agent instruction, and no repair is applied without explicit approval.
