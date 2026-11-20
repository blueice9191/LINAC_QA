# Tasks and current status

Updated November 20, 2026. Monthly workbook/import/trend prototype and marked-template preparation are implemented. Annual/SharePoint/clinical locking remain pending. Original source workbook bytes were preserved.

## Current priority
- [x] November 20: red-label/purple-field preparation, editable label/new-field review with accidental-mark exclusions, workbook-specific catalog and linac-specific report choices implemented. Supplied copy: 27 sections, 219 fields (193 preserved + 26 added); three accidental blanks excluded. Native Excel resolved 246 names, retained catalog after save/reopen, preserved worksheet/object counts; 12 affected sheet previews reviewed. Updated catalog: docs/MONTHLY_MARKED_CATALOG.md.
- [x] Preparation verification: 72 full-suite tests passed; browser upload/review/exclusion/download and native round-trip/re-preparation checks passed. Backup restored 32 tables and 18 retained workbook files. Source file unchanged; existing published golden/master versions were not replaced.
- [x] Agree QA month/year tags, multiple independent runs per month, inclusive month filtering regardless of performer, and no averaging; draft monthly QA/import/report plan.
- [x] User explicitly approved monthly requirements, architecture, plan and completion/revision/report-snapshot rule on November 19.
- [x] Monthly task 1: exact master-to-run copy, period/date/label, download/upload/history, access and backup. 49 tests passed (8 new); browser verified two November runs and returned version history on desktop/mobile. Backup restored 26 tables and 13 workbook revisions. Completion/import/trend UI remains subsequent tasks.
- [x] Monthly task 2: name-based saved-result import and grouped diagnostic preview; all 193 source values matched native Excel on an isolated read-only copy. Stable/missing/conflicting names, cache/error/blank/zero, date/percentage handling and immutable import history tested. Completion/trends follow in tasks 3–4.
- [x] Monthly task 3: immutable explicit completions and inclusive month-filtered dataset. Repeat runs/performers included, draft replacements excluded, completed history preserved, mismatched identity blocked. Four focused dataset tests and browser negative/positive completion checks passed.
- [x] Monthly task 4: section-grouped plots/status tables, inclusive month selection and printable retained-source reports. Browser verified all 19 sections, two tagged periods plus two November repeats; desktop/tablet/mobile and print reviewed.
- [x] Reorder main navigation to Linac & User, Templates, Machines & QA (November 19 request).
- [x] Implement user-authorized Templates workspace with golden monthly/annual files, site/assigned-linac three-column browser, inherit/duplicate/edit/confirmed delete, managed siteName_LinacName storage, retained versions, secure links and server-side permissions. Use user-corrected named monthly workbook; annual source is provided annual workbook, tracking configuration pending.
- [x] November 19 Update2: 193 selected fields renamed by section on a separate copy; B2/B4.1 cm and C4/PDD ratio selections applied; four added laser outcomes included. All 193 names and all 19 date/person link pairs validated; native structural-move checks and package preservation passed. Catalog, convention guide, v1/v2 crosswalk and source-rule explanation updated.
- [x] User-authorized removal of Mapping review and Instruments: routes/navigation and obsolete selection code removed; 6 instruments / 6 calibrations archived exactly in immutable audit history; two inventory tables and obsolete permission/content-type rows removed. Existing QA/entry/lock payloads and audit rows verified unchanged. 32 regression tests plus final retirement checks passed; browser checks and pre/post backup restores verified.
- [x] Prepare visible D1 electron flatness/symmetry grouping draft: 16 selected percentage metrics and 4 per-energy recorded outcomes; validate all 20 against actual Excel names, keep two shared context fields separate, flag R3/setup differences. See docs/D1_GROUPING_DRAFT.md.
- [x] User approved D1 grouping and requested the same grouping pattern for the remaining selected fields.
- [x] Prepare the complete monthly catalog draft: all 189 existing names assigned exactly once, 174 result fields / 19 groups and 15 shared metadata fields. Verify actual bindings and unchanged source hashes. See docs/MONTHLY_TEST_CATALOG_DRAFT.md.
- [ ] Review the remaining 18 draft groupings and provisional units using the new previews/reports; they retain draft labels. D1 alone has explicit grouping approval; no clinical validation is inferred from the working prototype.
- [x] Received Purple_Monthly_Updated.xlsx with the additional energy. Explicit purple selection supersedes previous inferred fields: 213 positions / 189 merged-aware fields across seven worksheets.
- [x] Added 189 workbook-scoped names on a separate delivered copy. Native Excel resolved all names; row/column insertion, cut/move, save/reopen and broken-reference-on-delete checks passed on a disposable copy. Every package part except workbook defined-name XML is byte-identical. See docs/PURPLE_TRACKING_NAMES.md.
- [x] Implement extraction/discovery using v2 section names and docs/PURPLE_MONTHLY_SELECTION.json; validate new field metadata, broken/duplicate names, ratio versus retired metric histories and report_context links before publishing. Update2 no longer tracks raw C53; its selected E53 ratio is populated.
- [x] Superseded Mapping review replacement with user-authorized page retirement. Catalog review continues through the draft documents.
- [x] Administrator-only Mapping review page: Safety/output source preview with clickable cell highlighting, explicit proposal status and no mutation endpoint. All 43 tests passed (including 5 new focused tests); browser interaction and desktop/tablet/mobile inspection passed; source hash unchanged.
- [x] Superseded guessed Safety selections with the user’s explicit purple-marking workflow. Unmarked cells are excluded from tracking; labels/units may be read for context.
- [x] Agree on Excel as the measurement/calculation workspace, platform as organizer, SharePoint target storage and desktop Excel primary editing.
- [x] Select existing monthly workbook as pilot source: `TrueBeam_SN5717_Monthly_After2026Annual.xlsx`.
- [x] Revise six project documents; preserve current prototype during evaluation.
- [x] Revised PRD.md, ARCHITECTURE.md and PLAN.md approved November 18, 2026.
- [x] Read-only monthly inventory and native Excel verification on isolated copy; eight output results/statuses matched, hashes unchanged. External links/errors documented in docs/MONTHLY_PILOT_ASSESSMENT.md.
- [x] Initial eight-result extraction design documented in docs/MONTHLY_OUTPUT_MAPPING.json; user confirmed normalized-ratio units. Future export-table implementation and save/reimport tests remain pending.
- [x] Inventory baseline-comparison output items and index all 19 worksheet cells/test families; see docs/MONTHLY_ITEM_INVENTORY.md. Embedded-picture detail and legacy methods are explicitly separate.
- [ ] Review meaning/units and source formula discrepancies for purple-selected fields only. Do not add unmarked outcomes/comments from the old inventory; retain unmarked context only as needed for validation.
- [ ] Create isolated master/QA copies after approval; open, recalculate and save in desktop Excel; verify extracted results against visible Excel values.
- [x] Demonstrate traceable trends across two labeled synthetic trial periods and November repeats; invalid/missing values remain explicit and incompatible units stay separate.
- [ ] Review pilot findings and approve organizer transition.
- [x] Implement monthly workbook lifecycle UI, named import and reports in separate verified checkpoints; annual extraction remains separate.
- [x] Retired Instruments and Mapping review immediately at user request; other legacy web-entry replacement remains a separate transition task.
- [ ] Extend validated extraction to annual workbook.
- [ ] Verify SharePoint integration, exact versions, permissions, save detection and concurrency.
- [ ] Implement accepted-file protection, review/correction and combined file/database backup/restore.
- [ ] Define and approve DICOM/pylinac scope; implement a validated image-analysis slice.

