# QA Platform local prototype

The first working increment uses Django and a project-local PostgreSQL database. Open <http://127.0.0.1:8000/> while the server is running.

## Start on this computer
From PowerShell in the project folder:

```powershell
.\start.ps1
```

Local evaluation accounts are `admin` and `physicist`. Their generated passwords are in [.runtime/local-accounts.json](.runtime/local-accounts.json). This file is ignored by Git. Change the passwords through the account menu. Forgotten passwords are reset by the administrator through Users.

The database runs only on loopback port 55432, with no Windows service. To stop it after stopping the app:

```powershell
.\.venv\Scripts\python scripts/database.py stop
```

## What works in this increment
- Login, own password changes, administrator account creation/reset/deactivation, machine/site assignments.
- A sample site and machine, separate monthly/annual baseline configurations, golden-template copying/versioning, energy configuration and decommissioning.
- Instrument configuration is now owned by Excel masters. The former Instruments page and its two inventory tables have been retired; historical QA instrument snapshots remain readable.
- Start monthly/annual sessions and navigate pages. Single primary editor; other assigned users have read access. Named participants and optional second sign-off are recorded by the editor, not authenticated electronic signatures.
- Monthly overview, four safety checks, baseline-comparison output for every active energy, save/resume, task timestamps, preliminary printable report and session audit history.
- Server-side locks and administrator correction services, immutable database history, baseline snapshots, and stale-save detection are tested. Full QA locking is intentionally unavailable in the UI until every required page is implemented and reviewed.

## Monthly workbook runs
On **Machines & QA**, choose **New monthly QA** for an assigned linac with a monthly master. Select its QA month, run date and label. Multiple runs in the same month stay separate. Download the workbook, work/recalculate/save in Excel, then return it through **Save workbook revision**. The primary editor and administrators can upload; other assigned users can read. Previous files remain available in Workbook history, with audit provenance. Master edits/retirement do not alter existing run copies. Retired linacs are read-only.

After a saved upload, **Read named results** shows section-grouped values, recorded outcomes, attribution and issues for that exact revision. Missing/error values remain explicit. The reader uses the catalog's units/methods; changed workbook semantics require review. After reviewing the values/issues, use **Complete this revision**. Completion selects that file for trends; a later draft upload does not replace it. Use the linac’s **Trend report** button, choose inclusive months and sections, then **Generate trend report** and **Print report**. Repeat runs stay separate. Saved reports retain their original source revisions. Completion is not clinical PASS or a clinical lock. Cached source/example results are not newly performed QA. Legacy web-entry records remain under the history section on Machines & QA.

## Templates library
**Prepare marked workbook** accepts solid red `#FF0000` section headings and purple `#7030A0` tracked cells. Review the proposed short labels and new field meanings/roles/units; uncheck accidental new marks, confirm, then download a separate prepared copy. Existing names remain intact, new names append unused suffixes, and only marking fills are cleared. Long worksheet headings stay unchanged.

The prepared workbook carries its own catalog and section-label names, so a different linac layout can have different report sections. New-field meanings/units may need review; no clinical tolerances are inferred. Use Add/Edit to publish the prepared copy under the usual golden/linac permissions. Preparation alone does not replace published masters or earlier QA/report snapshots. Preparation history/downloads belong to their uploader (administrators can review all).

For future changes, start from the prepared copy so its names/catalog remain the source of identity; mark additional cells and prepare it again. Clearing a marking fill does not retire an existing named field. Previously excluded new marks remain unchecked when reopening that preparation review.

Open **Templates** for golden monthly/annual workbooks and the site → linac → template lists. Regular users see only approved sites and assigned linacs within them; administrators see all. Inherit makes an independent copy for the selected linac. Select a linac template to use the shared Duplicate, Edit or Delete controls. Golden management is administrator-only. Deletion requires confirmation and retains file versions and audit history.

Edit supports renaming and replacement upload: download the workbook, edit/save it in desktop Excel, then upload it through Edit. Each upload retains a new version; there is no automatic Excel save synchronization. Annual tracking configuration remains pending. Supplied measurements are retained, so review inherited masters before starting new QA.

Private storage is `.runtime/template_library/golden` and `.runtime/template_library/linacs/siteName_LinacName`, with separate records/version files inside. Invalid Windows characters are sanitized; collisions receive site/linac ID suffixes. Folders remain stable after display-name changes. `WORKBOOK_TEMPLATE_ROOT` can override the storage root. Never edit retained files directly; upload replacements so hashes/history stay valid.

