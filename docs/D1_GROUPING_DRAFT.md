# D1 grouping draft

Updated November 19, 2026 with section-based v2 names and explicit report-context links. Originally prepared November 18 at the user’s request. **Grouping approved by the user November 18, 2026.** This does not approve source tolerance logic or implement an importer/trend dashboard. The new named workbook uses the user-requested section-based names; no source values or formulas were changed.

## Proposed presentation
**Monthly QA → D. Electron Tests → D1. Electron flatness and symmetry → energy → measurement.**

Show four energy rows together. Each row contains X flatness (%), X symmetry (%), Y flatness (%) and Y symmetry (%), plus its workbook-recorded outcome. Keep that outcome separate from the numeric trends; it is a combined per-energy result, not a status assigned independently to each metric. No overall D1 PASS is inferred.

For historical review, propose four metric charts: X flatness, X symmetry, Y flatness and Y symmetry. Each chart may show the four selected energies as separately labeled series for the same linac and compatible method. Alternatively select one energy to view its four metrics. Do not average energies or mix this group with monthly normalized output ratios. The charts are a proposal; no two-month trend has been generated.

| Energy | X flatness | X symmetry | Y flatness | Y symmetry | Recorded outcome |
|---|---|---|---|---|---|
| 6 MeV | QA_Monthly_D1_0001 (C13) | QA_Monthly_D1_0002 (D13) | QA_Monthly_D1_0003 (E13) | QA_Monthly_D1_0004 (F13) | QA_Monthly_D1_0017 (F31) |
| 9 MeV | QA_Monthly_D1_0005 (C14) | QA_Monthly_D1_0006 (D14) | QA_Monthly_D1_0007 (E14) | QA_Monthly_D1_0008 (F14) | QA_Monthly_D1_0018 (F32) |
| 12 MeV | QA_Monthly_D1_0009 (C15) | QA_Monthly_D1_0010 (D15) | QA_Monthly_D1_0011 (E15) | QA_Monthly_D1_0012 (F15) | QA_Monthly_D1_0019 (F33) |
| 15 MeV | QA_Monthly_D1_0013 (C16) | QA_Monthly_D1_0014 (D16) | QA_Monthly_D1_0015 (E16) | QA_Monthly_D1_0016 (F16) | QA_Monthly_D1_0020 (F34) |

**20 D1 result fields:** 16 numeric measurements and 4 recorded outcomes. Two already-selected fields are shared worksheet context rather than D1-only results: measurement date (`QA_Monthly_D_META_0001`, B3) and recorded physicist (`QA_Monthly_D_META_0002`, B4). Names were migrated to section scheme v2 at the user’s request on November 19, 2026; future additions must not renumber them. Original addresses are provenance only; future imports resolve names.

## Explicit boundaries
- 6, 9, 12 and 15 MeV are the purple-selected D1 energies. The unmarked 18 and 20 MeV rows are explicitly decommissioned in this source. Do not add their apparently populated formula outcomes to this group.
- Depths, baseline metrics and differences are not purple. They may be read as validation context, but this draft does not register them as tracked measurements or additional series.
- D2 backup-monitor fields on the same worksheet are a different group and are excluded from D1. The machine field B5 is unmarked; use the assigned platform linac and read the source label only to validate identity.
- Values are already percentages in the source (for example, 2.1 is displayed as 2.1%, not as 210%). Percentage metrics and normalized output ratios use different units.

## Decisions / warnings
1. **Tolerance discrepancy R3 remains unresolved.** Source F31 compares each signed difference with <=1; it does not apply an absolute-value check despite the written symmetry ±1% wording. Preserve the source outcome as recorded. No repaired formula, recalculated clinical judgment or new tolerance band is proposed.
2. **Measurement context differs.** Current-depth cells B13:B16 differ from baseline-depth cells F22:F25. Setup text mentions MapCheck, while B28 notes an IC Profiler baseline update. Preserve and flag this context before treating periods as comparable; this draft does not determine whether the configurations are clinically equivalent.
3. **Grouping approved.** The user confirmed four measurements plus one outcome per energy. Trial import/trend implementation remains pending. Source outcome labels and unresolved errors/missing data remain explicit.

## Validation performed
- Resolved all 20 draft result members against the actual defined names in the delivered named workbook; checked group uniqueness and the user’s purple-selection registry.
- Confirmed metric labels/units in C12:F12, energy labels in A13:A16, outcome rows F31:F34, and decommissioned labels in G17:G18.
- Excluded all D2 members and unmarked baseline/difference values from tracking. Verified source and named-copy hashes remain unchanged. No new recalculation or application changes were performed.

Machine-readable draft: [D1_GROUPING_DRAFT.json](D1_GROUPING_DRAFT.json). Registry: [PURPLE_TRACKING_NAMES.md](PURPLE_TRACKING_NAMES.md). Source issues: [WORKBOOK_REVIEW.md](WORKBOOK_REVIEW.md).

Reporting links: D1 uses QA_Monthly_D_META_0001 (measurement date) and QA_Monthly_D_META_0002 (recorded physicist). Source tolerance/setup issues are explained in SOURCE_TOLERANCE_SETUP_REVIEW.md.
