# Product requirements

Status: Workbook-centered direction and Templates library approved. Monthly QA/trend requirements, architecture, plan and completion/revision rule explicitly approved November 19, 2026.

## Purpose
Organize monthly and annual linac QA for about 30 machines and 30–40 staff. Excel owns measurement entry, workbook calculations, instruments, calibration factors, machine energies and baselines. The platform owns authorized access, workbook lineage, QA periods, revision tracking, review, extracted trends and future DICOM analysis. Data contains machine measurements and staff details, never patient information. English UI; local testing first, eventual internal hosting.

## Workbook workflow
1. Administrators publish versioned monthly/annual golden workbooks.
2. Assigned staff create site-owned machine masters and customize them in desktop Excel. Proposed organization: a monthly and annual master per linac within each site; confirm during pilot review.
3. Starting QA creates a separate copy from a specific published master version, associated with machine, frequency, reporting period, actual measurement dates and responsible editor. Multiple records per period are allowed.
4. Staff edit in desktop Excel, save/resume across days and explicitly return or submit a revision. Named participants and optional sign-off do not grant access or constitute independently authenticated signatures.
5. Submission preserves exact workbook bytes and lineage. Review/locking freezes the accepted revision and its extracted results. Administrator corrections require a reason and retain prior accepted revisions.
6. Master edits affect future copies only. Old QA records never silently adopt revised formulas or configuration.

## Editing and storage
Target: organization SharePoint document library for managed workbook storage, desktop Excel for primary editing, optional Excel for the web after compatibility verification. Organization availability is confirmed; integration permissions, APIs and connectivity are not yet verified. Do not promise browser embedding or automatic save synchronization.

The local feasibility pilot uses separate local files and an explicit return/import step, without Microsoft 365 credentials or live integration. This is a test path, not the eventual multi-user storage architecture.

## Pilot and extraction
Use `TrueBeam_SN5717_Monthly_After2026Annual.xlsx`, unchanged, as the monthly source. Verify master-to-QA copying, Excel open/recalculate/save and extraction of a few representative output results. Two clearly labeled synthetic QA copies may demonstrate a trend; never present synthetic values as clinical history.

Propose stable test IDs and an export table containing energy, value, units, reference, tolerance and status, plus workbook/measurement metadata. Confirm fields and mappings before editing a pilot copy. Version mappings; do not assume fixed cell addresses survive workbook customization. Existing formulas may feed an export table, but source formula discrepancies must remain visible.

Excel performs recalculation. Python reading formulas or cached results does not establish that values are current. Missing caches, formula errors, unresolved external links, incompatible mappings and wrong-machine/period files must be reported or quarantined; never inferred as PASS or included silently in trends. Retain exact workbook revision, hash, mapping version and import provenance for every extracted result. Changes in units, method or baseline must be visible in trends.

## Configuration and transition
Site masters become the source of instrument/calibration configuration, including N_D,W_60 (cGy/nC), r_cav (cm, zero allowed), electrometer ranges and due dates. Do not maintain competing editable web configuration after transition. Preserve the prior warning policy (yellow within one calendar month, red after due, warn and allow), but enable workbook-derived warnings only after their mappings are verified.

User authorized immediate retirement of Instruments and Mapping review on November 18, 2026, independently of pending catalog review. Remove their routes/navigation and unused inventory tables after verified backup and immutable audit archival. Other superseded web QA-entry pages require a separately approved transition. Preserve existing database records, audit history, source files and Git checkpoints; existing records remain accessible to authorized staff. Other current screens stay intact during evaluation.

## Linac & User directory
The former User page becomes **Linac & User**, available to all signed-in users. Three lists show all active sites on the left, linacs for the selected site in the middle, and the organization user directory on the right. Selection drives the edit/action toolbar above each list. Successful submissions are saved and audited. User forms include text and assignment selections; privilege changes remain separate.

Add User and Edit User include a grouped site/linac picker: all active sites, with each site's active linacs underneath. Existing choices are preselected. Administrators save assignments immediately with account creation/editing. Regular users can edit their own text immediately, but changed site/linac selections create a pending administrator-approval request; their effective access remains unchanged until approval. Administrators can approve or reject requests on Linac & User. Pending selections remain visible to their requester. A newer submission replaces the previous pending request; administrator assignment changes supersede pending requests. Approval rechecks account status, site/linac availability, and whether current assignments still match the request's starting point. All requests and decisions are audited. Selecting a linac requires selecting its parent site; clearing a site clears its linacs in the picker.

| Actions | Administrator | Regular user |
|---|---|---|
| Add / edit / delete site | Yes | No |
| Add linac | Any active site | Own sites only |
| Edit linac text | Any active linac | Assigned linacs only |
| Delete linac | Yes | No |
| Add / terminate / delete user; change admin/regular privilege; assign sites/machines | Yes | No |
| Edit user text / reset password | Any user | Self only; current password required for own password change |
| Submit site/linac assignment changes in Edit User | Immediate for any user | Self only; pending administrator approval |

