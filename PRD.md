# Product requirements

Current scope reconciled December 3, 2026. Later dated requirements supersede earlier trial restrictions. The current feature overview is [README.md](README.md); historical verification belongs in TASKS.md, not new product claims.

Approved workbook-centered direction: November 18–20, 2026. The November 20 direct-file workflow supersedes the former return-upload/completion flow; historical decisions remain in CHANGELOG.md.

## Purpose and scope
Organize monthly and annual QA for approximately 30 linacs and 30–40 staff. Excel owns measurements, calculations, energies, baselines and instruments. The platform owns access, templates, QA copies, saved-result monthly trends and implemented local DICOM analysis. English UI; machine measurements and staff details only, no patient information. Local Windows pilot first, internal hosting later.

Navigation: **Setting → Templates → QA**.

## Setting and permissions
Setting contains Organization Logo with Name and Logo Icon slots above the site/linac/user lists, selected with radio controls sharing one preview/upload/removal interface. Administrators upload/replace a validated raster image or remove it with confirmation. Below the logo, each signed-in user chooses White/silver, Crème or Dark charcoal (default); the theme persists in their own profile across pages and logins. The named logo appears above sign-in; only Logo Icon appears beside the header title. Regular users see the logo without management controls.

| Operation | Administrator | Regular user |
|---|---|---|
| Add/edit/delete site | Yes | No |
| Add linac | Any active site | Own approved sites |
| Edit linac name/serial/MLC type | Any active linac | No |
| Edit DICOM Images Location | Any active linac | Assigned linacs within approved sites |
| Delete linac | Yes | No |
| Add/terminate/delete user, privilege/assignment changes | Yes | No |
| Edit user text/reset password | Any user | Self; own password change requires current password |
| Request assignments through Edit User | Immediate | Self; administrator approval required |
| Golden add/edit/duplicate/delete/publish prepared copy | Yes | No |
| Inherit golden / manage linac masters | All active linacs | Assigned linacs within approved sites |
| Create QA spreadsheet | Use regular account | Assigned sites AND linacs |
| Browse/Open QA | All active sites/linacs | Assigned sites AND linacs; primary-editor Open |
| Delete QA spreadsheet | Any, with confirmation | Own, with confirmation |
| Generate trends / delete report | All active linacs / own reports only | Assigned linacs / own reports only |

The directory lists active sites and users organization-wide; template/QA linac access remains assignment-scoped. Assignment pickers group all sites and their linacs. Pending requests never grant access; approval rechecks availability, account status and unchanged starting assignments. Creator gains assignment to a new linac at their own site. Termination/deletion preserves attribution and history; sites with active linacs cannot be deleted. Protect the last active administrator.

## Templates
Top section lists versioned monthly/annual golden files. Lower site/linac/template lists show authorized linacs and their inherited masters, with one shared Duplicate/Edit/Open/Download/confirmed Delete toolbar. Inherit copies exact bytes to a chosen linac; published master changes affect future tasks only. Open launches an editable linac master; users save in Excel. Saved master changes are captured as immutable snapshots before new QA copies or duplication, preserving earlier lineage. Edit changes text or publishes a replacement. Download serves the saved master through an authenticated application route with a friendly XLSX filename; disk paths are not public URLs.

Prepare marked workbook reads solid red FF0000 section headings and purple 7030A0 fields. Review concise labels and new field role/meaning/unit; exclude accidental selections. Generate a separate named copy, clear only marking fills and preserve formulas, values, text and native objects. Administrators can **Save as Golden Template**, prompted for name, frequency and change note; download remains available. Both prepared-workbook action buttons use the same background style.

Existing identities survive structural edits and section renumbering. New fields append never-used section suffixes; named headings use QA_Monthly_<section>_Label. The workbook carries its catalog and explicit section date/person references. Source files remain unchanged. Current reviewed copy: 219 fields and 27 label names; registry and provisional metadata: [docs/MONTHLY_MARKED_CATALOG.md](docs/MONTHLY_MARKED_CATALOG.md). Three accidental blank marks were excluded by user instruction. Legacy 193-field mappings remain available for old workbooks.

