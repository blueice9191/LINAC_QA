# QA Platform

An Excel-centered platform for linear accelerator quality assurance: manage site and linac templates, organize monthly and annual QA workbooks, analyze DICOM images with PyLinac, and review monthly trends.

Excel owns measurement entry, calculations, instruments and baselines. The Django/PostgreSQL application manages access, files, analysis and reporting.

## Features

### Setting

- Manage sites, linacs, accounts and approved user assignments. Regular access requires both site and linac assignment; administrators can browse all sites.
- Configure MLC type and DICOM image location. Picket-fence analysis supports Millennium 120, HD 120, Agility 160 and Synergy 80 geometries.
- Customize the organization logo and title icon. Choose personal Dark charcoal (default), White/silver or Crème themes.
- Toggle animated technical backgrounds, floating equations and theme-matched sketch intros, with reduced-motion and skip fallbacks.
- Preview and confirm administrator storage cleanup while protecting active files and retained evidence.

### Templates

- Publish golden monthly and annual workbooks; inherit independent linac-specific masters.
- Duplicate, edit, open, download, activate or deactivate linac templates. Master changes apply to future QA copies.
- Prepare marked workbooks: purple cells select tracked fields; red cells select section headings. Generate a separate copy with stable Excel names and marking fills removed.
- Use **Update Tracking Items** to review and retire or restore monthly fields and energies without rewriting existing QA or reports.

### QA workspace

- Organize workbooks on an interactive book shelf with custom labels, persistent empty books, seasonal monthly covers and newest-first QA cards.
- Create monthly or annual workbooks from active linac templates, retaining separate repeat runs with a QA period and run date.
- Open spreadsheets in desktop Excel, save directly, or open their folders on the hosting computer.
- Import historical monthly spreadsheets through a reviewed, content-based match, including shifted layouts and equivalent photon labels such as `6X` and `6 MV`.
- Preserve original imports, flag unresolved matches, normalize recognized legacy QA outcomes from Yes/No to Pass/Fail, and file accepted workbooks under the appropriate book and date folder.
- Rename books and manage confirmed deletions with ownership checks, impact previews and file-operation journals.

### DICOM analysis

- Recursively scan a selected image folder and process recognized tests in an isolated PyLinac worker.
- Analyze static picket fences at gantry 0°, 90°, 180° and 270°, optional rotational picket fences, CBCT, kV/MV image quality, light/radiation coincidence, field flatness/symmetry, DRGS and DRMLC.
- Select supported MLC and phantom models, including CatPhan 504/604; choices become shared defaults for that linac.
- Save a PDF beside the QA spreadsheet, together with analysis details and provenance. Missing, ambiguous and unsupported inputs remain explicit. Analysis does not write results into the workbook.

See [DICOM analysis](docs/DICOM_ANALYSIS.md) for equipment choices, runtime installation, classification and verification limits.

### Monthly trend reports

- Select an inclusive month range, test sections and individual runs. Repeat runs remain separate rather than being averaged.
- Default to a selected active monthly linac template's tracking list, with an explicit historical tracking option.
- Plot numeric measurements and present recorded outcomes in tables. Missing, blank and error values remain distinct.
- Show output axes with a visible `1.00` reference and two decimal places, photon energy as percentages with one decimal place, and electron energy offsets with two decimal places.
- Present compact month-by-energy tables, with three decimal places for output. Choose diagrams, detailed tables and diagnostics when printing; diagrams are selected by default.
- Freeze source workbooks and report selections so later spreadsheet or template edits do not change a saved report.

## Typical workflow

1. **Setting:** configure sites, linacs and user assignments.
2. **Templates:** prepare or publish a golden workbook, then inherit and customize a linac master.
3. **QA:** create a workbook from that master or import historical monthly workbooks; complete and save measurements in Excel.
4. **Analyze and review:** run DICOM analysis and generate monthly trend reports for selected runs and sections.

## Local operation

The current implementation targets a configured Windows computer with desktop Excel, the website Python environment and project-local PostgreSQL. DICOM analysis uses a separate PyLinac environment. These runtimes and local data are not included in Git; cloning the repository alone does not provision them.

On an already configured installation, start from the project directory:

```powershell
.\start.ps1
```

Open <http://127.0.0.1:8000/>. Startup starts PostgreSQL on loopback port 55432, applies migrations and starts Django without automatic reload. Administrators manage accounts and password resets in **Setting**. Never commit local credentials.

After stopping the website, stop the local database if needed:

```powershell
.\.venv\Scripts\python scripts/database.py stop
```

## Storage and backups

Working files live under project-local `AllSites`; retained historical evidence also uses the separate project-local `Archive` root.

```text
AllSites/
  GoldenTemplates/
  Logo/
  {Site}/{Linac}/
    LinacTemplates/
    {Book label}/
      Monthly_YYYY_MM_DD[_NoN]/
      Annual_YYYY_MM_DD[_NoN]/
Archive/
```

QA folders hold their workbook and associated DICOM artifacts. Imported monthly workbooks use `QA_YYYY_MM.xlsx`. Book labels organize storage; the tagged QA period controls trend inclusion.

Run a combined database/file backup and isolated restore verification:

```powershell
.\.venv\Scripts\python scripts/backup_verify.py
```

Save and close Excel files and finish active analysis jobs first. Restore the database and both storage roots as a matched set. GitHub stores code and documentation, not the database, workbooks, DICOM data, logos, credentials or local backups.

Confirmed QA deletion also removes affected reports and their dedicated sources, including reports created by other users. Confirmation previews show the impact. See [architecture](ARCHITECTURE.md) for lifecycle, archive and recovery rules.

## Development and documentation

Follow [AGENTS.md](AGENTS.md): approve requirements, architecture and plan before new implementation; implement one testable task at a time, verify it, maintain documentation and create Git checkpoints.

| Document | Purpose |
| --- | --- |
| [PRD.md](PRD.md) | Requirements, permissions and non-goals |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design, storage and integrity |
| [PLAN.md](PLAN.md) | Phased roadmap and acceptance criteria |
| [TASKS.md](TASKS.md) | Status and verification evidence |
| [CHANGELOG.md](CHANGELOG.md) | Meaningful changes and decisions |
| [Historical import](docs/HISTORICAL_IMPORT.md) | Matching, review and source preservation |
| [Tracking names](docs/TRACKING_NAMING_CONVENTION.md) | Stable workbook naming conventions |

Run application tests in the configured development environment:

```powershell
.\.venv\Scripts\python manage.py test qa --noinput
```

## Current boundaries

- Local evaluation prototype; clinical commissioning and acceptance remain required. No patient information is intended to be stored.
- Direct Excel, folder and PDF Open launch on the Windows hosting computer through the local workflow. Remote-client Excel integration, SharePoint and Active Directory are not implemented.
- Annual workbook creation and organization are supported; annual import, extraction and trending remain pending.
- Saved Excel results are read without server-side formula recalculation. Cached values do not establish formula freshness or clinical correctness; missing/error results are never inferred as zero or PASS.
- Working spreadsheets remain editable, without clinical approval locks or per-cell web auditing. Saved reports retain frozen evidence, subject to the explicitly confirmed deletion policy.
- DICOM classification and analysis require review of acquisition labels, phantom setup, overlays and warnings. Software checks and sample comparisons do not establish clinical acceptance for every machine or phantom.

## Demonstration production

Narration, shot lists, demo diagrams, recording reviews and editing scripts are maintained separately in the private [Linac_QA_Demo](https://github.com/blueice9191/Linac_QA_Demo) repository. Access requires permission. They are not needed to run this application; recordings and rendered videos remain local.
