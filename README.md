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

## Remaining coverage
Detailed forms/calculations for other monthly worksheets and all annual worksheets are still planned. Those pages clearly show their status and cannot be marked complete. Scanning-method mapping and source formula/tolerance discrepancies need review in [docs/WORKBOOK_REVIEW.md](docs/WORKBOOK_REVIEW.md). No automated DICOM/pylinac, trends, machine comparisons, PDFs, or enterprise sign-in is included.

The initial reference values and instruments are explicitly labeled workbook examples. New sessions start with empty measurement fields. Reports are preliminary evaluation output, not completed clinical QA records. Instrument coefficients are preserved, but are not additionally multiplied into baseline-comparison output because the selected spreadsheet method does not do so.

The **Linac & User** page manages sites, linacs and users in three lists. Select a site to see its linacs. Administrators manage sites, linac deletion, accounts, effective assignments and privileges. Regular users add linacs in their own sites, edit assigned linacs, and edit/change passwords only for themselves.

Add User and Edit User include a checkbox for every active site, with its linacs underneath. Existing choices are preselected. Administrator selections take effect on Save. Regular users' text edits save immediately, while changed site/linac selections create a pending request and leave current access unchanged. Administrators use **Review requests** to approve or reject; the requester can see the decision. The standalone Assignments action also uses the grouped picker. Privilege changes remain separate.

Terminate disables login but leaves the user visible. Delete removes an entry from the active directory while keeping historical attribution and QA. Sites with active linacs must have those dependencies resolved first. Last-administrator and stale-form safeguards apply. For newly added linacs, open Monthly/Annual baseline to copy a golden template before starting QA.

## Verify and back up
```powershell
.\.venv\Scripts\python manage.py test qa
.\.venv\Scripts\python scripts/backup_verify.py
```

The backup command saves an ignored PostgreSQL custom dump under `.runtime/backups`, restores into a newly created disposable database, compares table contents, and drops only that disposable database. Avoid changing data while verification runs. An on-computer backup does not protect against loss of the computer; the final backup destination/retention remains undecided.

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
Mapping review and Instruments were removed at the user's request on November 18, 2026. Their routes now return 404; new legacy prototype QA records no longer require web instrument selection. Catalog review continues in [docs/MONTHLY_TEST_CATALOG_DRAFT.md](docs/MONTHLY_TEST_CATALOG_DRAFT.md); the workbook organizer/importer is still pending.

Migration 0007 archives complete instrument/calibration rows into append-only audit events (`instrument.inventory_archived`) before dropping `qa_instrument` and `qa_calibrationversion`. Existing QA, worksheet snapshots, locked revisions and audit rows remain unchanged. Snapshot displays are historical provenance, not active inventory management. Mapping review had no dedicated tables. Migration 0008 archives and removes only the obsolete inventory content types and permission assignments; shared authentication tables remain.

The migration is intentionally not reversible in place. To recover the complete former inventory/schema, restore the verified pre-retirement backup together with its matching code checkpoint; do not attempt to reverse migration 0007. Both pre/post-retirement dumps are local and ignored by Git.