Termination disables login but keeps the directory row. Deletion removes the row from the active directory while preserving historical references and audit records. Sites with active linacs or instruments cannot be deleted until those dependencies are resolved. Linac deletion prevents new QA/configuration changes; previous QA remains readable to authorized staff. Existing usernames are retained to preserve attribution. Prevent removal of the last active administrator and accidental termination/deletion of one's current administrator account.

New regular-user-created linacs are assigned to their creator within the selected site. No other user gains access automatically. Under the revised workflow, machine masters are copied explicitly from golden workbooks after pilot approval. The right-hand user list remains organization-wide; it marks users assigned to the selected linac without hiding other users.


## Reporting and image analysis
Use Excel printing for the pilot. The platform shows record metadata, import issues and extracted-result previews; a consolidated workbook/image-analysis report is a later design task. Future DICOM/pylinac work links images, analysis settings, software versions and reviewed results to a machine/session. Image intake, supported tests and validation require their own approved plan.

## Pilot non-goals
No full worksheet-to-web translation, production SharePoint integration, editable Excel embedding, server-side Excel recalculation, live collaborative workbook locking, automated DICOM analysis or clinical validation. Annual extraction follows a successful monthly pilot. Enterprise sign-in, self-service recovery and cross-machine comparison remain later scope.

## Success and open decisions
Pilot succeeds when a source remains byte-identical; separate copies open/recalculate/save in desktop Excel; imported values match visible Excel results for agreed cases; two trial periods yield traceable comparable results; invalid/missing results stay explicit; and master edits leave previous QA bytes/results unchanged.

Review before implementation: per-linac master organization; initial extraction fields and mapping; recalculation evidence; local return/import workflow. Later decisions: SharePoint library/authentication/permissions, checkout or concurrency policy, accepted-revision protection, failed/not-applicable completion rules, verified second review, backup retention and DICOM scope.

Design: [ARCHITECTURE.md](ARCHITECTURE.md). Delivery: [PLAN.md](PLAN.md). Source issues: [docs/WORKBOOK_REVIEW.md](docs/WORKBOOK_REVIEW.md), whose page-translation mapping is historical after this pivot.

Pilot evidence and agreed normalized-ratio mapping: [docs/MONTHLY_PILOT_ASSESSMENT.md](docs/MONTHLY_PILOT_ASSESSMENT.md). Native Excel verification covers the selected eight output results; save/reimport and trends remain unverified.

## Historical mapping review (retired)
User authorized a visible worksheet-by-worksheet review screen on November 18, 2026. Initial scope: administrator-only read-only source-cell preview and proposed field list for Safety Tests and baseline-comparison output. Selecting a field highlights its source cells. Proposals are not accepted mappings or clinical verification; discuss changes in the conversation, update documents after agreement, and review one worksheet at a time. No workbook edits, import execution or silent approval from page interaction.

## Authoritative tracking selections
The user replaced guessed review selections with purple RGB 7030A0 markings in the purple workbook (current revision: Purple_Monthly_Updated2.xlsx). Only marked logical fields are tracking targets; unmarked cells may supply validation context but are not silently added as tracked series. Update2 yields 193 logical fields, including identity/date, numeric and status fields. Each has a unique workbook-scoped Excel name on a separate delivered copy. The coordinate review page has been removed at the user’s request. Consult [docs/PURPLE_TRACKING_NAMES.md](docs/PURPLE_TRACKING_NAMES.md) for the registry and limitations.

Retirement preserves existing QA/worksheet instrument snapshots and reports; those JSON records are historical provenance, not an active instrument inventory. Archive complete inventory/calibration rows into audit history before dropping their two relational tables. Mapping review has no dedicated database tables. New legacy prototype sessions no longer require web instrument selection; workbook-based QA/import remains a separate pending feature.

## Update2 naming and reporting revision (November 19, 2026)
User authorized section-based workbook names, restarting the suffix at 0001 per section; this is an explicit v1-to-v2 identity migration, not routine renumbering. Use B4_1/B4_2 for dotted subsections, F_Photon/F_Electron for the two energy groups, and worksheet META namespaces for shared date/physicist fields. Every group explicitly references its reporting context. B2 and B4.1 values are cm; C4 tracks dose-rate ratios; photon energy tracks monthly PDD ratios. Only Update2 purple selections are targets. Name-prefix discovery identifies candidate new fields but cannot infer their metric/unit/energy meaning; new fields need catalog metadata before report/trend publication.

