# Tasks and current status

Status: **Approved November 17, 2026; foundation implementation underway.**

## Discovery and approval — current priority
- [x] Interview user about purpose, users, workflow, scope and deployment.
- [x] Inspect both workbooks read-only for worksheet structure, formulas and dependencies.
- [x] Capture permissions, collaborative entry, baseline versioning, instrument configuration and decommissioning requirements.
- [x] Draft the six requested project documents.
- [ ] Resolve monthly scanning method and map every worksheet to its intended role.
- [ ] Create a focused discrepancy register with source cells, intended rule, and user resolution. Known areas: written versus coded tolerances, signed versus absolute comparisons, saved division errors, external references, broken annual defined names, and manually entered PASS values.
- [ ] Agree on completion/locking rules, shared-session locking permissions, site membership, and annual baseline promotion.
- [ ] Review the proposed stack, local setup, backups, and internal hosting assumptions.
- [x] User explicitly approved PRD.md, ARCHITECTURE.md, and PLAN.md on November 17, 2026, with single primary-editor prototype scope.

## After approval — ordered backlog
- [ ] Establish project structure and repeatable local database/application setup.
- [ ] Implement and verify account management and machine/site access controls.
- [ ] Implement versioned templates, energies, baselines, instruments and auditing.
- [ ] Deliver one verified monthly output slice with save/resume and concurrent-edit checks.
- [ ] Implement remaining monthly pages and reviewed calculations incrementally.
- [ ] Implement annual pages and reviewed dependencies incrementally.
- [ ] Implement review/lock/unlock revision history and printable reporting.
- [ ] Verify backup/restore and complete user acceptance trials.

Break each backlog item into a single testable task before coding. Acceptance criteria belong in [PLAN.md](PLAN.md); requirements belong in [PRD.md](PRD.md). Update this file after every verified task and create a Git checkpoint after approval.

## Verified increment 1
- [x] Local Django/PostgreSQL setup and initial schema.
- [x] Four initial calculation/workflow tests passed on PostgreSQL.
- [ ] User-facing screens and expanded permission tests (next).

## Verified increment 2
- [x] Browser screens for login, machine selection, session creation, overview, safety and monthly output.
- [x] Versioned baseline/energy, instrument/calibration, golden-template and account screens.
- [x] Seven PostgreSQL tests pass; browser login, new session, overview save and all active-energy output entry checked.
- [x] Responsive output inspection: desktop/tablet/phone, zero failures; small-text warning limited to metadata/table headers.
- [ ] Remaining monthly and all annual detailed worksheet fields/calculations.
- [ ] Full QA locking is intentionally gated until required page coverage is complete.