## QA
Administrators see a collapsed site tree beside the QA list; expanding a site reveals all its active linacs. Selecting a linac shows its workbooks and enables trends. Regular users choose an assigned linac, **Create QA Spreadsheet**, select monthly or annual linac master, date and label, then **Open** on the same screen. Excel opens the retained working copy on this hosting computer. Users save/resume directly in Excel; no download/upload/revision/completion screen. Selecting a linac presents its book shelf; opening a book shows its assigned QA pages, four across on desktop and two on narrow screens. Each book starts with 12 newest workbooks; More adds up to 12, retaining repeats and the book selection. Close Book on the left page hides the pages; clicking an open cover does not close it. Without a selected linac, the regular-user overview remains a list.

Each task retains source-master lineage, primary editor, frequency and tagged period derived from run date. Multiple tasks per month/day are independent. Monthly/annual labels describe actual record types, not generic page actions. File organization is defined in ARCHITECTURE.md.

Monthly trends filter inclusive From/To months, regardless of performer or section dates. Update workbook list after choosing months; all matching runs start checked. Uncheck individual workbooks to exclude them from this report only. The chosen/excluded IDs are frozen with the report; no permanent exclusion flag. Repeats stay separate, never averaged. Read the latest saved working bytes, excluding unchanged initial template copies; reject/flag invalid names, wrong machine, blanks/errors/missing caches and incompatible units/methods. Group numeric plots and outcome tables by workbook sections, retaining linked measurement date/person. Outdated setup notes are excluded. Each report freezes exact source bytes, catalog and extracted values; later Excel saves cannot alter it. Report creators, including admins, may delete their own report and its dedicated retained sources with confirmation.

## Confirmed QA deletion
A regular user may delete a QA task they created; admins may delete any task. Confirmation lists every dependent saved report, including other authors' reports. Deleting the task permanently removes its row, working file, associated archived task data, affected reports and their dedicated sources. Other QA working files, shared template history and audit entries remain. Recheck the affected-report list at submission; new reports require renewed review. Close an open workbook before deleting it; failure rolls back the database and restores staged files.

## Limits and later work
Direct Open is a local Windows/loopback feature. Remote Excel/SharePoint integration, annual extraction, authenticated second sign-off, clinical locking/correction rules, clinical DICOM acceptance, Active Directory and cross-machine comparisons remain pending. No full spreadsheet-to-web conversion or server-side Excel recalculation.

Excel Save does not prove calculation freshness or clinical correctness. No inferred clinical tolerances/PASS. Local working files remain editable and do not provide per-cell audit or accepted-file locking; reports retain snapshots. Source formula discrepancies require user review, not silent repair. Instruments/baselines are configured in Excel; any future calibration-warning extraction requires verified mappings (warn/allow use, yellow within a calendar month, red overdue).

Architecture: [ARCHITECTURE.md](ARCHITECTURE.md). Acceptance: [PLAN.md](PLAN.md). Evidence/status: [TASKS.md](TASKS.md). Source review: [docs/WORKBOOK_REVIEW.md](docs/WORKBOOK_REVIEW.md).

## November 21 — Apple-style interface, authorized
Rebuild the presentation with floating translucent navigation, system typography, grouped surfaces, responsive editors and interruptible spring feedback. Preserve Setting → Templates → QA, all three personal themes, visible workflow controls and existing permissions/confirmation rules. Respect reduced motion, reduced transparency and increased contrast. No backend/data/workbook behavior changes.


## Technical background and DICOM preparation
Default-on per-user technical background animation with all-theme visibility and motion-off setting. Optional per-linac DICOM root, local Windows folder picker; regular users edit only assigned site/linac DICOM roots, admin edits identity too. The initial folder-selection UI is superseded by the authorized November 25 processing section below. Each invocation retains a separate PDF; prior analysis outputs are not overwritten.

