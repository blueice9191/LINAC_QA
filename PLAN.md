# Phased roadmap

Status: **Approved November 17, 2026** · November 17, 2026

The user explicitly approved [PRD.md](PRD.md), [ARCHITECTURE.md](ARCHITECTURE.md), and this plan on November 17, 2026. Implementation is authorized. Open formula decisions still require review before their affected calculations are implemented. Execute one testable task at a time after approval, verify it, update documents, and create a Git checkpoint.

| Phase | Deliverable | Acceptance criteria |
|---|---|---|
| 0. Discovery and agreement | Workbook mapping, discrepancy register, approved scope/design/plan | Every worksheet classified as page, configuration, variant, or deferred; selected scanning method identified; consequential open decisions resolved or explicitly deferred; approval recorded. |
| 1. Foundation | Local application/database, authentication, sites, machines, assignments | App restarts with data intact; admin creates/resets accounts; user changes own password; unauthorized machine/site operations fail; no secrets committed. |
| 2. Configuration | Golden templates, machine baselines, energies, instruments/calibrations, auditing | Authorized edits create versions; regular users are restricted to their assigned machines/site; decommission preserves history; new sessions receive new versions while existing sessions retain old configuration. |
| 3. Monthly vertical slice | One agreed output calculation path plus saved session | User enters measurements for configured energies, sees verified calculations and explicit missing-input states, saves/reopens, and the assigned primary editor resumes without stale-tab overwrites. |
| 4. Complete monthly workflow | All agreed monthly pages and selected scanning energy workflow | Source mapping complete; manual image-related results supported; calculation fixtures and exact tolerance boundary tests pass; all active energies are required by agreed completion rules. |
| 5. Annual workflow | All agreed annual pages and cross-page dependencies | Approved photon/electron PDD, TG-51, baseline and other calculation families agree with validation cases; input edits update dependent results; all source worksheets accounted for. |
| 6. Review and reporting | Lock/unlock corrections, printable report | Server rejects edits to locked data; admin unlock requires reason; prior locked revision remains retrievable; relocking preserves full audit history; report prints legibly with configuration and contributor provenance. |
| 7. Local acceptance | End-to-end trials and restore verification | User completes representative monthly and annual runs; permissions/conflict/locking checks pass; database backup restores correctly; user reviews formula discrepancies and accepts results. |
| Later | Internal hosting, enterprise sign-in, DICOM/image analysis, trends/comparisons | Each extension receives separate requirements, architecture review, acceptance cases, and approval before implementation. |

## Current directory increment
The grouped-assignment increment adds the picker to Add/Edit User and the standalone assignment dialog. Acceptance: multi-site selections persist for administrator-created/edited accounts; regular-user edits create requests without changing access; only administrators can approve/reject; approved access works, rejected access does not; stale, superseded, inactive-user and removed-linac requests cannot grant access; selections remain visible after validation errors; archived assignments survive updates. Verify via PostgreSQL tests and a browser approval flow.

Replace User with Linac & User. Acceptance: selecting sites filters linacs; all three action toolbars match the approved role matrix; text edits, role changes, password changes, termination/deletion and assignments persist after reload; forged requests cannot bypass permissions; deletions preserve QA/audit history; stale forms cannot overwrite newer changes; last-admin protection works; desktop shows three columns and narrow screens remain usable. Verify with PostgreSQL integration tests and browser interaction before checkpointing.

## Current instruments increment
Acceptance: unrelated sites and instruments never appear for regular users and direct foreign-site requests fail; add/edit/delete is audited and preserves historical snapshots; factor/range cardinality, positive numeric values and date order are validated; monthly/annual QA preserve the selected factor and range separately for each worksheet; changing a measured worksheet requires explicit reset and does not alter other worksheets; warning tests cover month ends, leap years, due-day equality, past due, and legacy unknown dates; red warnings do not block use. Verify PostgreSQL tests, actual browser selection and responsive screens before checkpointing.

Chamber-parameter acceptance: accept zero/positive r_cav, reject negative/nonfinite/missing radii and nonpositive N_D,W_60; fixed units, historical unit preservation, saved edit values and QA/report snapshots verified.

## Verification approach
Use deterministic calculation fixtures with source cell provenance and independently agreed expected results. Cover negative and zero measurements, missing inputs, denominator errors, rounding, tolerance boundaries, inactive energies, and dependent-page changes. Use integration tests for permissions, concurrent saves, configuration snapshots, audit atomicity, and review transitions. Use browser checks for navigation, save/resume, stale-tab conflict handling, and print layout. User review establishes suitability for the intended QA workflow; automated tests alone do not establish clinical validation.

## Delivery discipline
Complete a small vertical slice before expanding across worksheets. Each task has a specific verification result and Git checkpoint. Do not start the next task while its prerequisite is unverified. Planning changes require documentation; consequential requirement changes require user agreement.
