# Architecture and data integrity

Current implementation reconciled December 3, 2026. Later storage and processing sections supersede earlier migration/trial descriptions. Storage aliases preserve historical logical paths; see Storage cleanup below.

Current design: Django 5.2/PostgreSQL 17, local Windows desktop Excel and private managed files. No SharePoint connector or server calculation engine is implemented.

## Storage
Default root: `D:/Codex_Projects/QA_Platform/AllSites` (`BASE_DIR/AllSites`); WORKBOOK_TEMPLATE_ROOT may override it.

```text
AllSites/
  GoldenTemplates/                    published golden versions
  Logo/                               active organization logo
  {Site Name}/
    {Linac Name}/
      LinacTemplates/                 editable linac masters and immutable saved versions
      {Book edge text}/
        Monthly_YYYY_MM_DD/QA.xlsx
        Monthly_YYYY_MM_DD_No2/QA.xlsx independent same-day repeat
        Annual_YYYY_MM_DD/QA.xlsx      annual uses the same numbering rule
Archive/                              retained evidence, preparations and archived golden versions
```

Directory writes provision site/linac folders. Sanitize Windows-invalid/reserved components and disambiguate collisions; persisted site/workspace mappings remain stable after display-name edits. No browser-supplied filesystem paths. Resolve containment against the managed root, including symlinks.

Imported monthly workbooks use QA_YYYY_MM.xlsx; newly copied QA workbooks retain their allocated working filename. PDFs and DICOM job artifacts are stored beside the QA workbook. New retained history/preparation paths resolve under project-local Archive; old _History references resolve through immutable archive aliases.

Template filenames include record/version IDs. QA folder allocation is serialized per linac, refuses overwrite and numbers existing folders. Roll back newly written files on database/audit failure. Working paths are separate from immutable template/report paths. AllSites is excluded as a whole from Git and is never a static/public directory.

Upgrade copies retained files, verifies hashes/sizes, updates location-only metadata transactionally and keeps old `.runtime/template_library` as rollback storage. Four obsolete upload workflow tables are archived exactly, then dropped. The migration also handles an existing pre-change checkout; fresh databases do not copy local sample files. A later whole-tree copy verified all 51 sibling AllSites files, including unmanaged content, then moved the sibling directory into project-local `.runtime/AllSites-sibling-rollback-20261120`. The active root is now inside the website project. Do not downgrade the irreversible history retirement; restore its verified database/files backup.

## Data model
| Entity | Responsibility |
|---|---|
| Site / Machine / directory state / assignment request | Names, lifecycle, approved access and pending changes; preserve attribution on retirement |
| TemplateWorkspace | Stable per-linac folder mapping |
| WorkbookTemplate / WorkbookTemplateVersion | Golden or linac-owned frequency/name/lifecycle, source lineage, separate mutable linac working path, future-QA activation flag, and immutable exact versions with hash/size/actor/time |
| QABook | Persistent collection, unique label/folder, creator and revision; explicit rename moves the folder and updates live paths, independent of reporting period |
| WorkbookQARecord | Protected book, machine/editor, frequency/period/date/label, source version, mutable working path, initial hash/time for untouched-copy exclusion |
| SavedReportSource | Immutable exact saved workbook bytes, catalog, typed extracted results, hash/size/actor/time |
| TrendReportSnapshot | Immutable machine/month bounds/sections/rendering version and complete source-bound report dataset |
| PreparationSource / PreparedWorkbook | Immutable marked upload, reviewed plan/catalog and prepared output versions |
| LegacyWorkbookArchive | Exact JSON rows/IDs/relationships for retired revision/mapping/import/completion tables; historical file links remain authorized |
| UserPreference | One-to-one personal silver/creme/charcoal theme; independent of directory/assignment revisions |
| OrganizationBranding | Named-logo and icon slots with independent raster path/hash/type/size/revision; administrator mutations audited |
| AuditEvent | Immutable actor/time/action/target/reason/before/after |