November 21 authorized refinement: fixed-origin lighthouse fan with widest aperture at mid-sweep; Dark charcoal default for new/unconfigured profiles and sign-in (saved choices preserved); uploaded organization logo beside the header target mark. Verified: fixed-target/aperture samples through both directions, logo loading, six theme/viewport layouts, reduced motion and charcoal sign-in default. 82 tests passed; existing saved choices preserved.

Setting branding has two independent admin-managed slots: Organization Logo with Name (login) and Logo Icon (header, between target and title). A radio selector switches one shared preview/upload/confirmed removal control set; regular users view only.

November 22 authorized: MLC type metadata with Millennium 120 MLC, HD 120 MLC, Dual-Stack MLC, Other. Existing unconfigured machines remain unspecified; follow identity edit permissions (admin edits, assigned users may choose on creation). Decorative target shifts left 44 SVG units; add five requested physics equations.

Authorized year-shelf QA presentation: selected linac initially shows default year books, with additional persistent custom-labeled books supported. Open a book to expand its separate page-card grid and use Close Book to collapse it (four desktop columns); annual labels Annual, monthly labels month abbreviation, repeats retained. Details/actions reveal on hover, keyboard focus or touch disclosure. Rename Open Spreadsheet and add primary-editor/admin Open Folder. Existing delete confirmation and 12-at-a-time More preserved within a book.

November 22 book-management follow-up authorized: books have unique per-linac custom labels (default current year), including multiple books for one calendar year; labels do not change QA reporting periods. Two-page open book hides spine, shows existing info left and file count/creation menu right. Add Monthly/Annual asks month/year and run date; one active matching master is automatic, multiple require selection. Current regular-account creation rule remains; admin can manage books/browse but uses regular account for QA creation. Horizontal-only shelf overflow.

Book edge labels must be unique for that linac (case-insensitive) and valid Windows folder names. Add new Book previews the label before saving and defaults to the current year; it persists even with no QA files. The open spread hides its spine: left page identifies the collection, right page shows file count and Add new Monthly/Annual. A stationary Add QA button supports touch/keyboard alongside hover. Monthly asks QA month/run date; annual asks QA year/run date; dates must match the selected reporting period. Multiple active templates require an explicit selection; none directs the user to Templates. Source-copy and dated folder creation remain transactional.

November 22 follow-up authorized: thick two-page books with page edges; left-page hover/focus/touch menu is the only place to Close Book (clicking the open cover no longer closes). Admins/book creators may rename; creator deletion allowed only if every contained QA is theirs. Renames require unique valid labels and move the whole folder, warning on open files. Confirmed deletion removes all book subfolders/files plus dependent QA/report sources under existing cascade policy. Regular QA defaults to first assigned linac in current list order. Linac templates have independent activated/deactivated state; inherited templates default activated, inactive copies stay visible/editable but cannot start new QA.

Book lifecycle: admins and book creators may edit; a regular creator may delete only if every contained QA belongs to them. Other assigned staff can view/add QA but cannot manage another creator’s book. Edit updates the unique label, folder and live workbook paths with revision checks and open-file warnings; frozen report evidence stays unchanged. Delete requires a fresh impact confirmation covering all nested/unmanaged files, QA records and dependent reports/sources (including other authors); unrelated books/configuration history and offline backups remain. Changed contents require a new unchecked confirmation. If committed file cleanup cannot complete, show an administrator-action warning rather than claiming erasure.

November 25 authorized standalone DICOM feasibility assessment: inspect supplied scripts and local sample files, identify test inputs from metadata/image evidence, run PyLinac where justified and produce a review PDF. No platform integration, clinical acceptance or automatic machine/MLC assumptions.

