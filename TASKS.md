# Tasks and current status

Updated November 18, 2026. Revised workbook-centered documents approved. Monthly assessment/native Excel verification and extraction design completed; no application transition or source workbook changes made.

## Current priority
- [x] Administrator-only Mapping review page: Safety/output source preview with clickable cell highlighting, explicit proposal status and no mutation endpoint. All 43 tests passed (including 5 new focused tests); browser interaction and desktop/tablet/mobile inspection passed; source hash unchanged.
- [ ] Review Safety Tests with the user: decide four outcome statuses, comments and identity/date context before accepting the mapping or moving to Mechanical Tests.
- [x] Agree on Excel as the measurement/calculation workspace, platform as organizer, SharePoint target storage and desktop Excel primary editing.
- [x] Select existing monthly workbook as pilot source: `TrueBeam_SN5717_Monthly_After2026Annual.xlsx`.
- [x] Revise six project documents; preserve current prototype during evaluation.
- [x] Revised PRD.md, ARCHITECTURE.md and PLAN.md approved November 18, 2026.
- [x] Read-only monthly inventory and native Excel verification on isolated copy; eight output results/statuses matched, hashes unchanged. External links/errors documented in docs/MONTHLY_PILOT_ASSESSMENT.md.
- [x] Initial eight-result extraction design documented in docs/MONTHLY_OUTPUT_MAPPING.json; user confirmed normalized-ratio units. Future export-table implementation and save/reimport tests remain pending.
- [x] Inventory baseline-comparison output items and index all 19 worksheet cells/test families; see docs/MONTHLY_ITEM_INVENTORY.md. Embedded-picture detail and legacy methods are explicitly separate.
- [ ] Continue detailed field/box review in tab order (Coversheet/Checklist then Safety, Mechanical, Photon, Electron and remaining sections); assign verified per-item IDs/units and distinguish numeric trends, recorded statuses and supporting data.
- [ ] Create isolated master/QA copies after approval; open, recalculate and save in desktop Excel; verify extracted results against visible Excel values.
- [ ] Demonstrate traceable trends across two labeled trial periods; reject/flag invalid values and incompatible mappings.
- [ ] Review pilot findings and approve organizer transition.
- [ ] Implement workbook lifecycle UI and services one verified slice at a time.
- [ ] Retire Instruments page and superseded web-entry screens after transition approval; preserve historical data and access.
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