Legacy QASession/SectionEntry/LockedRevision/baseline JSON remains historical prototype data. Instruments and Mapping review are retired; do not restore competing inventory/configuration pages.

## Access and editing
Check approved site AND linac assignments server-side for every operational file route. Administrators browse all active sites/linacs, Open any QA and generate reports; regular accounts create QA and own primary-editor Open. Only creators delete reports directly. Regular users delete their own QA; admins may delete any QA, with the confirmed cascade below. Other assigned staff may view reports. Retirement prevents new work.

Open is an authenticated, CSRF-protected POST, allowed only for loopback requests on Windows with LOCAL_EXCEL_OPEN enabled. Launch the record's managed XLSX path using its registered desktop Excel association; never execute a submitted command/path. This launches Excel on the server computer, not remote browsers. No claim of remote/shared-storage editing support.

A working file is mutable by design. Read stat/bytes/stat to reject an in-progress save, enforce package bounds and read only saved bytes. Compare initial hash/time to exclude untouched examples. No automatic calculation, source-value clearing, spreadsheet formula repairs or clinical locking. Per-cell edits outside the web app are not individually audited. Later production acceptance/correction and shared-file concurrency require a separate design.

## Editable linac masters
Open creates a mutable master copy under LinacTemplates and launches it locally. Saved bytes are read stably and captured into a new immutable version before creating QA or duplicating a master. QA master capture commits independently before task creation, so saved configuration history is retained even if task creation fails. Nested template mutations share file rollback bookkeeping. Explicit replacement uses a new working path so an already-open old copy cannot overwrite the replacement. Download reads saved bytes without changing records. Existing QA never follows later master changes.

## Confirmed deletion
A server-authorized, CSRF-protected confirmation identifies dependent report IDs; a stale set is rejected. Lock the linac consistently for creation, reporting and deletion. A transaction-local history-purge guard permits only DELETE on report/source/task-archive tables; UPDATE remains forbidden and template/audit guards stay immutable. Stage managed files into a private same-volume deletion journal before deleting records. On rollback restore the files; on commit remove staged files and empty task folders. Never recursively delete arbitrary submitted paths. Direct report deletion removes its unshared dedicated sources; QA deletion also purges all affected reports regardless of author, as explicitly requested. Minimal immutable deletion audits remain. Files already present in prior offline backups are not rewritten.

## Catalogs and reports
Resolve stable workbook-scoped names, never historical coordinates or colors after preparation. Embedded standard Custom XML stores field IDs, metric/group/dimensions, types/units/method versions and explicit date/person links. Named red headings supply concise section labels. Legacy catalogs support older named files; unknown new names require semantic review.

Parse XLSX ZIP/XML without executing formulas or re-saving. Preserve raw numeric values separately from display/date/% formatting. Distinguish blank, zero, error, missing cache, missing/broken/duplicate/external/multi-cell names. Identity mismatches are excluded visibly; no inferred PASS or tolerance. A report freezes the selected/excluded workbook IDs and exact bytes/catalog/values with read-only authorized source links. Unchecked runs are excluded only for that report. Future saves/configuration changes cannot rewrite a surviving report; explicitly confirmed deletion may remove it. Annual catalogs remain unimplemented.

## Logo and backups
Accept bounded PNG/JPEG/WebP images through Pillow, reject malformed/oversized content and re-encode sanitized PNG. Active image is intentionally public for sign-in; no arbitrary file lookup, SVG or user filename serving. Serialize revision-checked changes, require removal confirmation, audit and remove replaced active files after commit.

`scripts/backup_verify.py` dumps/restores an isolated database, compares all rows, archives immutable/preparation/archive/report/logo files and stable current QA/master working files, then verifies restored hashes. Retry if Excel changes a working file during capture. Git contains code/docs only; credentials, workbooks, database data and backup archives stay out of Git. Backup retention, remote storage and accepted-file protection remain pending.