For a fresh setup with the supplied files available, initialize golden files and linac folders with:

```powershell
.\.venv\Scripts\python manage.py seed_workbook_templates
```

Use `--monthly PATH --annual PATH` for alternate source locations. Existing golden records are not overwritten or resurrected by this command.

## Remaining coverage
Full web-form expansion is suspended in favor of Excel. Legacy incomplete QA pages remain reference functionality. Monthly QA-period creation, named saved-result import and printable monthly trends are implemented. Annual extraction, DICOM/pylinac and SharePoint integration remain pending. Source issues are recorded in [docs/SOURCE_TOLERANCE_SETUP_REVIEW.md](docs/SOURCE_TOLERANCE_SETUP_REVIEW.md).

The initial reference values and instruments are explicitly labeled workbook examples. New sessions start with empty measurement fields. Reports are preliminary evaluation output, not completed clinical QA records. Instrument coefficients are preserved, but are not additionally multiplied into baseline-comparison output because the selected spreadsheet method does not do so.

The **Linac & User** page manages sites, linacs and users in three lists. Select a site to see its linacs. Administrators manage sites, linac deletion, accounts, effective assignments and privileges. Regular users add linacs in their own sites, edit assigned linacs, and edit/change passwords only for themselves.

Add User and Edit User include a checkbox for every active site, with its linacs underneath. Existing choices are preselected. Administrator selections take effect on Save. Regular users' text edits save immediately, while changed site/linac selections create a pending request and leave current access unchanged. Administrators use **Review requests** to approve or reject; the requester can see the decision. The standalone Assignments action also uses the grouped picker. Privilege changes remain separate.

Terminate disables login but leaves the user visible. Delete removes an entry from the active directory while keeping historical attribution and QA. Sites with active linacs must have those dependencies resolved first. Last-administrator and stale-form safeguards apply. For newly added linacs, open Monthly/Annual baseline to copy a golden template before starting QA.

## Verify and back up
```powershell
.\.venv\Scripts\python manage.py test qa
.\.venv\Scripts\python scripts/backup_verify.py
```

The backup command saves an ignored PostgreSQL custom dump and matching `.workbooks.zip` under `.runtime/backups`. It verifies table contents in a disposable database and restores every retained workbook into a temporary directory with matching hashes. Keep both files together with the matching code checkpoint for recovery. Avoid changing data while verification runs. An on-computer backup does not protect against loss of the computer; the final backup destination/retention remains undecided. Git contains code/documentation, not workbook or database backups.

## Recreate on another Windows computer
Install Python 3.13 and use:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
python scripts/fetch_postgres.py
.\.venv\Scripts\python scripts/database.py start
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py seed_demo
.\start.ps1
```

The download helper obtains official PostgreSQL 17 portable Windows binaries. Never commit `.runtime`, source workbooks, passwords, backups, or local session data. A fresh database receives only example configuration; use a verified backup for migration of actual records.

## Project documents
[PRD.md](PRD.md) owns requirements, [ARCHITECTURE.md](ARCHITECTURE.md) owns design, [PLAN.md](PLAN.md) owns delivery criteria, [TASKS.md](TASKS.md) records progress, and [CHANGELOG.md](CHANGELOG.md) records decisions. [AGENTS.md](AGENTS.md) defines the development workflow.

## Retired pages and retained history
Mapping review and Instruments were removed at the user's request on November 18, 2026. Their routes now return 404; new legacy prototype QA records no longer require web instrument selection. Catalog review continues in [docs/MONTHLY_TEST_CATALOG_DRAFT.md](docs/MONTHLY_TEST_CATALOG_DRAFT.md). Templates and monthly workbook/import/trend workflows are implemented; annual extraction remains separate.

Migration 0007 archives complete instrument/calibration rows into append-only audit events (`instrument.inventory_archived`) before dropping `qa_instrument` and `qa_calibrationversion`. Existing QA, worksheet snapshots, locked revisions and audit rows remain unchanged. Snapshot displays are historical provenance, not active inventory management. Mapping review had no dedicated tables. Migration 0008 archives and removes only the obsolete inventory content types and permission assignments; shared authentication tables remain.

The migration is intentionally not reversible in place. To recover the complete former inventory/schema, restore the verified pre-retirement backup together with its matching code checkpoint; do not attempt to reverse migration 0007. Both pre/post-retirement dumps are local and ignored by Git.
