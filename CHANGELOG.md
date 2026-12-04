# Changelog and decisions

## December 3, 2026 — Separate private demo repository

Moved 47 demo-production documents, diagrams, reviews and scripts to the private [Linac_QA_Demo](https://github.com/blueice9191/Linac_QA_Demo) repository after exact hash checks and verified publication. Main-project references now point there. Application code, database migrations and website assets are unchanged; generated media and local inputs remain local. Existing main-repository Git history is retained.

## December 3, 2026 — Documentation reconciliation and repository backup

- Refreshed README and core document summaries for historical imports, tracking selection, monthly reporting, DICOM integration, storage archives, shelf fixes and completed demo delivery.
- Marked superseded trial and production-stage notes as historical; retained original verification evidence and genuine pending limitations.
- Documentation-only reconciliation; no application, clinical data, workbook or configuration changes. Git backup includes tracked code/documentation; local data, credentials, generated media and backups remain excluded.

## November 29, 2026 - Copy missing section headings during import
- Missing template titles now appear in an additive QA Section Labels tab and receive their stable label names. Safe existing named blank title cells are filled in place; existing/ambiguous headings and measurements stay intact. Preview shows copied destinations.
- Deterministic preparation retains original uploads and records copied text/template/destination provenance. Verified 147 regression tests, 21 final focused tests, read-only sample/native Excel and paired restore. November sample gained the missing VisionRT title only; no measurement/result was fabricated.

## November 27, 2026 - Match energy QA by table content
- Added role/quantity/beam/setup table matching ahead of legacy heuristics. Supports inserted/deleted/reordered rows and moved columns, separates baseline/current/difference and photon/FFF/electron identities, and uses numeric EDW energy with wedge/angle identifiers. Ambiguity blocks coordinate fallback.
- November source verified read-only: D 36/36, E 19/19, F 20/20, G 7/7; overall 221/234. Checked 127 expected references, browser D/E/F/G bindings and native-part preservation. All 141 tests passed; paired restore verified. No live import or workbook modification.

## November 27, 2026 - Match formula-linked mechanical outcomes
- Fixed the location-matching failure after Yes/No normalization: result rows can now follow already matched measurements through a unique same-section formula dependency, with axis/count/collision safeguards and shared-formula support. No matching by the result word alone.
- November example verified read-only: all 69 mechanical tracked names match expected cells, recovering 18 outcomes; overall 159/234. Source/template bytes unchanged, no live import performed. Other unresolved structures remain explicitly pending.

## November 27, 2026 - Discard canceled import previews
- Added Cancel import at both ends of review. Owner/admin-scoped CSRF POST discards only unfinished source records/files, bypasses incomplete form validation, serializes against import completion, and retains audit history. Completed imports stay protected.
- Canceled the user-requested batch: 11 previews/upload copies removed; zero pending previews remain. Original spreadsheets remain untouched. Journal rollback and partial-batch completed-source protection tested.

## November 27, 2026 - Automatic legacy import labels
- Applied user-authorized ODI cm headings and QA Yes/No → Pass/Fail normalization to all pending and future historical imports, including formula output strings and matching conditional-format text. Retained original uploads, calibration flags, numeric criteria, missing/error states and native objects.
- Review exposes corrections and rejects stale pre-policy forms. Completed import manifests preserve raw/normalized hashes, cell/formula changes and policy version.
- Verified all 11 live pending previews without changing source bytes or completing live imports. No completed historical imports existed to backfill. Tests/native/browser/paired-restore evidence: docs/HISTORICAL_IMPORT.md.

## November 27, 2026 - Approved storage archive and admin cleanup
- Separated operational AllSites files from retained Archive evidence through immutable location aliases; historical source rows, bytes, hashes and inheritance remain intact. Golden deletion/replacement now archives old versions after commit.
- Added admin-only Settings cleanup preview/confirmation, stale-plan/hash/open-file guards, audit history and rollback-safe copying. Protected active/unknown files; only old, unreferenced platform .writing files qualify for erasure.
- Updated QA/DICOM deletion, retry guards and combined-root backup/restore. Applied cleanup archived 53 files, protected 12 active files, and left only the two current golden versions in GoldenTemplates. 127 regression tests passed; final focused cleanup/retry checks passed. All 56 retained hashes and the paired 36-table/65-file restore verified. Evidence: docs/STORAGE_CLEANUP_PROPOSAL.md.

## November 27, 2026 - Imported workbook filenames
- New historical imports use QA_YYYY_MM.xlsx from the confirmed QA month, retaining separate folders for repeat runs. Existing files and ordinary new-template copies retain their names. Folder reservations check any existing QA filename. All 17 focused import/workbook tests passed.

## November 27, 2026 - Photon aliases and seasonal QA shelf
- Historical name matching recognizes case/spacing/X/MV variants of each photon energy, while keeping FFF and conventional beams distinct. Existing matching ambiguity safeguards remain. Source cell text is unchanged. Existing imports/reports are not silently rewritten.
- QA spreadsheets within a book sort newest run date first, with creation time/id as ties. Monthly covers use spring green, summer gold, autumn copper and winter blue based on the tagged month. Annual covers are unchanged.
- Admin cleanup requested; examples needed because verification-named XLSX files can be referenced immutable history, not disposable temporary files.

## November 27, 2026 - Historical monthly spreadsheet import
- Added Import Spreadsheet beside Add new Book for assigned regular users. Select an active monthly linac template and multiple older .xlsx files; review proposed names, units/method metadata, original formulas and output dates before filing. Renamed/shifted layouts use label/header evidence; unresolved matches stay unnamed.
- Retained exact originals and immutable import plans/provenance. Prepared copies change only name/catalog package parts; year books and repeat-safe monthly folders are created atomically. Imported saved results are immediately eligible for existing trends.
- Integrated source cleanup with confirmed QA/book deletion and paired backups. Verified focused tests, browser desktop/mobile flow, native Excel bindings and isolated backup restoration; details and limits in docs/HISTORICAL_IMPORT.md. No GitHub push requested.

## November 26, 2026 - Four-scene randomized intro
- Processed the remaining three source scenes into nine transparent, theme-calibrated VP9 assets, retaining approved Scene2 renders. All new decodes/alpha and unchanged source hashes verified. Reproducible builder added; raw footage/intermediates remain ignored.
- Shared stage now contains all 12 full static URLs. Each initial entry/logo replay randomly chooses a scene and loads only its current-theme file. Centering, four-edge feathering, sequential reveal and authentication/theme rules remain. Watchdog extended to 12 seconds for the longer clips.
- Browser checked every scene/theme selection, each scene natural completion, mobile scenes, replay/skip and fallbacks. 108 tests passed; combined restore verified 34 tables/59 files. See docs/LOGIN_INTRO.md for evidence.

## November 26, 2026 - Theme-matched sketches and logo replay
- Replaced the bright blue Scene2 asset with three palette/alpha-calibrated transparent variants. Charcoal, silver and creme now use the same RGB as their technical background and substantially reduced opacity; only the current asset downloads (~1 MB).
- Header logo/title replays via /intro/ every click. Signed-in users keep their theme/session and continue to QA afterward; anonymous users return to explicit-replay sign-in. Session replay bypass does not disable reduced-motion/error/no-JS safeguards.
- Added routing/session/preference tests and real-browser checks of three theme assets, repeated clicks, playback completion/return, mobile and fallback behavior. Source frames and generated review evidence remain local. See docs/LOGIN_INTRO.md.

## November 26, 2026 - Scene2 login intro trial
- Integrated the user-reviewed transparent linac edge clip, centered with four-sided feathering above the existing technical background. Playback ends with a sequential image fade-out/sign-in fade-in. Only Scene2 is enabled; random four-scene selection remains pending.
- Intro runs once per tab session. Skip/Escape, reduced motion, no JavaScript, unsupported alpha, load/decoder errors and a separate watchdog preserve access. Failed logins do not replay; normal logo/authentication form and background remain intact.
- Tracked the selected production WebM asset with provenance; original footage and build outputs remain local/ignored. No schema or user-configuration changes.

## November 25, 2026 - DICOM processing in QA
- Added equipment/folder dialog with per-linac defaults shared across users, initial MLC from Setting, revision checks and actor-bound expiring folder selections.
- Background isolated PyLinac worker recursively classifies image exports and dispatches PF/VMAT/field/CBCT and selectable imaging phantoms. Missing rotational PF is optional; ambiguous inputs and Other light/radiation remain explicit. Each invocation keeps JSON/overlays and a new hash-checked PDF beside QA.xlsx; completion opens it locally with manual Open/download fallback. No workbook writes.
- Running jobs block QA/book deletion and book rename. Retained artifacts follow book moves, join confirmed QA/book deletion through the rollback journal and are included in combined backup/restore. New analyses invalidate stale QA-delete confirmation.
- 104 tests passed; native PDF-lock rollback and fixture cleanup verified. Combined DICOM backup restored 34 tables/112 files, final cleaned state 34 tables/59 files.
- Sample end-to-end: two invocations, 20 computed jobs each, 4,065 numerical values match standalone results within 1e-9. Desktop/mobile browser and PDF reviewed; known kV MTF warning retained. See docs/DICOM_ANALYSIS.md for measured checks and remaining limitations.

## November 25, 2026 - Standalone DICOM feasibility
- Added isolated read-only inventory, PyLinac analysis, numerical verification and PDF scripts; no application/database changes. Python 3.13.7/PyLinac 3.50.0 completed all 20 requested sample analysis jobs.
- User confirmed Millennium120, CatPhan604, QC-3, QC kV-1 and FC-2. Retained diagnostic overlays, exact dependencies and source provenance locally; all 110 source hashes unchanged. Independent VMAT arithmetic matched.
- First kV MTF is non-monotonic and requires review; out-of-range MTF remains null. Clinical acceptance and full light-edge congruence are not asserted. Source data/reference scripts/environments/results excluded from Git. See docs/DICOM_PILOT.md.

## November 22, 2026 — Thick books, explicit lifecycle and template activation
- Added visible right-side page thickness/cover depth and first-page number. Left-page hover/focus/touch menu supplies Close/Edit/Delete; open-cover clicks no longer close. Regular QA now defaults to the first permitted linac.
- Creator/admin rename moves the folder, updates live paths/revisions, guards unique labels/open files and restores old locations on failure. Creator deletion is restricted to books containing only their QA; admins may delete any scoped book. Confirmation includes full nested/unmanaged tree, QA and dependent reports/sources. One file journal restores failed purges; committed cleanup failures are warned and safely retryable. Frozen evidence survives rename; unrelated configuration/history survives deletion.
- Linac templates default activated and show status/toggle. Inactive templates remain manageable but cannot be selected or posted directly for new QA. Changes are revision-checked and audited; existing workbooks and versions stay unchanged.
- 97 tests passed, including mixed ownership, report cascades, readonly/nested files, stale reconfirmation, busy/audit rollback and retry. Browser verified themes/sizes, activation/picker, explicit close, keyboard/touch/no-JS, native locked rename then successful retry, and confirmed whole-book deletion preserving siblings. Synthetic fixtures retired; final backup restored 33 tables/57 files with directory/mtime verification.

## November 22, 2026 — Persistent books, two-page actions and book-level folders
- Shelf now scrolls horizontally only, with centered two-page spreads and hidden open spines. Right page shows count and hover/keyboard/touch Monthly/Annual menu; a stationary touch target avoids accidental selection.
- Added persistent empty books with unique per-linac custom edge labels, current-year default and duplicate-label validation. Labels do not alter QA reporting periods. Date dialogs automatically choose one active matching master; multiple require an explicit choice. Current regular-account QA creation rule remains.
- New dated QA folders live under the book label. Migrated five existing working folders after verified backup, preserving hashes/mtime, exact rollback copies and frozen report/source/template/archive evidence. New backups preserve empty book directories and verify modification times.
- 90 tests passed; isolated pre-book upgrade, nine theme/size layouts, crowded horizontal shelf, custom-book Monthly/Annual/multiple-source creation, keyboard/touch/no-JS/reduced motion/history and native folder Open verified. Synthetic records cleaned/retired. Final restore matched 33 tables/53 files; clinical workbook values and live branding/preferences unchanged.

## November 22, 2026 — Year-book QA shelf
- Selected linacs now show physical year books grouped by tagged QA period. Opening a book pushes neighboring volumes aside with interruptible springs and reveals monthly/annual page icons below; selecting it again closes the collection. Repeats remain separate, with four desktop columns, two mobile columns and year-scoped More paging. No external VHS artwork or libraries used.
- Hover, keyboard focus or touch exposes creation/editor details and permitted Open Spreadsheet, Open Folder, DICOM Analysis and confirmed Delete actions. Progressive server links work without JavaScript; stale fetches cannot replace newer year selections. Existing confirmation/cascade rules remain intact.
- Added CSRF-protected primary-editor/admin folder opening, deriving the retained working parent on the local Windows host. No client-controlled folder path or remote launch. QA Open/Delete redirects retain the tagged year.
- 86 tests passed; browser verified roles, nine theme/width layouts, motion interruption, close/reset, paging, touch/keyboard/reduced-motion and no-JS fallback. Native Explorer opened the synthetic folder. Layout inspection passed with intentional book/background allowances. Test QA removed and fixtures retired; live data unchanged. Restore matched 32 tables/48 files; no schema change.

## November 22, 2026 — MLC metadata and expanded scientific background
- Added MLC type after serial number in Add/Edit Linac: Millennium 120 MLC, HD 120 MLC, Dual-Stack MLC, Other. Existing records remain unspecified; admin edits existing identity metadata, regular users retain DICOM-only edits. Choices persist in revision-checked audit snapshots; no analysis method inferred.
- Shifted the stationary target left by its 44-unit circle diameter without changing beam angles. Added Schrödinger, Newton, Euler–Lagrange, wave and gravitation equations in native MathML, with the Hamiltonian operator correctly typeset. Expanded randomized equation selection while retaining two-decimal numeric values.
- 84 tests and clean schema check passed; browser reviewed dropdown ordering/mobile layout and all nine equations. Backup/restore matched 32 tables/44 files. Live branding, profiles and workbooks untouched; code checkpoint local.

## November 21, 2026 — Separate named logo and header icon
- Renamed the existing slot Organization Logo with Name and added independent Logo Icon. Radio selection shares one preview/upload/confirmed removal control set; both slots retain admin-only writes, sanitized raster validation, independent revision checks and audit records under Logo.
- Login keeps the existing named image. Header uses only the new icon slot between the target and QA Platform; no placeholder image is copied from live branding.
- 83 tests, desktop/phone radio-control review and 32-table/43-file backup restoration passed. Live branding unchanged; no schema migration.

## November 21, 2026 — Drifting mathematical background
- Added native typeset π/e constants, E = mc², Euler identity and randomized two-decimal values from 0.00 to 100.00. Randomized slow upward/sideways paths and recurring bottom arrivals share the existing background switch and theme colors.
- Capped population, expired-node cleanup, hidden-tab pause and reduced-motion stationary fallback. Browser verified formatting/range, movement/arrivals, cleanup, simulated visibility pause and three-theme desktop/phone layouts. No dependency, data or QA calculation changes.

## November 21, 2026 — Lower login sweep aim
- Shifted lighthouse angles down by 13 degrees, keeping the target fixed. Refreshed browser geometry confirms the rightward beam crosses the login panel upper third at desktop reference size; presentation only.

## November 21, 2026 — Restore left target and fade waveforms
- Restored the target to its previous left-side anchor without changing upward sweep angles. Added a fixed waveform fade ending before the right scan line, so traveling signals disappear rather than crossing into the detector area. Browser anchor/mask/reduced-motion checks and visual review passed; presentation only.

## November 21, 2026 — Upward lighthouse projection
- Reoriented the fan upward from a stationary lower-center origin, sweeping across the upper field rather than the bottom. Preserved aperture timing, themes and motion controls. Browser samples through a full return cycle verified upward direction, fixed target and reduced-motion fallback. Presentation only.

## November 21, 2026 — Lighthouse sweep, charcoal default and header logo
- Fixed the beam target and animated only its fan direction/aperture: narrow at left/right, widest at the center, with symmetric return. Existing background toggle and reduced-motion behavior retained.
- Dark charcoal now defaults for sign-in and unconfigured/new profiles; saved personal choices remain unchanged. Added the current uploaded organization logo between the target icon and header name.
- 82 tests passed. Browser sampled fixed target and aperture at both endpoints/midpoints through a full cycle; logo loading, three-theme desktop/mobile layouts, reduced motion and sign-in default verified. Backup/restore matched 32 tables/43 files.

## November 21, 2026 — Clearer technical background motion
- Replaced small beam/wave drift with a broad sweeping beam and continuous left-to-right waveform travel. Added a lower-right detector lattice with a moving scan plane; retained the rotating circle, saved off switch and reduced-motion/print handling.
- Browser samples confirmed movement in all four groups, six theme/width layouts had no page overflow, and reduced motion stopped every animation. Presentation-only; no database or workbook changes.

## November 21, 2026 — Precision background and DICOM preparation
- Added slow metrology rings, beam lines, ruler/grid and signal curves using native SVG/CSS; default-on, saved per-user Setting toggle, all three themes, reduced-motion freeze and print exclusion.
- Added optional per-linac DICOM Images Location, local Windows folder chooser, revision checks and audited edits. Regular users may change only the root of assigned site/linacs; linac identity edits now require admin.
- QA rows offer DICOM Analysis between Open/Delete for primary editors/admins. Native folder browsing starts at the configured root or AllSites; multiple preview selections can be added/removed. No image processing, stored jobs/results or report modifications yet; future merges must ask before replacement.
- Verified 82 tests, responsive theme/motion/dialog browser cases, native chooser open/cancel and 32-table/43-file backup restoration. Original workbooks and live preferences/branding unchanged.

## November 21, 2026 — Apple-style interface
- Rebuilt the presentation with system typography, floating translucent navigation, grouped settings, theme previews and consistent controls across Setting, Templates, QA and sign-in. All three personal themes and existing server permissions/workflows remain intact.
- Added native, interruptible press/navigation springs and directly draggable mobile editor sheets. Keyboard/Cancel/Escape, focus return and dirty-form protection remain available; reduced-motion, solid-material, contrast and print fallbacks included. No animation dependency added.
- Verified 79 regression tests, both roles, three widths/themes, theme persistence on an isolated account, modal motion/focus/dirty guards and report print output. Final layout inspector has no failures with the intentional system-font exception; compact secondary-text warning retained. Synthetic records retired; no live workbook/branding/preference changes. Combined restore verified 32 tables/42 managed files. Local Chromium checked; remote Excel and clinical acceptance remain outside this interface slice.

## November 20, 2026 — Personal themes, editable masters and QA/report controls
- Added per-user White/silver, Crème and Dark charcoal themes below the logo, preserving other users' preferences and live branding. Prepared Download/Save as Golden Template buttons now share a background.
- Corrected storage to the website project's AllSites directory; verified every one of 51 sibling files and moved the old sibling into project-local rollback storage. Whole directory is Git-ignored and remains behind authorized application file routes.
- Linac master toolbar now has Duplicate/Edit/Open/Download/Delete, without row-level Download links. Mutable Excel masters capture immutable saved versions before new QA/duplication; explicit replacements retain old bytes and use a new working path. Added nested rollback tracking and historical upgrade compatibility.
- QA lists load 12 newest at a time. Admins browse folded sites/linacs, Open all QA and may delete any task; regular users delete their own tasks. Creator-only direct report deletion and per-report workbook inclusion checklists added.
- User explicitly chose QA deletion to purge dependent reports/sources, including reports by others. Confirmation previews/rechecks impact; transactions and a staged-file journal restore data/files on failure. Immutable updates/template/audit history remain protected; scoped deletion guard allows the authorized purge. Existing offline backups are not rewritten.
- Verified 79 tests, full historical upgrade, native saved master 0.85 → new QA lineage, saved QA 0.91 → selected report, owner deletion/admin cross-author cascade and three-width theme/admin/report layouts. Synthetic records removed/retired; live themes/logo/QA contents untouched. Backup restore verified 32 tables and 55 managed files.

## November 20, 2026 — Local Excel organizer and AllSites storage
- Renamed pages/navigation to Setting, Templates, QA. QA uses generic creation labels and monthly/annual masters; administrators see a regular-account reminder without machine/QA data.
- Added AllSites/GoldenTemplates, site/linac/LinacTemplates, Logo and independent dated Monthly/Annual task folders with same-day suffixes. Copied/verified all retained bytes, preserved rollback originals and added a tested automatic upgrade path.
- Replaced return-upload/completion screens with same-page Create QA Spreadsheet/Open and direct local desktop Excel Save. Open is CSRF-protected, loopback/Windows-only, assignment-scoped and primary-editor-only. Remote-client integration remains pending.
- Removed four upload/revision/mapping/completion tables and obsolete permissions after exact immutable archival; prior report/audit payloads and authorized source links preserved. New reports freeze saved working bytes/catalog/results; unchanged initial copies are excluded.
- Prepared outputs now offer administrator Save as Golden Template with metadata prompt and exact-byte publishing. Added validated raster logo management, confirmation/revision checks and sign-in branding under Logo.
- Verified 67 tests and clean schema, isolated full upgrade, exact comparison of 20 archived rows, browser role/publication/branding checks, three-width/print review and native Excel Open/Save-to-report value 0.75. Synthetic records retired. Current live organization logo preserved after overlapping user updates during testing.
- Combined backup/restore verified 31 tables/44 managed files. Code/docs checkpoint is local; generated files/credentials/backups remain outside Git. Annual extraction, SharePoint, clinical locking and DICOM remain pending.

## November 20, 2026 — Color-marked template preparation and workbook-specific sections
- Added Templates → Prepare marked workbook: owner-scoped XLSX upload, merged-aware red-heading/purple-field scan, editable concise section labels and new-field metadata, accidental-mark exclusions and retained authenticated download. Golden/master publishing remains an explicit Add/Edit operation.
- Preserve existing names through section renumbering, append new identities and create QA_Monthly_<section>_Label names. Clear only explicit marking fills; full text, values/formulas/caches and unrelated native parts remain intact. A standard Excel Custom XML part carries each workbook’s catalog; native save/reopen/re-preparation preserves it.
- Import reads the embedded catalog and current named headings, with legacy fallback for older workbooks. Section choices are specific to the linac’s retained catalogs; prior immutable imports/reports remain unchanged. Unsupported/malformed metadata is rejected; unknown meanings/units remain reviewable.
- Processed the supplied update into a separate local copy: 27 section labels, 219 tracked fields (193 existing + 26 new). User confirmed ISOCal C5, Image QA C3 and VisionRT C5 were accidental and excluded. Current bindings are in docs/MONTHLY_MARKED_CATALOG.md/json; old catalog remains a legacy reference.
- Native Excel resolved all 246 names, marking fills cleared, worksheet/object counts retained, Custom XML survived save/reopen, and 12 affected sheet renderings were reviewed. Source and prepared hashes verified; combined backup restored 32 tables and 18 retained workbook files. Browser upload/review/exclusion/download checks passed.
- 72 full-suite tests passed, including nine preparation cases. Reviewed labels survive description-only edits; repurposed section meanings require metadata review and stay separate from old trend semantics. Reopened preparation reviews retain prior field exclusions.

## November 19, 2026 — Printable monthly trend reports
- Completed task 4: Trend report action on Machines & QA, inclusive month range and section picker, compatible numeric plots grouped by section/energy, recorded-outcome tables, section attribution, source links and issue summaries. Repeated runs remain individual observations; missing/error fields are gaps, never zero/PASS.
- Immutable report snapshots retain exact completion/import/mapping/workbook sources. Later uploads/completions do not change prior report data. Tables batch four run columns for print; plot axes span the chosen month range and mobile plots support horizontal detail scrolling.
- Verified 63 tests, native Excel agreement for all 193 selected source values, browser rendering of all 19 sections and a two-period synthetic trial with two November repeats. Desktop/tablet/mobile and print checked; final restore verified 30 tables/16 file revisions. Temporary trial directory records retired, history preserved. No source workbook edits or GitHub push.
- Remaining boundaries: saved-cache freshness and workbook semantic changes need human review; completion is not clinical PASS/locking. Annual extraction, SharePoint and DICOM remain separate scope.

## November 19, 2026 — Completed monthly trend sources
- Implemented task 3: explicit primary-editor/admin completion selects one returned/imported revision per run. New drafts do not replace completed sources; new completions retain previous immutable records. Acknowledgement/reason, stale-revision checks and identity mismatch blocking apply.
- Monthly dataset includes every completed run within inclusive QA-month bounds, independent of performer and section measurement dates. Repeats remain separate, revisions never double-count. Four focused dataset/history tests and negative/positive browser completion checks passed.

## November 19, 2026 — Named monthly import preview
- Implemented task 2: revision-bound named saved-value extraction, immutable catalog/import snapshots, grouped value/status/context previews and explicit missing/cache/error/name/identity diagnostics. Source files are never recalculated or rewritten by the reader.
- Native desktop Excel recalculation comparison matched all 193 selected source values on a disposable read-only copy; links/macros/events disabled, file hashes unchanged. Five focused reader/history tests and browser D1 preview passed. Combined backup restored 28 tables and 13 retained workbook files.
- Excel save acknowledgement is not independent freshness proof. Workbook label/formula semantic changes still require review; no automatically inferred tolerance bands or PASS.

## November 19, 2026 — Monthly workbook lifecycle
- User approved the monthly QA/import/report plan and completed-revision rule. Implemented task 1: independent month-tagged runs from a linac master, run dates/labels, exact downloads, returned uploads and immutable file history. Repeat runs per month are allowed.
- Primary editor or administrator can upload with save acknowledgement/change reason; other assigned staff can read. Site/machine permissions, stale saves and retired-linac read-only history enforced. Legacy QA remains under a history section.
- Added backup coverage for QA revision files. Verified 49 tests, desktop/mobile browser creation/upload/repeat workflows, and restore of 26 tables plus 13 retained files. No extraction, completion or trend report is enabled by this slice.

## November 19, 2026 — Monthly QA/trend plan and navigation
- Agreed month/year-tagged QA runs, multiple runs per month, inclusive month filtering independent of performer/section dates, and separate repeat observations without averaging.
- Drafted master-to-run lifecycle, stable-name import, explicit completed revisions and grouped printable reports with retained source provenance. Completion/revision details remain proposed for review; no new QA/import/report application code implemented.
- Reordered main navigation: Linac & User, Templates, Machines & QA. Templates and existing QA behavior remain intact.
- Verified rendered link order on all three pages for administrator and regular accounts; refreshed the local preview. Documentation/navigation change only; no workbook, model or migration changes.

## November 19, 2026 — Update2 section naming, ratio selections and reporting links
- User confirmed ODI and symmetric widths in cm, changed dose-rate selections to ratios and photon energy to monthly PDD ratios, and requested section-based names with explicit report attribution links.
- Scanned 217 purple positions / 193 logical fields. Added four marked laser outcomes; retired five raw-reading and five baseline-difference tracking selections in favor of ratios. Preserved a v1/v2 crosswalk and did not concatenate changed metrics into historical series.
- Delivered a separate workbook with QA_Monthly_<section>_<sequence> names, restarting at 0001 per namespace in this one-time migration. Metadata namespaces and every group’s date/physicist references are explicit. Future additions append unused suffixes and require label/unit/dimension metadata; live discovery/import remains pending.
- Native Excel resolved all 193 names. Row/column insertion, cut/move, save/reopen and deletion checks passed on a disposable copy; all 19 group context links were validated. Only defined-name XML differs from source; other workbook parts and original/prior files are untouched.
- Corrected the earlier incomplete percentage-scaling concern: native percent formatting validly displays fractional PDD ratios as percentages; absence of x100 alone is not a formula defect. Clarified R1/R2/R3 and detector/depth context without formula repairs. Newly flagged ODI labels/formula scale mismatch: cm measurements compared against 2 while written tolerance is ±2 mm. The equivalent 0.2 cm is explained as conditional on confirmation of that intended rule, not applied.
- Updated the catalog, naming guide, selection registry, D1 bindings and tasks. No application or database changes were made.

## November 18, 2026 — retired Mapping review and Instruments
- User explicitly authorized immediate removal of both pages and their obsolete database structures while catalog review waits. Removed navigation, routes, forms, management services, related client code and obsolete tests. Direct former URLs return 404; new legacy QA records no longer depend on instrument selection.
- Migration 0007 archived complete rows for all six instruments and six calibrations into append-only audit history before dropping their two tables. Migration 0008 archived/removed only their stale content types, permissions and grants. Mapping review had no dedicated tables.
- Preserved existing QA, worksheet snapshots, locked revisions and audit records exactly, verified against a pre-migration snapshot. Historical instrument metadata remains display-only in existing QA/report records. Source and named workbooks/catalog drafts were not changed.
- Verified pre-change backup/restore across 23 tables and post-change backup/restore across 21 tables. Full 32-test regression suite and final four retirement checks passed; browser navigation/new-record/404 checks passed. Responsive inspection had zero failures; one existing small-secondary-text warning was reviewed.
- Inventory migrations are intentionally irreversible in place: recover prior inventory with the verified pre-change database dump and matching code checkpoint. Workbook-based organizer/import and remaining catalog approvals are still pending.

## November 18, 2026 — approved D1 pattern and complete grouping draft
- User approved D1 grouping and requested drafts for the rest. Added a full monthly test catalog covering all 189 selected names exactly once: 174 result members in 19 groups plus 15 shared metadata fields. Remaining 18 groups are drafts, not approved mappings.
- Grouped by worksheet test, then energy/setup/axis as appropriate, separating numeric trends from recorded outcomes and retaining existing Excel identities. Unmarked source metrics and excluded sections were not added.
- Flagged ODI/field-width units, dose-rate reading units, photon-energy percentage scaling and selected blank C53 with recorded Yes, alongside existing tolerance/setup discrepancies. No conversion, source repair, group PASS or clinical validation is inferred.
- Verified every member against the actual named workbook, registry uniqueness/coverage and unchanged source hashes. Documentation only; no application or spreadsheet changes or trial trends implemented.

## November 18, 2026 — D1 test-catalog grouping draft
- Prepared a user-requested D1 electron flatness/symmetry proposal: four energies, each with four percentage metrics and one separately recorded combined outcome. Date and physicist remain shared worksheet context; D2 and unmarked baseline/difference metrics are not added.
- Verified all 20 result members against the actual named workbook and purple registry. Source and named-copy hashes remain unchanged; no application or spreadsheet edits were made.
- Flagged the existing signed-tolerance discrepancy R3, differing current/baseline depths and detector notes before trend interpretation. No corrected thresholds, clinical validation or real trend data is claimed. Grouping remains pending user approval.

## November 18, 2026 — purple-selected fields and stable Excel names
- User replaced inferred selections with purple markings, then revised the workbook to include another energy before naming. Purple_Monthly_Updated.xlsx contains 213 purple positions representing 189 logical fields across seven sheets; merged followers share their anchor identity. Unmarked fields are excluded.
- Added 189 workbook-scoped names to a separate named copy and recorded an address/type registry without source measurements or staff values. The one selected blank, Photon C53, remains blank. Original source hash is unchanged.
- Rejected a general spreadsheet export that dropped native controls/images/external links. The targeted fallback changes only workbook defined-name XML; every other ZIP part remains byte-identical.
- Desktop Excel resolved all 189 names. Row insertion, column insertion, cut/move, save/reopen and deletion-to-#REF! tests passed on a disposable copy. No formula repair or clinical validation is claimed.
- Bootstrap scripts reject overwriting the source and re-naming an already-named workbook. Production name-based extraction and replacement of the older coordinate review page remain pending.

## November 18, 2026 — visible worksheet mapping review
- User requested a shared, page-by-page review instead of an opaque inventory. Added an administrator-only Mapping review page for Safety Tests and baseline-comparison output, with saved source-cell preview and clickable proposed-field highlighting.
- Safety proposals cover four recorded outcomes, their comments and date/physicist/machine context. No mapping is approved or persisted by clicking; decisions remain pending conversation review. Cover/checklist pages remain administrative context; further clinical worksheets follow one at a time.
- Source parsing is read-only, fixed-path and hash-checked. The page escapes workbook text, rejects unauthorized/mutation requests and reports unavailable/changed source files. It is not embedded Excel, recalculation or an implemented production importer.
- Browser checks verified safety/output highlighting and worksheet switching. Desktop/tablet/mobile inspection passed with zero failures or warnings; source SHA-256 stayed unchanged. Test results are recorded in TASKS.md.

## November 18, 2026 — output item inventory and worksheet coverage
- User authorized output-first item inventory followed by worksheet order, with separate handling of picture evidence.
- Added the output sheet's logical fields and all ten energy rows, classifying trends, statuses, references, supporting data and instructions. Eight output result/status pairs retain prior native verification; other fields are inventoried, not verified extraction.
- Added a structural address/type index and test-family checklist across all 19 tabs, without committing source measurements, staff names or formulas. Embedded image-QA picture measurements and checklist shapes are not treated as ordinary cell results.
- Noted recorded DMLC passes with missing numeric details, empty VisionRT content and excluded legacy variants. Source hash remains unchanged; no workbook/application edits or new recalculation claims.

## November 18, 2026 — monthly assessment approval and native Excel verification
- User approved revised requirements, architecture and plan, native Excel verification and extraction design; confirmed monthly output as a normalized ratio.
- Inspected the monthly XLSX package read-only: 19 sheets, 906 formula cells, four external-link parts and 124 saved error cells. Added a focused assessment and eight-result mapping design; no production importer or workbook export table was implemented.
- Excel 16 opened an isolated copy read-only with external-link updates disabled and fully recalculated in memory. Eight output results/statuses matched cached values; decommissioned rows retained errors. Source and disposable-file hashes stayed unchanged; no workbook was saved.
- Retained current application/screens. Save/reimport, edited master/QA copies, trial trends, calibration-warning-policy alignment and SharePoint integration remain pending.

## November 18, 2026 — workbook-centered direction and monthly pilot plan
- Agreed to retain Excel for QA entry/calculations and use the platform for workbook organization, access, version lineage, trends and future DICOM analysis. Target SharePoint storage with desktop Excel editing; integration remains unverified.
- Selected the existing monthly workbook as the pilot source. Revised AGENTS.md, PRD.md, ARCHITECTURE.md, PLAN.md and TASKS.md for review, including explicit copy/import, extraction freshness and retained accepted-file requirements.
- Suspended full worksheet-to-web translation. Instruments/web-entry retirement follows pilot acceptance and transition approval; current screens, database records and original workbooks remain unchanged.
- Proposed per-linac monthly/annual masters and stable export IDs, pending review. Earlier changelog entries describe historical requirements/implementation and are superseded where this decision conflicts.
- Documentation-only revision: checked document consistency and Git diff; no application or Excel execution/recalculation claimed.

## November 18, 2026 — corrected ion-chamber calibration name and units
- User corrected P_elec/nC/reading to N_D,W_60/cGy/nC. New calibration versions use the corrected name and fixed units; the factor label omits units and the unit box sits to its right, including on mobile.
- Preserved historical calibration versions and QA snapshots with their recorded names/units. Existing cGy/nC values prefill when editing; incompatible units require explicit re-entry. r_cav remains in cm and accepts zero.
- Updated requirements, architecture, plan and TASKS.md. All 10 instrument tests passed; desktop/tablet/mobile inspection passed with the existing intentional modal-background covered-text exception.

## November 18, 2026 — ion-chamber parameters
- Named new ion-chamber calibration factors P_elec with fixed nC/reading units and added r_cav in cm, accepting zero for applicable parallel-plate chambers and positive cylindrical radii.
- Versioned and preserved these values in worksheet selections, inventory, calibration history and reports. Historical factors retain their original units; incompatible old values are not prefilled as P_elec and missing radii remain unknown.
- Verified all 38 PostgreSQL tests, including zero/positive/invalid radii, fixed units, saved edit values, report snapshots and legacy preservation. Reviewed desktop/mobile form screenshots; the responsive inspector exception is covered-text because the open modal intentionally covers the background page heading.
- Chamber-specific formulas remain pending source review; no calculation changes were made.

## November 17, 2026 — site instruments and worksheet selections
- Added assigned-site-only Instruments inventory with audited add/edit/retire and immutable calibration versions. Ion chambers have one factor; electrometers support two charge and two current ranges with explicit units.
- Confirmed separate selections per worksheet and warn-and-allow behavior for overdue instruments. Stored actual QA dates, selected factors/ranges and calibration metadata; later edits/retirement preserve historical selections.
- Yellow warnings begin one calendar month before the due date; red begins afterward. Legacy missing dates remain unknown. Changing measured worksheet selections/dates requires explicit reset and retains an audit of prior measurements.
- Verified 37 PostgreSQL tests, browser inventory creation, live date warnings, overdue session creation, independent worksheet ranges and preserved selections after retirement. Responsive inspections passed with zero failures. Backup/restore verified before checkpointing.
- Existing baseline-comparison calculations remain unchanged; selected factors are preserved for provenance, with formula-specific usage deferred to each reviewed calculation.

## November 17, 2026 — grouped assignments and administrator approval
- Added site checkboxes with each site's linacs underneath to Add User, Edit User and Assignments. Existing choices are preselected; choosing a linac selects its parent and clearing a site clears its linacs.
- Confirmed that regular users' changed selections require administrator approval. Profile text saves immediately; effective access stays unchanged until approval. Administrator-created/edited assignments take effect immediately.
- Added request review, approve/reject decisions, requester-visible status, replacement/withdrawal, stale-selection revalidation and auditable immutable request history. Resubmitting unchanged desired access refreshes a stale request's starting point.
- Verified all 28 tests and a browser request/approval flow using isolated temporary entries, which were subsequently removed from the active directory. Desktop/tablet/phone inspection passed with no failures; the remaining small-text warning concerns secondary metadata.

## November 17, 2026 — Linac & User workspace
- Replaced the administrator-only User page with a three-list Linac & User directory available to signed-in users: all sites, linacs filtered by selected site, and organization-wide users.
- Added site and linac text editing, creation/deletion controls, user text editing, termination/deletion, privilege changes, password resets and assignments. Regular users add linacs only in their sites, edit assigned linacs, and edit/change passwords only for themselves.
- Termination disables login while retaining the visible user row. Deletion removes active directory entries while preserving historical references and audit records. Active site dependencies and the last administrator are protected. Saved forms reject stale revisions.
- New regular-user-created linacs are assigned to their creator. Newly added linacs can copy a golden template from their baseline setup page.
- Verified all 18 PostgreSQL tests, browser creation/edit/reload/deletion, regular/admin controls and responsive layouts. Responsive inspection had no failures; its remaining small-text warning concerns secondary metadata. Backup/restore matched all 22 tables. Temporary browser verification entries were removed from the active directory.
- Retained the existing achromatic-ledger design direction and locally hosted Geist. The shared three-column frame aligns list headings and rows; narrow screens stack the lists.

## November 17, 2026 — initial documentation drafts
- Created AGENTS.md, PRD.md, ARCHITECTURE.md, PLAN.md, TASKS.md, and this decision record. Requirements, architecture, and roadmap remain pending explicit approval. No application implementation started.
- Established first scope: monthly/annual spreadsheet-based QA, local accounts, assigned machines, shared sessions, versioned configurations, audited corrections, and printable web reports.
- Confirmed performers may lock; administrators may unlock for errors, with changes documented. Proposed required unlock reasons and preserved locked revisions are included for review.
- Confirmed users can modify assigned-machine baselines, decommission energies, and manage their site's instruments/calibrations. Configuration changes apply only to new sessions.
- Selected baseline-comparison monthly output and scanning energy measurement as the starting methods; exact scanning worksheet/ranges still need confirmation. Every active energy must be checked monthly.
- Deferred image analysis/DICOM, trends, machine comparisons, PDF export, enterprise sign-in, and self-service password recovery.
- Inspected source workbooks unchanged: monthly 19 worksheets/906 formulas; annual 21 worksheets/902 formulas. Identified alternate methods, cross-page dependencies, external references, saved calculation errors, and rule discrepancies requiring review.
- Proposed Django, PostgreSQL, and server-rendered pages; this is a design recommendation, not an approved stack.

## November 17, 2026 — approval and prototype simplification
- User explicitly approved requirements, architecture, and plan and authorized prototype implementation.
- Latest scope replaces simultaneous collaboration with one assigned primary editor, named participants, and optional second sign-off. Participant names alone are not verified electronic signatures.

## November 17, 2026 — foundation checkpoint
- Added project-local PostgreSQL 17 and Django 5.2 runtime, initial schema and server-side workflow services.
- Four tests pass for output calculations and record integrity. UI and full worksheet coverage remain outstanding.

## November 17, 2026 — first interactive slice
- Added authenticated server-rendered screens, local sample setup, monthly safety/output entry, save/resume and preliminary printable reports.
- Added baseline/energy version editing, site instrument calibration editing, golden-template versions, account resets and assignments.
- Seven tests pass; active-energy monthly output entry/save verified in a real browser. Other worksheet pages remain explicitly planned, with full locking blocked.
- Design uses the achromatic ledger direction, seed 312662842, blue-grey meter ground, locally hosted Geist and an accelerator crosshair mark. No redraws.

## November 17, 2026 — history and recovery verification
- Added PostgreSQL guards against updates/deletes to historical audit/configuration/review rows and persisted monthly calculation results with their version.
- Nine tests pass, including immutable history and preserved lock/reopen/relock revisions. Browser print layout includes raw readings and derived output results.
- Backup restored into an isolated disposable database; all 21 tables matched.
- Added local run instructions and a source-cell discrepancy register. Full worksheet coverage, additional site/machine setup, and user acceptance remain outstanding.
- Responsive inspections had zero failures. Metadata-size warnings are retained for secondary labels; long-report warnings reflect intentional multi-page reporting.


## November 19, 2026 — Templates workbook library
- Renamed Golden templates to Templates; added golden monthly/annual files, scoped site/linac browsing, inheritance and one shared linac-template action toolbar.
- Added administrator golden upload/edit/copy/confirmed deletion and assigned-user linac management, with server authorization, stale-save checks, audited retirement, retained immutable versions and exact-byte downloads.
- Added private golden/per-linac folders, safe collision handling, initial seeding and combined database/workbook backup verification. Existing legacy QA configuration/history preserved.
- Published the user-corrected named monthly source unchanged and supplied annual source (annual tracking pending). Setup notes excluded from future trends/reports. Residual ODI formula/0.2 cm heading mismatch remains documented.
- Verified 41 tests, role-based browser workflows and desktop/mobile layouts; restored 24 database tables and seven retained workbook revisions. Local Excel workflow is download/edit/upload; SharePoint and importer are not implemented.

## November 29 — animated equation backgrounds
Added five transparent, silent equation/diagram panels in charcoal, silver and crème. Sparse floating playback follows motion preferences, pauses in hidden tabs and releases sources on page exit; transparent PNGs cover unsupported/failed playback. Existing technical background and QA workflows retained. See docs/PHYSICS_BACKGROUND_PLAN.md for measured verification and limitations.

## November 30 — trend presentation and selective printing
Normalized-output axes include 1.00 with two decimals; photon PDD uses one-decimal percent and electron offset two decimals. Output/energy tables use month/run rows and energy columns, preserving repeats and missing evidence. Print Report offers diagrams-only by default with optional results, attribution, issues and sources; outcome-only omissions are disclosed. Stored values and frozen sources remain unchanged. Verified with 151 tests, synthetic browser/PDF review and paired restore.

November 30 follow-up: restarted the stale --noreload preview, resolving old trend axes and the incompatible print button. Verified the live saved report rather than only a synthetic fixture; no report data was changed.

## November 30 — linac tracking review
Added Update Tracking Items after Open for monthly linac templates. Scoped review lets users keep, retire or restore registered fields, including energy-wide shortcuts, with reference/error status, required reason and explicit confirmation. Signed actor/revision/file-hash review tokens reject stale changes. Confirmed updates retain prior versions, preserve all non-catalog workbook parts and publish a replacement master; existing QA/report history is unchanged. Retired stable IDs remain reserved. Unknown names require existing marked-workbook metadata review; annual tracking is pending. Removed filenames from compact trend table month rows. See PLAN.md for verification.

## November 30 — current-template tracking for new reports
New reports default to the selected active monthly linac template tracking list. Retired/unselected fields in historical workbooks are excluded; original metric/unit/method metadata stays authoritative, with diagnostics for incompatible or unregistered selected fields. Historical workbook mode remains explicit. Reports freeze the policy catalog, template/version/revision/hash and exclusion count; prior reports and source files remain unchanged. A single active template is preselected; multiple active templates require a choice. Refreshing the workbook list preserves tracking mode/template. Live read-only filtering removed 86 retired 15MV output observations across 43 workbooks with zero unknown-name warnings.

## November 30 — compact trend report form
Default section is E Output Measurements when available. Added top Update workbook list/Generate trend report actions while retaining bottom actions. Current-template tracking is left aligned below the top actions; From/To month fields share one row on desktop and mobile. Field validation, report scope and submitted values are unchanged. Verified with nine focused tests, live desktop/mobile and refresh checks, and paired restore.

Output table precision refinement: display normalized-output values to three decimal places while retaining two-decimal chart axes. No stored values changed.

## November 30 — Agility160 and Synergy80 MLC support
Added both choices after HD120 in Setting and DICOM configuration. PF analysis uses explicit PyLinac AGILITY (80 pairs × 5 mm) and MLCI (40 pairs × 10 mm) dispatch for static and rotational images; unsupported models no longer fall back to Millennium. Existing choices, values, permissions/shared defaults and tolerances remain. Migration 0039 applied; 162 tests, synthetic geometry/worker checks, live dropdowns and paired restore passed. See docs/DICOM_ANALYSIS.md for validation limits.

## November 30 — introduction/demo planning
Drafted two self-contained platform diagrams (structure and workflow), each in dark/light/editorial variants, using project-local charcoal/blue tokens. Added production plan, three storyline directions and capture inventory; user selected guided new-site onboarding and 5–6 minute English AI narration. Six SVG self-checks and browser layout/font/mobile checks passed. Diagrams await user review; narration, footage and video assembly remain pending. Application/data untouched.

## November 30 — narrated demo capture plan
After diagram approval, drafted 25 scenes, 569 English narration words and a 5:56 planned timeline with capture actions, roles, file stems and estimated speech holds. Added browser review, recording checklist, JSON shot manifest and production specification. Preserve separate screen/audio review and preview approval; no voice or video has been generated. Application behavior and live data remain unchanged.

## December 1 — approved test-account directory cleanup
Removed the three disabled DICOM administrator/reviewer and intro-review accounts from the visible user directory through the existing audited user-delete service. Retained account rows, historical ownership and evidence; active accounts and all QA/report/template ownership were verified unchanged. Exactly three deletion audit events recorded. Paired backup/restore verified before and after cleanup (36 tables/264 managed files). No application-code change.

## QA shelf click-target correction
Invisible 3D book descendants intercepted neighboring year clicks. Made decorative descendants pointer-transparent, preserving the owning book link and explicit action menus. Added a stylesheet version to refresh stale browser CSS and restarted preview. Live checks confirmed 2026/2025/2024/2023 each open the corresponding collection; explicit close, keyboard and reduced motion passed. Paired restore verified 36 tables/264 files. No book/workbook data changed.

## December 1 — white paper in charcoal QA books
Scoped open-book surfaces/menus to white with dark text and neutral controls. Exposed side/bottom page stacks and under-page layer are white; closed spines and silver/crème themes retain their existing colors. Versioned CSS and restarted preview; live computed-style, visual/menu checks and paired restore passed. QA data unchanged.

## December 1 — demo product-reveal rewrite
Preserved the original onboarding script/shot list under https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/archive/v1. Proposed a 2:25 result-first film with 209 narration words, 12 scenes, more deliberate emphasis and real result/overlay/chart reveals. Updated capture plan, production spec and review page; shorter runtime remains a proposal. No voice or footage was generated/assembled and no application/data changes were made.

## December 1 — first demo recording review
Inspected the 29-second R02 take01 source, timestamp cadence, audio levels and sampled full-resolution frames. Identified usable shelf/card views and a cleaner-retake recommendation; recorded normalization/crop proposals without editing footage. Review evidence remains local; only the review notes are checkpointed.

## Demo footage review — shelf take02
Accepted the revised shelf capture as usable source. Recorded improved holds/cursor placement, technical cadence/audio checks and remaining edit work; the focus-persistent book menu is a UI state rather than a capture mistake. No media or application changes.

## Demo footage — Setting selects
Accepted the combined Setting recording and produced separate theme, logo/icon, site, linac/MLC and assignment selects. Cropped browser chrome, normalized to 1080p/30fps, omitted credential-entry stretches and verified source hash preservation. All media stays local/ignored; only review notes are tracked. No application mutation or final audio/video assembly.


Reviewed Templates demo recording and preserved four normalized source selects with source hashes; identified missing desktop Excel capture. Application/data unchanged.


Accepted replacement Excel demo footage; preserved original and verified normalized source select. No application changes or final film assembly.


Accepted QA create/Open/historical import demo footage, retained five verified source selects and source provenance. No application changes or final assembly.


Accepted DICOM demonstration recordings and selected setup/completion/PDF evidence. Preserved originals and caveat context; application unchanged.


Accepted trend demo footage and retained verified source selects, excluding blank print transition. Voice approval remains separate; no audio/video merging or application changes.


Generated standalone opening voice audition through HyperFrames; retained original and attenuated review WAV. No video/music merging. User voice approval pending.


Generated remaining approved narration in Roderic voice; reused opening and created audio-only review with scene provenance. No application changes or video/music merge.


Recorded full narration approval and approved soundtrack; downloaded original via official control and retained source hash/license references. No final video/mix yet.


Built first QA Platform film preview: twelve scenes, approved audio/diagrams, thirty real-footage cuts, source labels and speech ducking. Zero runtime/layout/contrast errors; retained one timeline-density warning. No delivery MP4 or application/data changes.


Reused the website charcoal alpha sketch and technical background for the film ending. Added five seconds, delayed closing narration to the logo reveal and extended music. No website/data changes.


Exported approved 2:30 QA Platform demo as local 1080p/30fps H.264/AAC MP4. Full decode and sampled output checks passed; editable project/media retained. No website/data changes or upload.


Updated editable film preview: removed REVIEW 01, replaced late repeat footage with an 11-second workflow diagram hold. Audio/2:30 runtime unchanged; prior MP4 retained.


Used supplied Intro.mp4 for the film closing: retained website navigation, removed browser/footer edges, stopped before Continue panel and held clean site frame under logo. No website or audio changes.


Exported updated approved film v2 as2:30/1080p30 H.264/AAC. Verified full decode, frame count, levels and revised visuals. Prior export retained; no external sharing.