## Interface layer (November 21)
Progressively enhance server-rendered Django screens with a dedicated Apple-style stylesheet and small native JavaScript spring controller. System fonts adapt to the platform; nav/toolbars use restrained translucent materials and solid reading surfaces. Motion carries current position/velocity on retarget, uses compositor transforms, and stops when settled. Mobile native dialogs remain focus-trapped sheets with optional drag dismissal; buttons/Cancel/Escape remain available. Dirty-form navigation protection remains authoritative. Reduced motion removes spatial animation; transparency/contrast preferences have solid fallbacks. Backend/storage APIs are unchanged.


## DICOM preparation UI
Store optional root on Machine and background preference on UserPreference. CSRF-protected authenticated native folder chooser uses server-selected linac/run context, loopback Windows only; no shell interpolation or image reads. No-root fallback is project AllSites. Folder selection is provisional UI state only, not a completed analysis. Future result identity/merge/overwrite requires its own reviewed processing design.

The native picker is launched without shell interpolation, starts at an existing configured root or AllSites, and returns only a chosen directory path. A 180-second timeout cancels abandoned pickers. The original folder preview did not process images. November 25 integration below adds persisted jobs; access still follows primary-editor/admin QA controls. Each invocation retains separate results instead of overwriting prior evidence.

November 21 authorized refinement: fixed-origin lighthouse fan with widest aperture at mid-sweep; Dark charcoal default for new/unconfigured profiles and sign-in (saved choices preserved); uploaded organization logo beside the header target mark. Verified: fixed-target/aperture samples through both directions, logo loading, six theme/viewport layouts, reduced motion and charcoal sign-in default. 82 tests passed; existing saved choices preserved.

Decorative equations use native MathML with CSS transform/opacity drift, randomized positions/values and bounded DOM population. Hidden tabs pause motion and stop arrivals; completed nodes are removed. Reduced motion shows four still equations; the existing background preference controls the entire layer. Numbers are decorative, never QA measurements.

Branding slots use existing OrganizationBranding rows: pk1 named logo (legacy preserved), pk2 icon. Allowlisted kind selects slot, independent revision locks/audits/files under Logo. Both public raster routes remain bounded; backups include all branding rows/files. No migration or copying of the existing named logo into the icon slot.

MLC type is optional, allowlisted Machine metadata, included in revision-checked directory audit snapshots; no implied QA method/analysis selection. Existing rows remain empty until configured. Physics equations are decorative MathML, including Hamiltonian operator notation, not executable calculations.

Book shelf counts explicit authorized WorkbookQARecord.book membership. Initial legacy books use period-year labels; custom labels remain independent of reporting dates. Server GET renders progressive-enhancement links; year filtering precedes paging. Native springs animate books/neighbors; abortable navigation cannot render stale year contents. Open Folder is CSRF-protected, scoped like spreadsheet Open, using only private_path(record.working_path).parent on local Windows/loopback; missing/archived records fail, never client-supplied paths. No schema/workbook changes.

QABook persists an empty/custom-labeled collection with revision-checked label/folder identity, case-insensitive uniqueness per linac. WorkbookQARecord has a protected book link. New QA paths: Linac/{book label}/Monthly_or_Annual_YYYY_MM_DD[_NoN]/QA.xlsx. Dates/periods remain independent of organizational label. Migrate existing runs into default period-year books with verified whole-folder copies, location-only metadata updates, hash/mtime verification, collision refusal and reversible file journal; immutable report/template/archived evidence unchanged.

Book-folder upgrade uses migrations 0032/0033 and `qa/book_storage.py`. Five live working folders were moved with hash checks; exact rollback copies/manifests remain under `.runtime/book-layout-rollback`. Files retain modification times; frozen report/source/template/archive rows are untouched. Pre-upgrade verified backup: `20261122T172950Z-d50a54`. New backups include empty book-directory entries and restore/verify file modification times as well as hashes. Reversing the storage migration requires the paired database/file backup, not an ordinary reverse migration.