## Authorized DICOM processing - November 25
DICOM Analysis lets the primary editor/admin choose one recursive local image folder, MLC geometry (initially linac type), MV/kV/light-radiation/CBCT phantoms. Choices persist per linac across users after OK, separate from machine identity. Defaults: QC-3, QC-kV, FC-2, CatPhan604; Millennium120, HD120, Agility160 (80 pairs × 5 mm) and Synergy80 (40 pairs × 10 mm) selectable; unsupported identities require an explicit supported selection, never a geometry fallback. Other light/radiation is explicitly unsupported. Missing tests including rotational PF are not failures. Dispatch supported PF, CBCT, planar IQ, FC-2, field profiles, DRGS/DRMLC; ambiguous inputs are reported, not guessed. Save a new PDF beside QA.xlsx and open locally after completion; retain prior outputs, parameters, warnings and hashes. No spreadsheet writes or clinical acceptance. Existing site/linac and primary-editor/admin, local-host rules apply.

## Login intro trial - authorized November 26
On initial anonymous login entry, play only the approved Scene2 transparent edge animation centered over the existing technical background, with all four edges feathered. At completion fade it out, then reveal the existing sign-in panel. Once per tab session; invalid login responses stay immediately usable. Skip, reduced motion, disabled motion, no JavaScript, unsupported/failed media and bounded loading fallback must leave sign-in accessible. This single-scene trial is superseded by the four-scene pool below; its accessibility and failure safeguards remain required.

## Theme-matched intro and brand replay - November 26
Generate separate Scene2 alpha videos matching each existing technical-background palette/brightness. Logo/title links replay the intro every time, bypassing the automatic once-per-tab gate. Preserve signed-in identity/theme; after replay show Continue to QA rather than requiring reauthentication. Anonymous replay returns to sign-in. Existing skip/accessibility/error safeguards remain.

## Four-scene intro pool - authorized November 26
Process the remaining three source scenes with the approved edge extraction and three theme palettes/alpha gains. Initial entry and each explicit logo replay choose one of all four scenes at random, requesting only its current-theme asset. Preserve feathering, sequential reveal, signed-in continuation, access fallbacks and once-per-tab automatic behavior; independent random draws may repeat.

## Historical monthly import - authorized November 27
Import Spreadsheet appears beside Add new Book for the selected linac; follows existing assigned regular-account QA creation permissions. Multiple .xlsx uploads are matched to a selected active monthly linac template (automatic if one). Layout/sheet names may differ: preserve valid stable names first, propose only evidence-based label/header matches, leave missing/ambiguous fields unnamed, and require a visible editable review of bindings and output-sheet date. Retain measurements/formulas/native workbook parts and the original bytes; do not infer PASS or recalculate. Confirmed imports use output date as QA/run month/date, reuse/create the numeric year book and normal Monthly_YYYY_MM_DD[_NoN] folder, and appear on the shelf/trend picker immediately. Annual/legacy .xls import remains out of scope.

November 27 follow-up: historical import treats case/spacing and X/MV notation as aliases for the same photon energy, preserving conventional/FFF distinctions. QA files within books sort newest run date first; monthly covers use Northern Hemisphere seasonal colors. Administrator cleanup is implemented under the approved storage-cleanup rules below; referenced history is archived rather than purged.

## Storage cleanup — approved November 27
Admin cleanup should separate active workspace from retained evidence and leave only current golden versions in the active GoldenTemplates folder. Approved scope and confirmation rules: [storage cleanup proposal](docs/STORAGE_CLEANUP_PROPOSAL.md). No referenced-history purge is authorized by this proposal.

Approved cleanup details: preview archives retained history/preparation files, deleted/superseded golden versions, and the four user-identified retired verification sites (including their QA workbooks and extra files). Active golden templates, active sites/linacs and unknown files elsewhere are protected. Only unreferenced interrupted .writing files older than 24 hours under template folders qualify for permanent temporary-file cleanup. No referenced history is purged.

## Authorized legacy-label normalization — November 27
All historical monthly imports, including pending previews, use cm for recognized ODI Mechanical Test/Optical Distance Location headings and Pass/Fail for identified QA outcomes. Preserve calibration-due/configuration flags, numeric data and criteria; retain exact original uploads and frozen reports. Review shows the corrections. Existing source plans remain immutable; pending previews are derived again using the current normalization policy.

November 27 cancellation follow-up: Cancel import discards only unprocessed preview records and their retained upload copies, with audit history. Completed imports/QA/frozen sources remain protected. Browser Back or closing a tab is not an explicit cancel and does not trigger deletion.