## Templates workspace (authorized November 19, 2026)
Rename Golden templates to Templates. Golden monthly/annual files appear at top, with per-row Inherit. Administrators add, edit, copy and confirm deletion of golden files. All signed-in users may download golden files and inherit only to authorized active linacs. The lower workspace has site list, selected-site linac list and selected-linac annual/monthly templates, with one shared Duplicate/Edit/Delete toolbar for the selected template. Regular users see approved sites and only assigned linacs within them, and manage only those linacs’ templates; administrators see/manage all active sites/linacs.

Dedicated managed storage contains golden files and one linac workspace folder initially named siteName_LinacName (Windows-invalid characters sanitized; stable-ID suffix only for collisions). Folder identity stays stable through later display-name edits. Provision folders for existing/new linacs. Inherit/duplicate copies exact current workbook bytes into a new template record; existing copies are independent. Edit supports text rename and optional replacement XLSX upload after desktop Excel editing. Files are delivered through authenticated download routes, not public media URLs or an embedded editor. Deletion requires explicit confirmation and retires the record while retaining its file versions and audit history.

Initial monthly golden is the user-corrected Purple_Monthly_Updated2_Named.xlsx under outputs; initial annual golden uses the supplied Truebeam1_AnnualQA_2025_Final.xlsx (annual tracking not configured). Keep supplied values/formulas intact; this does not certify clinical readiness or clear sample measurements. No SharePoint/save synchronization is claimed.

User identified setup notes as outdated and excluded them from trending reports. Verify formula corrections without silently repairing the workbook. ODI heading is now 0.2 cm, but its formula still compares against 2; retain that documented issue separately from template file management.

## Month-tagged QA workbooks and trends
Machines & QA will create separate monthly QA workbooks from a selected authorized linac template. Each run has a required QA month/year, run date, distinguishing label and primary editor. Multiple runs in one month are valid, such as November 3 and November 25, 2026. Preserve exact master-version lineage; later master changes never alter existing runs. Primary editors download, edit/recalculate/save in Excel and upload retained revisions. Supplied example values are not newly performed QA.

Trend report selects a linac and inclusive From month / To month, optionally filtered by section. Include every completed run tagged within the selected months, regardless of performer. Month tags control inclusion; run dates, upload dates and section-specific dates do not. Keep repeats separate, never averaged. Group stable-name numeric series by test section, metric, energy and unit; present recorded outcomes as tables/timelines. Show linked section date/physicist as details. Exclude outdated setup notes.

Approved completion rule: primary editor explicitly completes a returned revision after reviewing import diagnostics and acknowledging Excel save/recalculation. Completion is not PASS or clinical locking. Use the latest explicitly completed revision per run; uploading a draft replacement does not erase the prior completed revision. Revisions are not extra measurement points. Administrator corrections retain previous files/results and require a reason. Previously generated reports retain their exact source revisions.

Printable web reports include plots where appropriate, outcome tables, source links and diagnostic summaries. Missing/broken names, blanks, errors, absent caches and unknown/incompatible fields remain visible; never substitute zero/PASS. New names need semantic catalog metadata. Preserve ratio/display conventions and separate retired raw/difference series from replacements. Saved values are not proof of fresh recalculation; no server formula execution or invented tolerance bands. Annual trends, SharePoint and DICOM remain separate scope. Legacy QA history stays accessible during transition.

Navigation order requested November 19: Linac & User, Templates, Machines & QA.

Monthly prototype status: all four approved tasks are implemented (run lifecycle, named-result preview, explicit completed revisions, inclusive month reports). Annual extraction, clinical review/locking and SharePoint remain later scope.

## Color-marked template preparation (authorized November 20, 2026)
Templates provides Prepare marked workbook for signed-in users: upload their own monthly XLSX, preview/edit concise red-heading labels and new-field metadata, then download a separate named copy with the explicit red/purple marking fills removed. Solid red FF0000 selects section-heading cells; solid purple 7030A0 selects tracked values/context, merged-aware. Conditional formatting and other colors do not select fields. Full worksheet heading sentences remain unchanged; descriptions are omitted only from report labels.

Preserve every existing stable tracking name, even when heading numbering changes; append unused suffixes for new fields. Name red labels QA_Monthly_<section>_Label. Workbook-specific metadata explicitly links fields to red sections, date/person context and reviewed units/roles, supporting different linac types without a fixed 19-section layout. Existing names may have historical prefixes that differ from a renamed section. Show uncertain labels/units for review; never invent clinical tolerances or numerical conversions.

Preparation does not publish or replace golden/linac templates. Existing Add/Edit permissions apply when uploading the downloaded copy. Preserve formulas, saved values, pictures, controls, links and unrelated formatting. Retain exact source/output bytes with actor/hash provenance; users can access only their own preparation jobs, administrators all. Old QA/import/report snapshots remain unchanged.