Add book revision and template activation metadata. Serialize rename/delete with the linac/book locks, reject stale revisions/impact tokens, guard busy files, preserve live paths/bytes on failed rename or deletion and audit changes. Book deletion stages the entire bounded folder tree and all dedicated dependent report sources in one shared journal; reject symlinks and preserve unrelated history. Activation uses template revision locks; both picker and direct creation service reject inactive templates.

Lifecycle implementation: `qa/book_lifecycle.py` inventories the bounded book tree, rejects linked/junction content, checks Windows file handles and serializes with the linac/book. Rename uses an intermediate path (including case-only changes), checks contents, updates live paths/revisions and rolls back the directory on DB/audit failure. Rename journals remain under `.runtime/book-rename-journal`. No historical report/source payload is rewritten.

Book deletion reuses one FileJournal for the entire tree plus dedicated historical sources, with a token covering book revision, files, QA and affected reports. Files are staged before database purge, restored on failure and erased only after commit. The private manifest records original/staged paths and deletion context. Failed committed cleanup is surfaced and can be retried by `retry_book_file_cleanup`; the command requires the book to be absent and an immutable committed deletion audit, and can delete only validated journal paths. Retained template/unrelated report sources inside a book block deletion. Read-only staged files can be made writable only inside the validated staging root for removal.

Activation is revision-checked and audited per linac template; source pickers and direct `start_workbook` both enforce it, including a second check under locks. Existing files and saved versions are readable unchanged. Regular QA chooses the first machine from the existing permitted site/linac ordering when no explicit selection is supplied.

Standalone analysis uses an isolated Python 3.13 environment under .runtime/pylinac-py313, outside the Django environment. Preserve all supplied scripts/DICOM bytes; inventory safe acquisition metadata and source hashes, retain run parameters/versions/diagnostics and per-test provenance in local ignored output. Platform database and UI stay unchanged.

## DICOM processing integration - authorized November 25
Machine JSON defaults with revision guard; DicomAnalysis records configuration snapshot, actor, state and unique artifact key. A bounded isolated Python3.13/PyLinac worker recursively inventories normal files without following links, classifies by acquisition evidence and groups CT by series. Partial/missing/ambiguous results remain explicit. Store immutable per-invocation JSON/plots under the QA folder and unique PDF beside QA.xlsx. Signed picker tokens bind folder to actor/QA; no client-controlled output paths or shell interpolation. Progress polling and scoped PDF Open/download preserve local-host rules. Serialize one active job per linac; block QA/book rename/deletion while running, journal retained artifacts during deletion, derive completed paths from current QA location after rename. No raw DICOM copies or identifiers in reports.

## Login intro trial
Production VP9-alpha asset under static/media; login-only deferred controller and CSS. Head bootstrap gates opt-in enhancement before first paint; no-JS defaults to visible form. Panel is inert only while intro is active; ended triggers sequential opacity transitions. Skip/errors/alpha-capability probe/reduced-motion bypass and an independent watchdog fail open. Existing background layer stays visible; four-sided intersecting CSS alpha masks soften the decorative video. Session marker avoids replay on repeat navigation; no authentication/data/schema changes.

Theme intro variants derive from the same alpha master using background RGB palettes and calibrated alpha gain. Login controller selects only the current theme asset. Brand links target a public replay route: anonymous redirects to explicit-replay login; authenticated replay template reuses the controller and current preference without logout or preference mutation. Forced replay bypasses only the session marker, not reduced-motion/failure handling.

Intro media pool: complete static URLs for four scenes x three themes in the shared stage JSON. Controller randomly selects a scene then resolves the current theme; only one video source is set. Preserve source hashes and asset provenance. Watchdog must cover the longest scene plus loading/reveal (12 seconds overall; existing 3.2-second load fallback).

