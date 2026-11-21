# Phased roadmap

Requirements, architecture and the current November 20 simplification are user-approved. Implement one testable task, verify, update relevant documents and create a descriptive Git checkpoint. Preserve source workbooks and historical evidence.

| Phase | Status | Acceptance |
|---|---|---|
| Read-only monthly feasibility | Complete | Source unchanged; workbook inventory, native Excel comparison and source discrepancies recorded |
| Named fields and catalogs | Implemented; semantic review continues | Purple selections, stable names, red section labels, metadata and date/person links; native move/save/reopen verification |
| Templates and access | Implemented | Golden/linac masters, exact inheritance, scoped management, assignment approval and retained versions |
| Current local organizer | Implemented; final verification tracked in TASKS | Setting/Templates/QA; admin QA reminder; AllSites hierarchy; monthly/annual dated copies; same-day suffixes; primary-editor local Excel Open/Save |
| Preparation publication / branding | Implemented | Administrator Save as Golden Template metadata prompt; logo upload/replace/confirmed removal and sign-in display; regular-user denial |
| Saved monthly reports / retirement | Implemented | Inclusive months/repeats, direct saved-value extraction, untouched-copy exclusion, exact retained report sources; four obsolete workflow tables removed after exact archival |
| Annual extraction | Pending | User-selected annual named fields/catalog and units reviewed; Excel comparison and annual report cases pass |
| SharePoint/internal hosting | Pending | Real tenant authentication/access, correct file/version Open, save detection/concurrency and protection verified |
| Clinical review/operations | Pending | Accepted artifact locking/corrections, verified second sign-off, failed/not-applicable rules, backup retention approved |
| DICOM/pylinac | Pending separate scope | Intake/tests/settings/software provenance and reviewed reference cases agreed and verified |

## Current slice verification
- Exact-copy and folder allocation, collision/path handling, assignment and primary-editor checks, admin empty state and old-route retirement.
- Save prepared copy as golden with metadata, exact-byte identity and administrator enforcement.
- Logo validation, stale edits, login image, confirmed removal and role restrictions.
- Monthly reports retain independent repeats; typed missing/error states; immutable sources/reports and permission checks.
- Restore pre-change backup into isolated database and run full upgrade; compare all archived rows and prior reports/audits; verify combined database/file backup.
- Real browser desktop/tablet/phone/print checks and native Excel Open/Save-to-report test using isolated labeled synthetic data, retired afterward.

No clinical validation is inferred from these software checks. See TASKS.md for measured outcomes and CHANGELOG.md for superseded workflow history.
