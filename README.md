# QA Platform local prototype

Django/PostgreSQL with desktop Excel as the QA workspace. Run on this Windows computer, then open <http://127.0.0.1:8000/>.

```powershell
.\start.ps1
```

Local evaluation credentials are in the ignored `.runtime/local-accounts.json`. Use the account menu to change your password; administrators manage accounts/resets in **Setting**. PostgreSQL uses loopback port 55432, without a Windows service.

## Workflow
1. **Setting**: manage sites, linacs, accounts and approved assignments. Administrators can upload/update/remove the organization logo displayed above sign-in. Everyone can choose a personal White/silver, Crème or Dark charcoal theme below it.
2. **Templates**: administrators publish golden monthly/annual files; assigned regular staff inherit them to linac masters. Select a linac template, then use the shared Duplicate/Edit/Open/Download/Delete toolbar. Open lets you save the master directly in Excel; new QA copies capture its saved version. Edit changes its name or publishes a replacement. Prepare marked workbook accepts red section headings and purple tracking cells; review metadata, generate a copy, download or (administrator) **Save as Golden Template**.
3. **QA**: use a regular assigned account. Select **Create QA Spreadsheet**, choose a monthly/annual linac template, date and label. The same page enables **Open**. Work/save/resume directly in desktop Excel; no return-upload/completion page. Regular users Open their own tasks; admins can Open any QA. QA initially shows your first assigned linac. Select a linac, then a book on the shelf to show its monthly/annual QA page icons. Use **Book actions → Close Book** on its left page; clicking the cover no longer closes it. **Edit Book** renames its folder as well. **Delete Book** previews and confirms the permanent removal of every nested file and affected report. Admins/creators may edit; regular creator deletion requires all contained QA to be theirs. Close files before renaming/deleting. Hover, focus or tap a page for creation/editor details and **Open Spreadsheet**, **Open Folder**, DICOM Analysis and confirmed Delete (subject to permissions). Four pages fit each desktop row, two on phones; More adds another batch of 12 within that book. Use **Add new Book** for a unique edge label (current year by default). On an open book’s right page, hover or use **Add QA** to choose Monthly/Annual. Choose month/year and run date; a single matching template is automatic, otherwise select one. Empty books persist; files live below the book label folder. Admins use the collapsed site/linac tree to reach the same shelf.
4. **Trend report**: save in Excel first, select inclusive months/sections, generate and print. Monthly repeats remain separate. Untouched initial template copies are excluded. Use Update workbook list after choosing months, then uncheck runs to exclude from this report. Reports retain exact source bytes/selection and saved values; future edits cannot change surviving reports. You may delete your own reports with confirmation.

## Managed files and backups
Default storage: `D:\Codex_Projects\QA_Platform\AllSites`.

```text
GoldenTemplates/
Logo/
{Site}/{Linac}/LinacTemplates/
{Site}/{Linac}/{Book edge text}/Monthly_YYYY_MM_DD/QA.xlsx
{Site}/{Linac}/{Book edge text}/Monthly_YYYY_MM_DD_No2/QA.xlsx
{Site}/{Linac}/{Book edge text}/Annual_YYYY_MM_DD/QA.xlsx
_History/
```

Folder mappings remain stable if display names change. All 51 sibling AllSites files were copied/verified inside this website project; the former sibling folder is now `.runtime/AllSites-sibling-rollback-20261120`. The older `.runtime/template_library` rollback copy also remains. The obsolete upload/import/completion tables were archived before removal, preserving earlier report source links.

Run `.\.venv\Scripts\python scripts/backup_verify.py` for combined database/file backup and isolated restore verification. Save/close Excel files before backing up. Git checkpoints back up code/docs, not workbooks, logo files, credentials or database records.

## Deletion
Regular users can delete QA tasks they created; admins can delete any task. The confirmation lists affected reports, including reports by other authors. Confirming deletes the task/workbook, those reports and their dedicated sources. Other QA files and audit entries remain. Close a workbook in Excel before deleting it. Direct report deletion is limited to its creator.

## Verification and limits
Run `.\.venv\Scripts\python manage.py test qa --noinput`. Current evidence and pending review: [TASKS.md](TASKS.md); current requirements/design: [PRD.md](PRD.md), [ARCHITECTURE.md](ARCHITECTURE.md).

Direct Open launches Excel on this hosting computer and requires Windows/loopback access; it is not remote-client integration. Save workbook changes in Excel. Formula-cache freshness/clinical correctness are not established by a saved file. Working copies have no clinical locks or per-cell web audit. Annual extraction, SharePoint, Active Directory, authenticated second review and DICOM remain future work. Source rule/unit discrepancies stay visible; missing/error results are never zero or inferred PASS.

Stop the app, then stop the local database if needed:

```powershell
.\.venv\Scripts\python scripts/database.py stop
```

Linac templates have **Deactivate/Activate** in the shared toolbar and a status at the right of each row. New inherited copies start activated. Deactivation affects only future QA template choices; existing QA and saved versions remain intact.

If a book deletion reports pending staged-file cleanup, an administrator can run `.\.venv\Scripts\python manage.py retry_book_file_cleanup` (optionally `--book ID`). It retries only committed deletion journals, never live book folders. Retain paired database/file backups; these are not rewritten by user deletion.

## DICOM image analysis
From a QA spreadsheet card choose **DICOM Analysis**, select a recursive image folder and equipment, then **OK - Analyze DICOM**. Equipment choices are saved for that linac across users. Progress updates while a separate PyLinac process runs; a new PDF is saved beside QA.xlsx and opens on this Windows host after completion. Prior reports remain available. See [DICOM analysis](docs/DICOM_ANALYSIS.md) for classification, installation and review limits.
