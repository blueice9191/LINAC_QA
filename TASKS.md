# Tasks and current status

Updated November 19, 2026. Revised workbook-centered documents approved. Monthly assessment/native Excel verification and extraction design completed; no application transition or source workbook changes made.

## Current priority
- [x] November 19 Update2: 193 selected fields renamed by section on a separate copy; B2/B4.1 cm and C4/PDD ratio selections applied; four added laser outcomes included. All 193 names and all 19 date/person link pairs validated; native structural-move checks and package preservation passed. Catalog, convention guide, v1/v2 crosswalk and source-rule explanation updated.
- [x] User-authorized removal of Mapping review and Instruments: routes/navigation and obsolete selection code removed; 6 instruments / 6 calibrations archived exactly in immutable audit history; two inventory tables and obsolete permission/content-type rows removed. Existing QA/entry/lock payloads and audit rows verified unchanged. 32 regression tests plus final retirement checks passed; browser checks and pre/post backup restores verified.
- [x] Prepare visible D1 electron flatness/symmetry grouping draft: 16 selected percentage metrics and 4 per-energy recorded outcomes; validate all 20 against actual Excel names, keep two shared context fields separate, flag R3/setup differences. See docs/D1_GROUPING_DRAFT.md.
- [x] User approved D1 grouping and requested the same grouping pattern for the remaining selected fields.
- [x] Prepare the complete monthly catalog draft: all 189 existing names assigned exactly once, 174 result fields / 19 groups and 15 shared metadata fields. Verify actual bindings and unchanged source hashes. See docs/MONTHLY_TEST_CATALOG_DRAFT.md.
- [ ] Review the remaining 18 draft groupings and unresolved units before implementing trial import/trends; D1 alone is grouping-approved.
- [x] Received Purple_Monthly_Updated.xlsx with the additional energy. Explicit purple selection supersedes previous inferred fields: 213 positions / 189 merged-aware fields across seven worksheets.
- [x] Added 189 workbook-scoped names on a separate delivered copy. Native Excel resolved all names; row/column insertion, cut/move, save/reopen and broken-reference-on-delete checks passed on a disposable copy. Every package part except workbook defined-name XML is byte-identical. See docs/PURPLE_TRACKING_NAMES.md.
- [ ] Implement extraction/discovery using v2 section names and docs/PURPLE_MONTHLY_SELECTION.json; validate new field metadata, broken/duplicate names, ratio versus retired metric histories and report_context links before publishing. Update2 no longer tracks raw C53; its selected E53 ratio is populated.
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
- [ ] Demonstrate traceable trends across two labeled trial periods; reject/flag invalid values and incompatible mappings.
- [ ] Review pilot findings and approve organizer transition.
- [ ] Implement workbook lifecycle UI and services one verified slice at a time.
- [x] Retired Instruments and Mapping review immediately at user request; other legacy web-entry replacement remains a separate transition task.
- [ ] Extend validated extraction to annual workbook.
- [ ] Verify SharePoint integration, exact versions, permissions, save detection and concurrency.
- [ ] Implement accepted-file protection, review/correction and combined file/database backup/restore.
- [ ] Define and approve DICOM/pylinac scope; implement a validated image-analysis slice.

## Existing checkpoints retained
The Django/PostgreSQL prototype includes local authentication, Linac & User directory with administrator-approved assignment requests, versioned baselines and instruments, monthly overview/safety/output entry, preliminary reports, audit history and lock/correction services. Full clinical QA coverage/locking is incomplete. Prior full suite: 38 tests passed; the latest factor correction also passed 10 targeted instrument tests. No new application tests are claimed for this documentation-only revision.

Instruments currently support N_D,W_60 (cGy/nC), r_cav (cm, including zero), electrometer ranges, per-worksheet selections and calibration warnings. Those screens remain active pending transition. Source workbooks, calibration history, prior QA and Git checkpoints are preserved.

## Superseded roadmap
Full monthly/annual worksheet-to-web-form translation is suspended. Do not continue that backlog or add competing web instrument configuration. Source formula discrepancies still require review where they affect extraction or result interpretation; see [docs/WORKBOOK_REVIEW.md](docs/WORKBOOK_REVIEW.md). That document's old page mapping describes the prior prototype.

## Decisions remaining
Confirm per-linac versus site-wide masters; extraction contract and freshness evidence; actual SharePoint library/authentication; failed/not-applicable completion and locking rules; optional verified second sign-off; backup retention; annual-baseline promotion; DICOM intake/tests.

Requirements: [PRD.md](PRD.md). Design: [ARCHITECTURE.md](ARCHITECTURE.md). Acceptance: [PLAN.md](PLAN.md).