## Current verification and checkpoints
Templates: 41 automated tests passed, including nine workbook tests; schema check clean. Browser checks covered both roles, inherited copies, edit/upload/version history, shared selection, duplication, confirmed deletion and exact download bytes. Desktop/mobile layouts reviewed. Temporary verification records retired with audit history.

Latest monthly verification: 63 tests passed; all 193 selected source values matched native Excel on an isolated read-only copy. Desktop/tablet/mobile and print reviewed; all 19 sections rendered. Combined backup restored 30 tables and 16 retained workbook revisions with matching hashes. Synthetic trial site/linac/account retired with history intact. Local Edit remains download/edit/upload; annual tracking, clinical locking and SharePoint remain pending.

Legacy QA snapshots and baseline records remain intact. Instruments and Mapping review are retired, not active pages. The user corrected laser/D1 formulas and photon headings; ODI still compares against 2 despite the 0.2 cm heading. Setup notes are excluded from trend/report content.

## Superseded roadmap
Full monthly/annual worksheet-to-web-form translation is suspended. Do not continue that backlog or add competing web instrument configuration. Source formula discrepancies still require review where they affect extraction or result interpretation; see [docs/WORKBOOK_REVIEW.md](docs/WORKBOOK_REVIEW.md). That document's old page mapping describes the prior prototype.

## Decisions remaining
Per-linac masters confirmed. Remaining: extraction contract and freshness evidence; actual SharePoint library/authentication; failed/not-applicable completion and locking rules; optional verified second sign-off; backup retention; annual-baseline promotion; DICOM intake/tests.

Requirements: [PRD.md](PRD.md). Design: [ARCHITECTURE.md](ARCHITECTURE.md). Acceptance: [PLAN.md](PLAN.md).

## Monthly prototype operating limits
- Reports read saved values; Excel save acknowledgement does not independently prove freshness. Catalog metadata defines meaning/units; altered workbook semantics still need review. Unknown new names are candidates, not automatically published metrics.
- Completion selects a revision for trends; it is not clinical PASS or clinical locking. Annual extraction, SharePoint and DICOM are not implemented.
