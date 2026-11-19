# Tasks and current status

Updated November 18, 2026. Workbook-centered direction agreed; revised pilot documents prepared for review. No application transition or source workbook changes made.

## Current priority
- [x] Agree on Excel as the measurement/calculation workspace, platform as organizer, SharePoint target storage and desktop Excel primary editing.
- [x] Select existing monthly workbook as pilot source: `TrueBeam_SN5717_Monthly_After2026Annual.xlsx`.
- [x] Revise six project documents; preserve current prototype during evaluation.
- [ ] Review/approve revised PRD.md, ARCHITECTURE.md and PLAN.md, including proposed per-linac masters and local return/import workflow.
- [ ] Read-only pilot inventory: validate source hash, Excel compatibility, external dependencies/errors and candidate result fields. Prior mapping is evidence, not current certification.
- [ ] Agree stable test IDs, initial extraction mapping/export-table fields and recalculation verification cases.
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
