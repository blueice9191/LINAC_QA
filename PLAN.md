# Phased roadmap

Status: All four approved monthly workbook/import/trend tasks implemented and verified November 19, 2026. Annual extraction, clinical locking, SharePoint and DICOM remain separate scope.

| Phase | Deliverable | Acceptance criteria |
|---|---|---|
| 0. Revised agreement | Six concise documents and monthly pilot scope | Excel/storage responsibilities and proposed master organization reviewed; pilot mapping, freshness checks and file-return steps agreed |
| 1. Read-only feasibility | Monthly workbook inventory and extraction contract | Original hash unchanged; Excel features, external links/errors and candidate fields identified; stable IDs/export-table proposal reviewed |
| 2. Local monthly pilot | Isolated master and QA copies, explicit return/import | Source remains unchanged; desktop Excel opens/recalculates/saves; agreed extracted values match Excel; invalid/missing results are explicit; no production records affected |
| 3. Trial trends and lineage | Two labeled trial periods and revision-bound result view | Synthetic values labeled; comparable IDs/units/methods; previous bytes/results unchanged after master edit; errors excluded visibly |
| 4. Transition decision | User acceptance and migration plan | Pilot limitations reviewed; historical records preserved; explicit approval before replacing other legacy web-entry screens; Instruments/Mapping review retirement was separately authorized |
| 5. Organizer integration | File lifecycle UI, monthly then annual support | Assigned-machine access enforced; master publishing/copying/import conflicts audited; repeatable tests and file+database restoration verified |
| 6. SharePoint pilot | Verified library integration and Open in Excel workflow | Authentication and access tested; correct item/version retrieved; concurrent/stale updates handled; recalculation/save detection and protected accepted copies demonstrated |
| 7. Review and operation | Lock/correction and retained accepted artifacts | Exact accepted file/results cannot be overwritten by ordinary edits; prior accepted revisions survive corrections; backup/restore and failed/not-applicable rules accepted |
| Later. Image analysis | Approved DICOM/pylinac slice | Supported tests, input provenance, package versions, expected results and review criteria agreed and verified |

## Monthly trial
Source: `TrueBeam_SN5717_Monthly_After2026Annual.xlsx`. Start with agreed baseline-comparison output results; sample completed cells are source examples, not new clinical results. Preserve all original tabs, formulas and formatting. A proposed export table is added only to an approved pilot copy, never the source. No fabricated clinical tolerances, formula repairs or automatic clearing of unknown input cells.

The user completes an Excel recalculate/save step when required. The agent may prepare read-only inspection and copies within the approved phase; it must report inability to verify Excel results rather than claiming recalculation from cached values. Two QA copies use clearly labeled trial values and periods. Mapping acceptance precedes automated trends.

## Verification
Check source/copy hashes, lineage, unrelated-file isolation, validated result equality and missing/error behavior. Include permission and stale-submission tests when building services. Inspect browser workflows when UI changes. Verify accepted-artifact retention and restoration before enabling locks. Record limitations; automated tests do not establish clinical validation.

Proceed one testable task at a time. Update [TASKS.md](TASKS.md), relevant owning documentation and [CHANGELOG.md](CHANGELOG.md), then create a Git checkpoint. Existing prototype behavior stays intact throughout evaluation.

Pilot evidence and agreed normalized-ratio mapping: [docs/MONTHLY_PILOT_ASSESSMENT.md](docs/MONTHLY_PILOT_ASSESSMENT.md). Native Excel verification covers the selected eight output results; save/reimport and trends remain unverified.

Item coverage: start with the complete output item inventory, then review the remaining tabs in source order. Use [docs/MONTHLY_ITEM_INVENTORY.md](docs/MONTHLY_ITEM_INVENTORY.md) to distinguish indexed, inventoried and verified items; picture-based evidence requires separate reviewed data.

User-authorized review helper acceptance: admin-only access, source/field highlighting, explicit draft status, safety/output worksheet navigation, graceful missing/changed-source handling, no write operations, and desktop/mobile browser verification. This helper was later retired at user request; purple selections and the catalog supersede its proposed fields.

Completed naming slice: rescan the revised purple source, bind 189 merged-aware fields on a separate copy, preserve every unrelated XLSX package part, resolve every name in native Excel, and verify row/column insertion, cut/move, save/reopen and deletion on a disposable copy. Next acceptance: import by these stable names, flag broken/missing identities and semantic mismatches, preserve blanks, and validate comparison units before trends. New energy additions receive new names; do not regenerate existing identities.

Grouping pilot: user requested a visible D1 electron flatness/symmetry catalog draft. Review docs/D1_GROUPING_DRAFT.md before importing/trending. Acceptance: 16 selected percentage metrics plus four per-energy recorded outcomes, stable names unchanged, no extra unmarked tracked fields, compatible energy/method/unit series, and explicit source-tolerance/setup warnings.

