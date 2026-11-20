# Architecture and data model

Status: Workbook-centered design approved; Templates library implemented and Mapping review retired. Monthly QA/import/report design and completion/revision rule approved November 19, 2026; implement phased tasks in PLAN.md.

## Responsibilities
Browser → Django permissions/workflow → PostgreSQL metadata + versioned file storage. Desktop Excel edits and recalculates workbooks. The platform reads validated saved results, not arbitrary executable Excel formulas. Keep Django, server-rendered screens and PostgreSQL; replace future web-form expansion with workbook management.

Pilot storage is local, outside Git, with explicit file return/import. Target storage is an organization SharePoint document library with supported Microsoft APIs and desktop Excel opening links. Authentication, app registration, library permissions, version retrieval and save detection require verification. An Office opening link is an editing convenience, not an access-control boundary. No live integration or embedded editor is implemented.

## Proposed entities
| Entity | Responsibility |
|---|---|
| Site / Machine / User assignments | Existing directory, approved site membership and assigned-linac access |
| WorkbookTemplateVersion | Published golden workbook, frequency, immutable bytes/hash and metadata |
| MachineMasterVersion | Site/linac-owned customized workbook; golden lineage and publication history |
| WorkbookQARecord | Machine, period, frequency, responsible editor, workflow state and master version |
| WorkbookRevision | Exact file bytes/hash, uploader, time, prior revision, local location or SharePoint item/version identity |
| ExtractionMappingVersion | Stable test/energy IDs, workbook contract, field locations/table columns, units/method semantics |
| ImportRun / ExtractedResult | Revision-bound values/statuses, source locations, errors and mapping version |
| Review / AcceptedRevision | Exact accepted file and extraction revision; actor, time and correction reasons |
| AuditEvent | Existing append-only workflow history |
| ImageAsset / AnalysisRun (later) | DICOM provenance, parameters, package versions and results linked to QA |

These are design entities, not new tables or implemented services. Preserve legacy QASession, SectionEntry, baseline, calibration and locked-revision history through transition. Do not repurpose their meanings silently.

## File and extraction integrity
Copies form a lineage: golden version → machine master version → QA revision. Record hashes and preserve submitted bytes outside editable working files. Never overwrite the only accepted copy. Mapping validation checks machine/period identity, required columns, duplicate test keys, units, numeric validity, missing caches, Excel errors and external dependencies before publishing extracted results. Keep unsuccessful import diagnostics; never convert blank/error to zero or PASS.

Prefer an agreed Results export table with stable IDs. A versioned cell mapping may support initial read-only exploration, but must fail explicitly when structure changes. Extracted values are snapshots tied to an exact saved workbook revision; reruns create provenance rather than rewriting accepted history. Comparisons require compatible test, energy, unit and method semantics, with baseline/configuration changes marked.

Excel recalculates; reading cached values is not freshness verification. Pilot compares extracted data with desktop Excel after deliberate recalculation/save. Production freshness evidence and Excel feature/external-link compatibility remain unresolved. Do not silently substitute LibreOffice or another calculation engine.

## Permissions, editing and locking
Retain the directory and assignment-approval workflow. Check site/machine authorization for file download, link generation, import, trends and review, not only page navigation. A primary responsible editor owns prototype QA; participant names confer no privileges. Prevent stale revisions from silently overwriting newer submissions.

SharePoint version history is not an immutable clinical record. Later locking must retain a protected accepted file plus its extracted snapshot; normal staff cannot replace it. Administrator correction preserves the previous accepted revision. SharePoint permissions/checkout and platform locking must be tested together before claiming end-to-end enforcement.

## Configuration and migration
Workbook masters own energies, baselines and instruments. Instruments and Mapping review were retired at the user’s request; full prior inventory/calibration rows are retained in immutable audit archives and prior QA snapshots remain in place. Extract instrument parameters/warnings only through reviewed workbook mappings; do not invent missing calibration dates or convert old units automatically.