## Historical import design - November 27
Immutable HistoricalWorkbookImport sources retain original bytes/hash, selected template snapshot/plan, actor and batch; review binds the resulting QA record once. Match by valid stable names or consistent sheet/text anchors, never values alone or unreviewed coordinate guessing. A preview exposes editable single-cell references and unresolved fields/date. Commit rechecks source/template/permissions and active state, applies only approved global monthly names plus reviewed template catalog via targeted OOXML changes, and creates QA/book/files atomically with cleanup on failure. Original source and final review/provenance join existing confirmed deletion and backup journals. Historical QA bypasses the untouched-template-copy trend exclusion without changing saved values.

Migration 0036 adds the source ledger and database trigger: only a one-time record/review attachment is allowed; subsequent mutations are rejected, and deletion requires the existing confirmed purge transaction. Backups include raw import files with hash/size checks, including unfinished previews. A schema rollback requires the paired pre-change database/files restore, not merely reversing the migration. See [import evidence](docs/HISTORICAL_IMPORT.md).

Photon aliases normalize textual anchors only; they never rewrite source cells or merge FFF with conventional beams. QA shelf ordering uses run_date descending, then creation time/id; month-tagged seasonal styling is presentation only.

## Storage cleanup — approved architecture
Proposed separate project-local Archive root, reference-aware path migration, audited rollback-safe archive operations and combined-root backup verification are detailed in [storage cleanup proposal](docs/STORAGE_CLEANUP_PROPOSAL.md). Approved November 27; implement with preview, paired backup and verified archive publication.

Storage implementation: migrations 0037/0038 add immutable ArchivedStorageFile aliases (file and retired-workspace directory resolution). Original source/version rows retain their logical paths and hashes. Copies are hash-verified before transactionally publishing aliases; operational originals are removed only after commit and can remain pending if in use. Failed transactions remove new copies and restore staged temporary files. New _History/preparations paths default to Archive; private_path and backup resolution share the same rules. Active golden updates/deletes and cleanup serialize with one advisory lock. Existing confirmed QA/DICOM deletion and retry guards accept both managed roots. No standalone reverse-migration rollback after file publication: restore paired database + AllSites + Archive.

Legacy normalization is a narrow worksheet-XML transform before matching/name injection. Preserve every unrelated package part and numeric formula logic; change QA output strings/caches and corresponding conditional-format text only. Store original and normalized hashes, cell-level correction manifest and policy version in new import reviews. Pending previews derive a current effective plan without updating retained original plans. Bind submissions to a deterministic effective-plan token to reject stale pre-policy forms. No completed historical imports exist at application time; original uploaded files and frozen reports are never backfilled in place.

Preview cancellation locks the linac then batch rows (same order as commit), authorizes batch owner or administrator and purges only record=NULL sources through the existing rollback-safe file journal. A scoped history-purge setting permits those explicit cancellations; completed sources are untouched. Cancel is CSRF-protected POST and bypasses preview-field validation, including stale forms.

Outcome matching now has a guarded second pass after numeric fields. Resolve shared-formula references (including mixed absolute/relative references) without evaluation, find already matched local numeric dependencies, and require a unique same-section/axis-compatible outcome formula. Cross-sheet/external dependencies, absent measurement mappings and duplicate candidates are not guessed. It does not rewrite source formulas or compare stored Yes/Pass values as identifiers.

Energy-table pass precedes legacy positional heuristics. Discover literal header rows and content-derived table roles; identify rows with canonical energy plus explicit wedge/collimator identifiers, and columns by measurement headers. Candidate tables must share required method-defining quantities. Numeric values serve as identifiers only under explicit energy/unit/setup headers, never as measurement similarity. Recognized ambiguous tables block coordinate fallback and formula-link fallback. Stable existing names remain authoritative.

