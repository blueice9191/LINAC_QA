# Historical monthly spreadsheet import

Authorized November 27, 2026. [Requirements](../PRD.md), [design](../ARCHITECTURE.md) and [roadmap](../PLAN.md) own the product rules.

## Use
1. Sign in with the regular account assigned to the site **and** linac. Select the linac on QA, then **Import Spreadsheet** beside **Add new Book**.
2. Choose an active monthly linac template when more than one exists. Select up to 12 `.xlsx` files (25 MB each, 100 MB total).
3. Review the output/run date and expand the tracked-field list. Each proposal shows its stable name, template metadata/reference, old reference, saved value, matching evidence and original formula when present. Correct references using `'Sheet name'!$B$5`, or leave uncertain/absent fields blank. Existing names remain unchanged.
4. Check units, energy and historical methods against the actual workbook. An explained date override is required when the output date cannot be read or is changed. Confirm and import.

The output date sets the QA month, numeric year book and `Monthly_YYYY_MM_DD` folder under that book. Repeated dates use `_No2`, `_No3`, etc. Exact previously imported source bytes produce a duplicate warning; repeats remain separate. Existing custom-labeled books are not inferred from their labels: imports reuse/create the numeric year book.

## Integrity and limits
- Matching uses valid stable names first, then unique sheet/section/row/header labels and consistent structural anchors. Different layouts are supported through review, not assumed equivalent. Missing/ambiguous cells are skipped unless the reviewer supplies a valid reference.
- The platform does not prove clinical equivalence, calculate formulas, update external links or infer PASS. Saved formula values may be stale. Copying a template's metadata does not establish that the old test used the same units or method.
- Targeted ZIP/XML editing adds global names and the reviewed template catalog. Except for the user-authorized legacy label corrections below, worksheet XML remains unchanged. Numeric measurements/formula logic, styles, images and native objects are preserved. The user's source file is never overwritten.
- Original uploads, template version/hash, proposed plan, actor and final approved bindings/date reason are retained. A failed filing batch rolls back all its QA records/files/books; its original previews remain available. An unfinished preview is retained until explicitly canceled; it is not a completed QA or trend point.
- Confirmed QA/book deletion includes the retained original and dependent reports through the existing journal. Other records and shared configuration survive. Paired backups include currently pending preview sources as well as completed imports.
- Imported records can enter the existing monthly trends immediately; the usual missing/error/type/identity checks still apply. Annual imports, `.xls`, automatic clinical interpretation and guaranteed recognition of arbitrary layouts are outside this slice.
- Review batches are capped at 18,000 fields to remain within the existing bounded form limit. For large templates, import fewer workbooks together.

## Verification
- Full regression suite: **118 tests passed**. Django system check and migration consistency check passed.
- Ten focused automated tests cover shifted/renamed sheets, absent cells, ambiguous sheet matches, exact native-part preservation, stable-name conflicts, 1904 dates/errors, manual date overrides, original-byte integrity, permissions/CSRF, active-template guards, two-item rollback, repeat folders, report eligibility and immutable-source deletion rules.
- Browser: synthetic assigned user/linac, multi-step upload/review/import into a newly created 2026 book, repeat import warning, 1440px desktop and 390px mobile review with no page overflow. Synthetic QA deleted through the journal; test user/site/linac/templates retired with audit history. Evidence is local under `output/playwright/historical/`.
- Read-only sample: original `TrueBeam_SN5717_Monthly_After2026Annual.xlsx` against the frozen named monthly template produced **138/246** proposed name bindings and output date **2026-11-06**. The remaining 108 were left unresolved. This is matching evidence, not approval of those clinical meanings. Hidden desktop Excel, external-link updates disabled and read-only, resolved all 138 proposed names; disposable workbook bytes remained unchanged. All 99 unrelated original ZIP parts were byte-identical.
- Pre-change paired restore: `20261127T151510Z-5dfecc` (34 tables/59 files). New-schema restore including an actual retained synthetic import source: `20261127T153113Z-6a1e97` (35 tables/63 files); database and managed-file hashes matched. Backups remain local/ignored.

Final post-cleanup paired backup: `20261127T153402Z-11da12` restored 35 tables/61 managed files. Originals and backups remain ignored by Git.

