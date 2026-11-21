# QA Platform local prototype

Django/PostgreSQL with desktop Excel as the QA workspace. Run on this Windows computer, then open <http://127.0.0.1:8000/>.

```powershell
.\start.ps1
```

Local evaluation credentials are in the ignored `.runtime/local-accounts.json`. Use the account menu to change your password; administrators manage accounts/resets in **Setting**. PostgreSQL uses loopback port 55432, without a Windows service.

## Workflow
1. **Setting**: manage sites, linacs, accounts and approved assignments. Administrators can upload/update/remove the organization logo displayed above sign-in.
2. **Templates**: administrators publish golden monthly/annual files; assigned regular staff inherit them to linac masters. Master Edit publishes a versioned replacement. Prepare marked workbook accepts red section headings and purple tracking cells; review metadata, generate a copy, download or (administrator) **Save as Golden Template**.
3. **QA**: use a regular assigned account. Select **Create QA Spreadsheet**, choose a monthly/annual linac template, date and label. The same page enables **Open**. Work/save/resume directly in desktop Excel; no return-upload/completion page. Only the primary editor can Open.
4. **Trend report**: save in Excel first, select inclusive months/sections, generate and print. Monthly repeats remain separate. Untouched initial template copies are excluded. Reports retain exact source bytes and saved values; future edits cannot change old reports.

## Managed files and backups
Default storage: `D:\Codex_Projects\AllSites`.

```text
GoldenTemplates/
Logo/
{Site}/{Linac}/LinacTemplates/
{Site}/{Linac}/Monthly_YYYY_MM_DD/QA.xlsx
{Site}/{Linac}/Monthly_YYYY_MM_DD_No2/QA.xlsx
{Site}/{Linac}/Annual_YYYY_MM_DD/QA.xlsx
_History/
```

Folder mappings remain stable if display names change. Existing files were copied with matching hashes; old `.runtime/template_library` remains a rollback copy. The obsolete upload/import/completion tables were archived before removal, preserving earlier report source links.

Run `.\.venv\Scripts\python scripts/backup_verify.py` for combined database/file backup and isolated restore verification. Save/close Excel files before backing up. Git checkpoints back up code/docs, not workbooks, logo files, credentials or database records.

## Verification and limits
Run `.\.venv\Scripts\python manage.py test qa --noinput`. Current evidence and pending review: [TASKS.md](TASKS.md); current requirements/design: [PRD.md](PRD.md), [ARCHITECTURE.md](ARCHITECTURE.md).

Direct Open launches Excel on this hosting computer and requires Windows/loopback access; it is not remote-client integration. Save workbook changes in Excel. Formula-cache freshness/clinical correctness are not established by a saved file. Working copies have no clinical locks or per-cell web audit. Annual extraction, SharePoint, Active Directory, authenticated second review and DICOM remain future work. Source rule/unit discrepancies stay visible; missing/error results are never zero or inferred PASS.

Stop the app, then stop the local database if needed:

```powershell
.\.venv\Scripts\python scripts/database.py stop
```