Missing-label materialization occurs after legacy normalization and initial content matching. Add an isolated worksheet via targeted workbook/relationship/content-type XML edits; original worksheet parts stay unchanged. Deterministic new-part metadata keeps review hashes stable. Rerun matching and override only new missing-label bindings to the copied text cells; retain inserted-label provenance and effective-plan stale-token checks.

Heading-fill refinement: preserve a valid existing label name and fill its text only when the named cell is truly empty, has no formula, is not a merged interior and no equivalent heading already exists in that source sheet. All other absent headings use the additive label tab. The final correction manifest distinguishes existing_blank and reused text.

## Equation video panels — approved
Independent alpha WebM panels join the existing background particle lifecycle; selected theme assets only, bounded instances, hidden-tab/reduced-motion handling and no authentication/data changes. Media source remains untouched. Approved November 29; docs/PHYSICS_BACKGROUND_PLAN.md.

## Trend display/print projection — approved November 30
Implement metric-specific formatting and axis extent/ticks in workbook_report_services presentation, identified through reviewed metric/group metadata rather than label substrings. Include 1.00 in normalized-output bounds and ticks; avoid duplicate rounded ticks for narrow ranges. Format photon PDD ratios as percent without changing source payloads; preserve offsets/units and raw precision. Render compact run-by-energy tables without merging repeat observations or incompatible methods.
Use a scoped accessible print-options dialog and print-only CSS visibility controls for diagrams, results, attribution, issues and provenance. Default to diagrams only, hide empty sections, retain report identity and selection disclosure, and warn about outcome-only omissions. The print configuration is transient and does not rewrite frozen reports, sources or database records. Browser native Print/Save as PDF remains in use.

## Tracking selection revisions — approved November 30
Read stable master bytes (or latest retained version if no working file). Signed short-lived actor/template/revision/hash review tokens bind confirmation to exact reviewed bytes. Confirm through scoped template mutation, preserve original version and publish a replacement working path. Narrow ZIP editing changes only the existing embedded QA catalog part; retired field definitions remain in a ledger, never reuse IDs, and extraction ignores retired names without reporting them as unknown. Do not change worksheet/native/formula/name parts or retroactively refresh old QA/reports.

## Frozen report tracking policy — approved November 30
Capture the selected active monthly master as an immutable version at generation, using existing stable-byte/snapshot and rollback handling. Freeze its catalog, ID/revision/version/hash and exclusion counts in report payload. Intersect each source catalog with the current selected stable names in their registered sections; retain source metric/role/unit/dimensions/method. Incompatible field meaning or catalog family is excluded with explicit diagnostics. Current-selected but missing source fields remain missing evidence where compatible metadata exists; do not manufacture measurements. Historical mode retains original behavior. Existing reports use their frozen policy only.

Report range form renders explicit bound fields rather than form.as_p, retaining field/non-field errors, CSRF, checkbox IDs and submitted names. Scoped CSS lays out month controls and current-tracking alignment without changing other forms.

Normalized-output table formatting is separate from axis formatting: three decimal places in table cells, two on Y-axis ticks. Both are display projections of unchanged saved numeric values.

MLC extension uses stable machine/configuration keys agility160 and synergy80. Explicit worker dispatch maps to installed PyLinac MLC.AGILITY and MLC.MLCI respectively; unsupported models must never fall back to Millennium. Model-choice migration is additive, with no data rewrite. Geometry/dispatch and synthetic PF verification do not replace representative clinical image verification.

Shelf click-target integrity: decorative .qa-book-object descendants ignore pointer events because their 3D bounds extend beyond the closed spine. The owning link remains interactive; left/right menus retain their independent controls. Version the stylesheet URL when publishing the fix so cached CSS cannot retain the incorrect hit targets. No book selection or storage semantics changed.

Open-book paper colors in charcoal are component-scoped custom properties on the open slot: white surfaces, dark ink, neutral borders/controls and white stacked-page layers. Closed spines and other theme palettes are unaffected.