## Photon label aliases — November 27 follow-up
Import anchors normalize case and spaces, and treat X/MV as equivalent photon markers: `6x`, `6MV`, `6 MV`, `6X` → `6x`; `6xFFF`, `6FFF`, `6MV FFF`, `6X FFF` → `6xfff`. Other numeric energies follow the same rule. FFF remains distinct; electrons and bare numbers are not reclassified. Ambiguous duplicate aliases still require review. Source text is unchanged. Existing imported files/reports are not automatically renamed or regenerated; reimport affected source workbooks and review the new proposals when needed.

Imported copies use `QA_YYYY_MM.xlsx`, based on the confirmed QA period (including an explicitly reviewed date override). Repeat runs keep the same filename in separate dated/numbered folders. This applies to future imports; existing working files are not renamed.

## Automatic legacy-label normalization — November 27
All pending and future monthly imports apply the user-approved policy to the working copy before matching: recognized ODI Mechanical Test/Optical Distance Location headings use cm, and identified QA outcomes use Pass/Fail instead of Yes/No. Formula output labels, saved text outcomes and matching conditional-format checks are updated together. Calibration-due indicators and unrelated Yes/No flags remain unchanged. Blank, missing-cache, N/A and error states are preserved; no numeric tolerances or clinical criteria are changed.

The review page lists cell/formula corrections. Reload old open previews: pre-policy submissions are rejected by an effective-plan token. Retained original uploads/plans and saved report snapshots remain immutable. Final import provenance stores both raw and normalized hashes, cell/formula changes and policy version. Normalization is idempotent and does not change stable names.

Deployment found 11 pending January–November previews and zero completed historical imports. All 11 were checked read-only: January–August have 132 corrected cells each and September–November 128 each. Original uploaded hashes remained unchanged. The previews are normalized dynamically; corrected files are written when the user completes import. No live QA imports were completed during verification.

Verification: focused integration tests cover a pre-policy pending preview, stale-token rejection, unchanged original bytes, normalized working-copy completion and immutable provenance. Engine tests cover shared formulas, numeric thresholds, flags, missing/error caches, conditional-format text, native parts and idempotency. Desktop Excel opened a disposable January copy read-only and verified cm headings, Pass output strings, unchanged numeric ODI threshold 2 and calibration-due flags. Browser verified all 11 correction summaries without submitting any live import.

Normalization verification completed: 131 regression tests and 16 final focused tests passed; paired restoration verified 36 tables/76 managed files in 20261128T002647Z-83e7f2 (UTC backup stamp, November 27 local).

## Cancel unfinished previews — November 27
The review page has Cancel import buttons at the top and bottom. Cancel is an explicit CSRF-protected POST that bypasses incomplete review fields and discards only that batch’s unprocessed records/upload copies. Owners may cancel their assigned-linac previews; administrators may perform authorized maintenance. Completed import records, QA files, retained completed sources and reports remain unchanged, including in partially completed batches. Browser Back/closing a tab does not imply cancellation.

Cancellation uses the existing file deletion journal, linac/batch row locks and audit trail. A failed audit or transaction restores files/records. Physical deletion failures are reported as pending, rather than erased. The matching history-purge permission is scoped to the transaction; retained completed history stays protected.

At the user’s request, all 11 current January–November pending previews were canceled through the browser. Verified zero pending rows and zero retained preview upload files afterward. Original spreadsheets on the user’s computer were untouched. Pre-cancellation paired backup: 20261128T003029Z-dda28f (36 tables/76 files, UTC stamp).

Cancellation verification: 133 regression tests passed, including ownership/CSRF/method guards, rollback and completed-source protection. Browser cancellation verified with an incomplete review form. Post-cancellation paired restore verified 36 tables/65 files in 20261128T003233Z-2d8e16 (UTC stamp).

## Mechanical outcome linkage fix — November 27
Yes/No normalization was working, but text-based location matching intentionally ignores result words. Mechanical result rows often have no other row label. A guarded second pass now links an unresolved recorded-outcome formula to already matched numeric measurements within the same identified section, with consistent column/nearby-row placement, matching dependency counts and a unique outcome candidate. Shared formulas are translated structurally with absolute/relative references preserved; no calculation is performed. Missing dependencies, cross-sheet references, multiple candidates and collisions remain unresolved.