D1 grouping approved; full selected-field grouping draft is now in docs/MONTHLY_TEST_CATALOG_DRAFT.md. Review the remaining 18 groups and unit issues before applying them in import/trend UI. Coverage acceptance: current Update2 coverage of 193 identities, split into 178 grouped result members and 15 shared context fields; no added unmarked metrics or inferred group PASS.

User-authorized cleanup slice: retire Mapping review and Instruments now. Acceptance: removed navigation/direct routes, no live selection dependency, full instrument/calibration archive in immutable audit history, two obsolete tables absent, existing QA/locked payloads unchanged, site/user flows still work, fresh migrations/tests and backup/restore pass. Catalog review remains pending and is not inferred from cleanup approval.

Update2 acceptance: exactly the revised purple selections receive unique per-section names on a separate copy, every group resolves a selected date and physicist through report_context, old-to-new identities and changed metrics are explicit, unit decisions are reflected without formula repairs, all bindings resolve in native Excel, structural-move tests pass and source/package preservation is verified. Live name-discovery/report implementation remains pending.

Templates slice acceptance: top golden files + lower site/linac/template workspace, regular-user site/machine isolation on lists/direct requests/downloads/mutations, administrator golden management, exact-byte inheritance/duplication, version-preserving replacement and confirmed soft delete, stale-form conflicts, safe per-linac folders, initial monthly/annual source copies, browser role/workflow checks and file/database restore verification. This slice is explicitly authorized; implement without waiting for remaining catalog review.

Templates slice completed November 19: 41 tests passed, role-based browser workflows and desktop/mobile layouts verified, and backup restored 24 tables plus seven retained workbook revisions with matching hashes. Continue with the separately listed QA-copy/import pilot; template management does not imply trend extraction or SharePoint synchronization is complete.

## Next slice: monthly QA workbooks and trend reports
Month tags, repeat runs and inclusive month filtering were agreed November 19. User explicitly approved the concrete PRD/ARCHITECTURE/PLAN and completion/revision/report-snapshot rule. Implement the tasks below in order, with verification and checkpoints.

| Task | Deliverable | Acceptance |
|---|---|---|
| 1 | Monthly run creation from a linac master; period, date/label, download/upload/history | Two November runs coexist; exact source hash/lineage; master edits leave runs unchanged; site/linac permissions on all routes; primary editor/stale-save rules; retained files restored by backup. |
| 2 | Named-field extraction and visible diagnostics | All 193 known names resolved or explicitly flagged; numeric/status/context roles preserved; structural moves supported; blank/zero/error/cache/name/format cases tested; representative saved results verified in Excel. |
| 3 | Explicit completed revisions and monthly trend dataset | March–November includes both November runs regardless of performer or section dates; draft revisions excluded; revisions never double-count runs; new completion preserves earlier report sources; invalid ranges/access rejected. |
| 4 | Grouped printable trend reports | D1 first, then catalog sections; separate repeat observations, compatible numeric plots and status tables; missing/error summary and source links; attribution dates/persons shown without controlling filtering; reproducible source snapshot; desktop/mobile/print checks. |

Implement one task at a time after approval, verify it, update owning documents and create a Git checkpoint. Use labeled synthetic trial values, never fabricated clinical history. Keep legacy QA available. Annual import, SharePoint, clinical locking and DICOM require separate scope.

Monthly task 1 completed: 49 tests passed, two November browser runs and retained upload history verified, and combined backup restored 26 tables/13 workbook files. Proceed to name-based import and diagnostics as task 2; no additional approval is needed within this approved plan.

Monthly task 2 completed: immutable name-based import/diagnostics, 193 saved source values matched native Excel. Task 3 completed: explicit immutable completions and inclusive monthly dataset. Task 4 completed: grouped printable reports, immutable source snapshots, repeat runs, compatible-unit series and visible missing/error evidence; browser checks cover all 19 sections, two trial periods and two November repeats. Full verification and backup counts are recorded in TASKS.md.

November 20 authorized slice: red/purple preparation and workbook-specific sections. Acceptance: source unchanged; existing 193 names preserved; new selected anchors and red labels uniquely named; only marking fills removed; formulas/caches/native objects preserved; editable label/new-field preview and owner-scoped downloads; Custom XML metadata survives Excel save/reopen; prepared workbooks import new fields and per-workbook section labels; linac-specific report choices, legacy fallback and immutable history preserved; focused/regression/browser checks and combined restore pass. Process the supplied updated workbook through the same engine and deliver a separate local copy, without automatically replacing published masters.