Keep the existing local runtime and immutable database triggers. Backups must eventually cover PostgreSQL, exact workbook revisions, mappings and future image assets consistently; SharePoint retention and restore policy remain to be agreed. Credentials, workbooks, runtime data and backups stay out of Git.

## Later image-analysis boundary
An isolated DICOM/pylinac job path receives session-linked images and stores source provenance, algorithm/settings/software versions, diagnostics and reviewed results. Never silently replace workbook results. DICOM receiver, worker design and supported analyses require separate approval.

Requirements: [PRD.md](PRD.md). Verification sequence: [PLAN.md](PLAN.md).

Pilot evidence and agreed normalized-ratio mapping: [docs/MONTHLY_PILOT_ASSESSMENT.md](docs/MONTHLY_PILOT_ASSESSMENT.md). Native Excel verification covers the selected eight output results; save/reimport and trends remain unverified.

The former fixed-source Mapping review helper is retired, including its routes and source reader. Grouping review now uses the catalog documents; no production organizer/import implementation is claimed.

## Stable Excel identities
The named purple workbook uses workbook-scoped QA_Monthly identifiers registered in docs/PURPLE_MONTHLY_SELECTION.json. Resolve each defined name to its current cell on import; initial coordinates and the color scan are bootstrap provenance, not ongoing lookup keys. Reuse identities in machine-master copies; new fields append identities and retired items retain history. Validate missing/broken names, labels, energy/method and units; copy/paste and semantic replacement can leave technically valid but wrong references. Only the workbook defined-name XML was changed in the deliverable after a general export failed native-feature preservation. Every other package part is byte-identical and all 193 current section-based names were resolved in desktop Excel. No production name-based importer is yet implemented.

## Authorized page retirement
User authorized immediate removal of Instruments and Mapping review. Remove instrument/calibration models and dedicated tables after archiving all rows into append-only audit events. Keep QASession/SectionEntry snapshots, locked revisions and their display-only helpers; these are retained QA history, not obsolete page storage. Mapping review has no database models. Remove selection dependencies from new legacy sessions and site deletion rules. Do not drop the shared QA/audit database. Preserve migration history for fresh installs; restore the verified pre-change dump for full inventory rollback.

Section naming v2: QA_Monthly_<section>_<sequence>, with a per-section, zero-padded suffix and workbook scope. META namespaces hold one physical copy of shared date/person names; each group has explicit report_context references, with deliberate per-group overrides if future measurements use different dates/performers. Preserve a v1 crosswalk; never merge a retired raw/difference metric into its replacement ratio. Future discovery must resolve the defined name, validate the section/role/unit/dimensions and flag unknown or broken names rather than silently graph them.

## Managed workbook templates
Retain legacy GoldenTemplate/BaselineVersion JSON records for existing QA. New WorkbookTemplate records own scope (golden or machine), frequency, display name, optimistic revision, retirement state and initial source-version lineage. Immutable WorkbookTemplateVersion records store relative private file path, exact SHA-256/size, original filename, version number, actor and timestamp. TemplateWorkspace maps each machine to its stable relative siteName_LinacName folder. Protected FKs and database immutability guards preserve referenced versions; no live inventory or mapping-review pages are restored.

Transactions lock template/machine/workspace identities, enforce scope and stale revisions, and audit every content mutation. Validate XLSX packages/size without evaluating formulas. Files live in ignored project-local storage and are served only after record authorization. Atomic unique file writes and rollback cleanup prevent overwrites; no browser-supplied paths are accepted. Golden retirement is admin-only; regular machine access requires both approved site membership and assigned machine. Local Edit is download/edit/re-upload; SharePoint remains a later adapter. Backup verification must include retained template files as well as database rows.

## Monthly QA/import/report slice
Use separate workbook entities without repurposing legacy QASession data:

| Entity | Responsibility / invariants |
|---|---|
| WorkbookQARecord | Machine, QA month (normalized first day), run date, label, primary editor, source WorkbookTemplateVersion, workflow state and optimistic revision. No unique month constraint. |
| WorkbookQARevision | Sequential exact file versions with hash/size/path, uploader/time, previous revision and save acknowledgement. First revision copies the master exactly. |
| ExtractionMappingVersion | Immutable catalog snapshot/hash, stable names, types, units, dimensions and report_context references. |
| ImportRun / ExtractedResult | Exact revision/mapping, resolved names/cells, typed values or explicit missing/blank/error states, diagnostics, actor/time and linked context. |
| Completion / TrendReportSnapshot | Explicit completed revision per run; report records inclusive month bounds, sections, source run/revision/import IDs, mapping versions, actor/time and issues. Earlier reports keep their original sources. |

Implemented workflow: draft master copy → returned revision → explicit primary-editor completion. Completion requires a returned file and reviewed diagnostics/save acknowledgement; it is not clinical validation or immutable clinical locking. Later uploads remain draft until completed; use the last completed revision per run for new reports. Administrator correction requires a reason and preserves earlier completions. These rules were approved November 19, 2026.

Store immutable QA revision files under the stable linac workspace in `qa/monthly/YYYY-MM/run-ID`, through private authorized routes. Extend file/database backup to all QA revisions and report sources. Lock mutations and reject stale saves; authorize both site and linac for creation, upload, download, extraction and reports.

Resolve workbook-scoped stable names from saved XLSX ZIP/XML values without executing formulas or re-saving workbooks. Explicitly flag missing/broken/duplicate names, external or multi-cell targets, unknown metadata, formula errors and missing caches. Preserve numeric values separately from date/percentage display formats. Catalog mappings define group/metric/energy/unit and section date/person attribution. Verify representative extracted results against desktop Excel before report implementation.

Trend queries filter QA month inclusively and select one completed revision per run, independent of performer. Repeats remain individual observations labeled by run/date; never average or double-count revisions. Split incompatible metrics/units/methods. Plot/table rendering shares one revision-bound dataset; missing/error observations produce visible gaps and diagnostics. Save source snapshots so later uploads cannot silently change previously generated reports. Annual extraction, clinical locking and SharePoint remain later slices.

Implemented import representation: ExtractionMappingVersion stores the exact catalog JSON/hash. WorkbookImport stores revision-bound typed ExtractedResult entries as immutable JSON keyed by stable name, plus issues and reader version; no separate row per field is needed at this pilot scale. Database triggers prevent rewriting mapping/import history. Known names resolve current cells; unknown names remain candidates. Serial/recorded identity mismatches block later completion; other cache/semantic limitations are visible. Unsupported formatting falls back to a labeled raw representation rather than changing values.

Report implementation: TrendReportSnapshot retains exact run/completion/import/mapping/file IDs and hashes, selected months/sections and typed report data, protected by a database immutability trigger. A single query selects completed sources consistently. Rendering groups comparable series by energy/unit/method, shows repeat offsets within month, preserves error gaps and batches table columns for print. Report access rechecks current site/linac authorization, including read-only historical access to retired linacs.

## Marked workbook preparation
Scan explicit solid fills, collapse merged ranges to anchors and resolve existing workbook names before assigning new names. Red headings define spatial section membership; existing name prefixes never silently move/rename identities. Short labels are deterministic proposals with editable review. New-field roles/units come from explicit source context or remain provisional.

Embed a versioned catalog in a standard OOXML Custom XML part, linked from the workbook and preserved by native Excel. It records section-label names, stable field membership, semantic metadata and shared attribution links. Import uses this workbook catalog when present, otherwise the legacy registry; malformed/conflicting catalogs are rejected. Resolve label names on each import, shorten their current saved heading text and retain the resulting catalog snapshot. Report choices come from the selected linac’s catalogs, not a global fixed section list.

PreparationSource and PreparedWorkbook retain immutable private source/output files and manifests, actor/time and hashes; generation is a new retained output. Only owners/admins access these records. Targeted ZIP/XML changes affect names, marked-cell styles and the new metadata parts; preserve unrelated package bytes. Extend file/database backup to these artifacts. Native Excel save/reopen and package-preservation checks are required before relying on the metadata contract.
