# Architecture and data integrity

Current design: Django 5.2/PostgreSQL 17, local Windows desktop Excel and private managed files. No SharePoint connector or server calculation engine is implemented.

## Storage
Default root: `D:/Codex_Projects/AllSites` (`../AllSites` from project); WORKBOOK_TEMPLATE_ROOT may override it.

```text
AllSites/
  GoldenTemplates/                    published golden versions
  Logo/                               active organization logo
  {Site Name}/
    {Linac Name}/
      LinacTemplates/                 inherited/published master versions
      Monthly_YYYY_MM_DD/QA.xlsx
      Monthly_YYYY_MM_DD_No2/QA.xlsx   independent same-day repeat
      Annual_YYYY_MM_DD/QA.xlsx        annual uses the same numbering rule
  _History/                           prior sources, preparation and report snapshots
```

Directory writes provision site/linac folders. Sanitize Windows-invalid/reserved components and disambiguate collisions; persisted site/workspace mappings remain stable after display-name edits. No browser-supplied filesystem paths. Resolve containment against the managed root, including symlinks.

Template filenames include record/version IDs. QA folder allocation is serialized per linac, refuses overwrite and numbers existing folders. Roll back newly written files on database/audit failure. Working paths are separate from immutable template/report paths.

Upgrade copies retained files, verifies hashes/sizes, updates location-only metadata transactionally and keeps old `.runtime/template_library` as rollback storage. Four obsolete upload workflow tables are archived exactly, then dropped. The migration also handles an existing pre-change checkout; fresh databases do not copy local sample files. Do not downgrade the irreversible history retirement; restore its verified database/files backup.

## Data model
| Entity | Responsibility |
|---|---|
| Site / Machine / directory state / assignment request | Names, lifecycle, approved access and pending changes; preserve attribution on retirement |
| TemplateWorkspace | Stable per-linac folder mapping |
| WorkbookTemplate / WorkbookTemplateVersion | Golden or linac-owned frequency/name/lifecycle, source lineage and immutable exact versions with hash/size/actor/time |
| WorkbookQARecord | Machine/editor, frequency/period/date/label, source version, mutable working path, initial hash/time for untouched-copy exclusion |
| SavedReportSource | Immutable exact saved workbook bytes, catalog, typed extracted results, hash/size/actor/time |
| TrendReportSnapshot | Immutable machine/month bounds/sections/rendering version and complete source-bound report dataset |
| PreparationSource / PreparedWorkbook | Immutable marked upload, reviewed plan/catalog and prepared output versions |
| LegacyWorkbookArchive | Exact JSON rows/IDs/relationships for retired revision/mapping/import/completion tables; historical file links remain authorized |
| OrganizationBranding | Singleton active raster path/hash/type/size/revision; administrator mutations audited |
| AuditEvent | Immutable actor/time/action/target/reason/before/after |

Legacy QASession/SectionEntry/LockedRevision/baseline JSON remains historical prototype data. Instruments and Mapping review are retired; do not restore competing inventory/configuration pages.

## Access and editing
Check approved site AND linac assignments server-side for every operational file route. Administrators manage configuration but cannot create/Open/new-trend QA through their admin identity; retained history remains readable for audit. Primary editor owns Open; other assigned staff may view report data. Retirement prevents new work.

Open is an authenticated, CSRF-protected POST, allowed only for loopback requests on Windows with LOCAL_EXCEL_OPEN enabled. Launch the record's managed XLSX path using its registered desktop Excel association; never execute a submitted command/path. This launches Excel on the server computer, not remote browsers. No claim of remote/shared-storage editing support.

A working file is mutable by design. Read stat/bytes/stat to reject an in-progress save, enforce package bounds and read only saved bytes. Compare initial hash/time to exclude untouched examples. No automatic calculation, source-value clearing, spreadsheet formula repairs or clinical locking. Per-cell edits outside the web app are not individually audited. Later production acceptance/correction and shared-file concurrency require a separate design.

## Catalogs and reports
Resolve stable workbook-scoped names, never historical coordinates or colors after preparation. Embedded standard Custom XML stores field IDs, metric/group/dimensions, types/units/method versions and explicit date/person links. Named red headings supply concise section labels. Legacy catalogs support older named files; unknown new names require semantic review.

Parse XLSX ZIP/XML without executing formulas or re-saving. Preserve raw numeric values separately from display/date/% formatting. Distinguish blank, zero, error, missing cache, missing/broken/duplicate/external/multi-cell names. Identity mismatches are excluded visibly; no inferred PASS or tolerance. Saved reports retain exact bytes/catalog/values and read-only authorized source links; future saves/configuration changes cannot rewrite them. Annual catalogs remain unimplemented.

## Logo and backups
Accept bounded PNG/JPEG/WebP images through Pillow, reject malformed/oversized content and re-encode sanitized PNG. Active image is intentionally public for sign-in; no arbitrary file lookup, SVG or user filename serving. Serialize revision-checked changes, require removal confirmation, audit and remove replaced active files after commit.

`scripts/backup_verify.py` dumps/restores an isolated database, compares all rows, archives immutable/preparation/archive/report/logo files and stable current working files, then verifies restored hashes. Retry if Excel changes a working file during capture. Git contains code/docs only; credentials, workbooks, database data and backup archives stay out of Git. Backup retention, remote storage and accepted-file protection remain pending.
