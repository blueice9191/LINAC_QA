# Tasks and current status

Status: **First interactive increment implemented; full worksheet coverage remains in progress.** Updated November 17, 2026.

## Approved and completed
- [x] Requirements interview, workbook inventory, and six project documents.
- [x] Explicit approval of requirements, architecture and plan on November 17, 2026.
- [x] Latest user clarification: one assigned primary editor, named participants and optional second sign-off.
- [x] Project-local Django/PostgreSQL setup, initial schema, and repeatable start command.
- [x] Login, password changes, administrator creation/reset/deactivation and machine/site assignments.
- [x] Golden-template versions/copying, machine baseline versions, active/decommissioned energies, site instruments and calibration history.
- [x] Monthly/annual session creation, single-editor permissions, baseline/instrument snapshots and stale-tab protection.
- [x] Monthly overview, safety entry, and baseline-comparison output calculations for every active energy.
- [x] Save/resume, task timestamps, persisted calculated results, preliminary printable report and audit history.
- [x] Immutable database history and tested lock/reopen/relock services. Full UI locking stays gated on required page coverage.
- [x] 38 PostgreSQL tests passed, including calculations, directory permissions, assignment approval/rejection, account lifecycle, stale forms, access, snapshots and immutable history.
- [x] Browser login, new session, overview save and active-energy output entry verified. Responsive inspections at desktop/tablet/phone had zero failures; metadata-size and long-report warnings reviewed.
- [x] PostgreSQL backup restored into an isolated disposable database and contents matched across all 23 tables.
- [x] Source mapping and discrepancy register created in docs/WORKBOOK_REVIEW.md.

## Next testable tasks, in order
- [x] Corrected ion-chamber factor to N_D,W_60 (cGy/nC), with the fixed unit box beside the value and no units in the factor label. Preserved prior calibration records; 10 instrument tests and responsive layout checks passed.
- [x] Ion-chamber N_D,W_60 (cGy/nC) and nonnegative r_cav (cm), preserving historical units and unknown radii. Verified 38 tests and responsive form rendering; chamber-specific formulas remain pending review.
- [x] Dedicated Instruments page restricted to approved assigned sites; typed calibration factors/ranges and due dates; audited add/edit/retire; separate worksheet selections and QA-date warnings. Verified 37 tests, browser add/select/retire and preserved history, responsive inspection and backup/restore.
- [x] Grouped site/linac selection in Add/Edit User and Assignments; regular-user changes require administrator approval. Verified pending access isolation, approval/rejection, request replacement/withdrawal, stale resubmission, immutable request history, and browser parent/child selection plus approval flow.
- [x] Linac & User three-column directory, text editing, role-scoped actions, account lifecycle and preserved history (user approved scope November 17, 2026). Verified by 18 total tests, saved browser edits, deletion checks and responsive screenshots.
- [ ] Resolve selected scanning-method ranges and workbook tolerance/formula discrepancies with the user before implementing affected rules.
- [ ] Implement remaining unambiguous manual monthly result pages, one verified page at a time.
- [ ] Implement detailed monthly mechanical/photon/electron/energy/EDW/DMLC forms and reviewed calculations incrementally.
- [ ] Implement annual pages and reviewed cross-page dependencies incrementally.
- [ ] Agree on completion/locking rules for failed and not-applicable tests; enable complete QA locking only after required worksheet coverage and review.
- [ ] Define optional second-sign-off verification if an authenticated second review is required.
- [ ] Agree on annual-to-monthly baseline promotion, backup retention/destination and eventual hosting.
- [ ] Complete user acceptance trials for full monthly/annual QA.

Git checkpoints exist for approved documentation, the database foundation, and the first interactive slice. Each subsequent task must be verified, documented and checkpointed before proceeding. Requirements belong in [PRD.md](PRD.md); acceptance criteria belong in [PLAN.md](PLAN.md).