Read-only November example against Master_T36: mechanical coverage improved from 51/69 to 69/69 tracked names. All 18 recovered outcome references were checked against expected source cells (B12:E12, D19:F19, D27:G27, C54:F54, C61:E61). Overall coverage improved from 141/234 to 159/234; other structural/missing-field limitations remain. The supplied November workbook and active template hashes were unchanged. An in-memory prepared result retained unrelated/native package parts; no live import was completed.

Outcome-fix verification: 18 focused tests and all 136 regression tests passed. Browser input values for all 18 recovered references verified in the existing preview without submission. Paired restore verified 36 tables/66 files in 20261128T021638Z-6a1119 (UTC stamp).

## Energy-table content matching — November 27
D1/E/F/G failures came from repeated beam labels across different tables, shifted/deleted rows, numeric EDW identifiers and older energy-check heading wording. An energy-table pass now precedes the legacy heuristic and formula-link pass. It matches current/baseline/difference role, method-defining quantity headers, beam family/energy/FFF/depth qualifiers and explicit wedge/collimator identifiers. Columns and row order may change. Numeric measurements are never used as similarity clues. Recognized duplicates or missing quantities remain unresolved instead of falling back to coordinates; existing stable names remain authoritative.

Equivalent photon/electron PDD-table banners can supply F1/F2 label names when literal newer subsection titles are absent; the review explicitly identifies that wording difference. In the supplied November file, these are A16 (Photons setup heading) and A26 (Electrons setup heading). No source text is added or edited by the matcher.

Read-only November verification: D worksheet 36/36 (D1 21/21), E 19/19, F 20/20 and G 7/7. Overall 221/234; 13 unresolved fields remain outside those worksheets (missing/ambiguous context/results and absent source data). All 127 expected references across D/E/F/G and mapped photon fields were independently checked, including nonuniform shifts, correct baseline/current/difference tables and the FFF dose-rate row shift. Both input hashes remained unchanged; in-memory preparation preserved unrelated/native package parts. No live import was submitted.

141 regression tests passed, including five table-focused tests with reordered/moved tables and columns, reversed energy rows, FFF/electron separation, depth decimal distinctions, numeric EDW energy/wedge/angle identities, duplicated tables, missing cells and PDD-shift versus ratio-difference method separation. Browser verified all 82 D/E/F/G input references in an existing preview without submission. Paired restore verified 36 tables/67 files in 20261128T023951Z-b32106 (UTC stamp).

## Copy missing template section labels — November 29
During pending/new monthly import preparation, truly absent section-label text is copied exactly from the selected linac template. A valid existing named blank heading cell is filled in place without changing its name. Otherwise, copied text goes into a visible QA Section Labels tab and the label’s stable name points to its text cell. This avoids shifting existing QA rows or overwriting measurements. The preview lists each copied title and destination.

Existing/semantically matched headings are preserved. Duplicated or formula-derived headings, broken existing names and merged-cell interiors are not silently repaired; missing worksheets/tests are not fabricated. A source label tab with unrelated content is preserved and a unique new tab name is used. Previously inserted text is reused, not duplicated. Original uploads and template files remain unchanged; no clinical result is invented or recalculated.

Targeted ZIP/XML edits add only worksheet registration/relationships/content types and the new tab (or the explicitly empty named heading cell). Deterministic new-part metadata preserves review hashes. Final import provenance includes policy version, copied text, template location and destination; existing review tokens reject stale pre-feature forms. Matcher proposals for unchanged QA worksheets are reused; a filled named heading triggers rematching.

Verification: 147 regression tests and 21 final focused tests passed. Tests cover missing/duplicate/existing headings, existing named blank cells, tab-name collisions, deterministic/idempotent output, original worksheet/native preservation, global-name binding and end-to-end source/provenance retention. The supplied November sample gained QA_Monthly_L_Label → QA Section Labels!B2 with exact text Part L: Vision RT, reaching 222/234 names; the VisionRT measurements remain absent. Original input hashes and all pre-existing worksheet parts were unchanged by label insertion. Desktop Excel opened a disposable prepared copy read-only and resolved the copied title’s name. No live QA import was completed. Paired restore verified 36 tables/67 files in 20261130T030046Z-ca8895 (UTC stamp; November 29 local).

Browser verification confirmed the copied-label summary and QA_Monthly_L_Label binding to QA Section Labels!B2 in an existing preview; no live import submitted. System and migration-consistency checks passed.