November 27 outcome-matching fix: result words do not establish cell identity. An unmatched recorded outcome may be proposed from a unique local formula dependency on already matched numeric measurements in the same identified test section, with axis and dependency-count checks. Multiple candidates remain unresolved; original criteria are retained.

November 27 content-table matching authorized: match worksheet/test tables by role (current, baseline, difference), quantity headers and beam/setup identifiers. Row/column changes, row reordering and extra retired energies must not alter identity. Distinguish FFF/conventional/electron beams, PDD ratio versus shift/difference and EDW wedge/angle configurations. Preserve ambiguity rather than guessing. Equivalent old energy-check table banners may be proposed as section-label sources, with explicit wording review.

November 29 authorized heading insertion: if a template section label is truly absent in an existing source worksheet, copy its exact text into a new QA Section Labels tab in the imported copy and link the stable label name. Preserve existing/ambiguous headings, source uploads, measurements and formulas. Show inserted labels in review; do not fabricate absent worksheets or results.

## Five equation animations — approved
Add five source-video equation/illustration panels to existing decorative floating elements, with transparent backgrounds, theme-matched appearance, silent playback and existing motion/accessibility rules. Approved scope: docs/PHYSICS_BACKGROUND_PLAN.md.

## Trend presentation and selective printing — approved November 30
Output measurement axes always include an explicit 1.00 tick and use two decimals. Photon PDD ratio axes display percentages with one decimal; electron energy offset axes use two decimals. These are presentation changes only; keep full stored precision and existing metric/method distinctions.
Print Report opens options: diagrams (selected by default), detailed results tables (including recorded outcomes), section date/person attribution, issues/incomplete evidence, and source/provenance details (all initially unselected). Show a warning when diagrams-only omits outcome-only sections; never invent charts or infer outcomes. Preserve minimal report identity/range/selection caveat on printouts. Browser print/Save as PDF remains the output mechanism.
Output and energy result tables use MM_YYYY rows and energy columns, separated by metric/unit/method as needed; repeat runs remain distinct with a short run label. Omit stable cell IDs from these compact tables; retain source evidence and missing/error states. All other sections keep their existing table semantics. Approved November 30; presentation only.

## Linac tracking review — approved November 30
User authorized Update Tracking Items immediately after Open on the selected linac template. Review the saved editable master, registered fields by section/energy, active/retired selection and broken/error evidence; confirm selection with a reason. Retiring is explicit, never inferred from blank/error/broken references. Preserve shared attribution and stable IDs, prior versions and existing QA/report history. Newly named fields without reviewed metric/type/unit metadata remain excluded and point to marked-workbook preparation rather than guessed definitions. Compact output/energy tables omit workbook filenames; repeated month rows remain separate.

## Current-template report selection — approved November 30
New trend reports default to Use current linac template tracking selection. A single active monthly template is preselected; multiple active templates require an explicit choice. Historical workbook tracking remains an explicit alternative. Current selection excludes retired/unselected fields from newly generated reports, not just future QA copies. Preserve old workbook/report bytes and original field semantics. Report identity discloses selection mode/template revision; never silently fall back when current configuration is unavailable.

November 30 report-form layout approved: default to E Output Measurements when available; top and bottom Update workbook list/Generate trend report actions, left-aligned current-tracking option below top actions, and side-by-side From/To month fields. Preserve field validation and report selection semantics.

Output precision refinement approved: normalized-output tables use three decimal places (e.g. 1.012); output chart Y-axis labels remain two decimals and include 1.00. Stored precision is unchanged.

November 30 MLC extension approved: Setting MLC choices insert Agility 160 MLC and Synergy 80 MLC after HD120, before Dual-Stack. DICOM PF supports Agility (80 opposing pairs, 5 mm each) and requested Synergy80 layout (40 opposing pairs, 10 mm each), both static and rotational. Preserve permissions/shared defaults/thresholds; no implied clinical commissioning.
