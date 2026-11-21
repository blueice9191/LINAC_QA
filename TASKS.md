# Tasks and current status

Updated November 20, 2026. Current authorized organizer simplification is complete. Requirements: [PRD.md](PRD.md); design: [ARCHITECTURE.md](ARCHITECTURE.md); acceptance: [PLAN.md](PLAN.md).

## Completed current slice
- [x] Rename navigation/pages to Setting → Templates → QA; generic QA actions/headings support monthly and annual copies.
- [x] Administrator QA page shows only the regular-account reminder; assigned regular-user and primary-editor access enforced on operational routes.
- [x] Move retained files to ../AllSites with hash verification; provision GoldenTemplates, Logo, site/linac/LinacTemplates and dated monthly/annual task folders with same-day _No2/_No3 suffixes. Keep old storage for rollback.
- [x] Same-screen Create QA Spreadsheet → enabled Open; visible desktop Excel opens the retained local working file. Save directly in Excel. Remove download/upload/revision/completion detail UI and backend mutations.
- [x] Archive all 20 revision/mapping/import/completion rows exactly, remove four obsolete tables and permissions, preserve prior report links and audit records through immutable archival history.
- [x] Add administrator Save as Golden Template prompt on prepared outputs (name/frequency/change note), exact copy and normal publishing permissions.
- [x] Add Setting logo upload/update/preview/confirmed removal; sanitized raster file under Logo and image above sign-in. Preserve the current user-uploaded organization logo.
- [x] Read saved working files directly for monthly reports; exclude untouched initial copies and identity mismatches; retain exact report-source bytes/catalog/results; no manual import/completion required.
- [x] Refresh operating guide and six project documents; Git checkpoint after verification.

## Verification
- **67 automated tests passed**, covering role isolation, local-only primary-editor Open, monthly/annual and repeated-date folders, rollback, path containment, archived history/retired permissions, publication, logo validation/stale edits/removal/login, saved-value reports, missing/error states and immutable source integrity. Schema check: no changes pending.
- Full upgrade from pre-change backup passed in an isolated database/storage folder: automatic relocation, eight working copies, 20 exact archived rows, four retired tables removed. Separate comparison verified every prior report and audit row unchanged.
- Browser checks: administrator reminder, regular creation/Open, prepared publication prompt/save, logo/sign-in/removal and desktop/tablet/phone layouts. Print report generated/reviewed. Synthetic site/linac/account/templates retired with history retained.
- Native Excel: browser Open launched the expected visible test workbook; Save wrote 0.75 into that working file, retained its embedded catalog, and the next web trend report displayed 0.75 without upload. Only the synthetic workbook was edited/closed.
- Combined backup/isolated restore: **31 tables and 44 managed files**, matching hashes. Latest verified pair: `.runtime/backups/20261121T021132Z-262371.dump` / `.workbooks.zip`. Credentials, workbooks and backups remain outside Git.

## Retained earlier work
- [x] Original monthly inventory, eight output comparisons and 193-field native Excel verification; source-rule discrepancies documented.
- [x] Purple stable-name migration, D1 grouping approval and section date/person links; user-directed red/purple preparation now carries 219 tracked fields / 27 label names. Three accidental blanks excluded; registry: docs/MONTHLY_MARKED_CATALOG.md/json. Prior 193-field registry remains for legacy files.
- [x] Assignment approval, versioned golden/linac master library, role-scoped management and template inheritance.
- [x] Instruments and Mapping review retired; instrument/calibration JSON snapshots and audit archives preserved. Do not rebuild those pages.

## Next work — requires its relevant review/scope
- [ ] User review of remaining provisional catalog labels/units/source criteria; D1 has explicit grouping approval. No clinical validation inferred.
- [ ] Annual selected fields/catalog, Excel value verification and annual trends. Annual copy/Open already works.
- [ ] Real SharePoint/internal-hosting integration, authentication, remote Open/save detection and shared-file concurrency.
- [ ] Clinical acceptance/locking/correction rules, authenticated second sign-off, failed/not-applicable handling and backup retention.
- [ ] Active Directory/self-service account recovery, cross-machine comparisons and approved DICOM/pylinac slice.

## Operating limits
Direct Open works only on the Windows/loopback hosting computer. Working files are mutable and lack per-cell web audit/clinical locks; reports retain exact snapshots. Saved caches do not establish recalculation freshness. Original supplied workbooks were not changed by this implementation. Old source-rule questions stay visible and are never silently repaired. See CHANGELOG.md for superseded return-upload workflow history.
