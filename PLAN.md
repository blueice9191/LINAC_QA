# Phased roadmap

Demo-production maintenance now lives in the private [Linac_QA_Demo](https://github.com/blueice9191/Linac_QA_Demo) repository. The main project retains application development and its migration history; demo media remains separately retained locally.

Current roadmap reconciled December 3, 2026. Implemented: local organizer and book lifecycle; marked-template preparation/tracking review; historical monthly import; current-template monthly trends and selective printing; isolated DICOM/PDF processing including four supported MLC geometries; theme-matched intros/backgrounds; and the approved 2:30 demonstration export. Dated milestones below preserve the acceptance history; their original next-step wording is superseded by later completion evidence in TASKS.md.

Requirements, architecture and the subsequent authorized slices are user-approved. Implement one testable task, verify, update relevant documents and create a descriptive Git checkpoint. Preserve source workbooks and historical evidence.

| Phase | Status | Acceptance |
|---|---|---|
| Read-only monthly feasibility | Complete | Source unchanged; workbook inventory, native Excel comparison and source discrepancies recorded |
| Named fields and catalogs | Implemented; semantic review continues | Purple selections, stable names, red section labels, metadata and date/person links; native move/save/reopen verification |
| Templates and access | Implemented | Golden/linac masters, exact inheritance, scoped management, assignment approval and retained versions |
| Current local organizer | Implemented; final verification tracked in TASKS | Setting/Templates/QA; admin collapsed site/linac QA tree; AllSites hierarchy; monthly/annual dated copies; same-day suffixes; regular primary-editor/admin local Excel Open/Save |
| Preparation publication / branding | Implemented | Administrator Save as Golden Template metadata prompt; logo upload/replace/confirmed removal and sign-in display; regular-user denial |
| Saved monthly reports / retirement | Implemented | Inclusive months/repeats, direct saved-value extraction, untouched-copy exclusion, exact retained report sources; four obsolete workflow tables removed after exact archival |
| Annual extraction | Pending | User-selected annual named fields/catalog and units reviewed; Excel comparison and annual report cases pass |
| SharePoint/internal hosting | Pending | Real tenant authentication/access, correct file/version Open, save detection/concurrency and protection verified |
| Clinical review/operations | Pending | Accepted artifact locking/corrections, verified second sign-off, failed/not-applicable rules, backup retention approved |
| DICOM/pylinac | Local technical integration complete; clinical validation pending | Intake/tests/settings/software provenance and reviewed reference cases agreed and verified |

## Current slice verification
- Exact-copy and folder allocation, collision/path handling, assignment and primary-editor checks, admin folded-tree/initially unselected state and old-route retirement.
- Save prepared copy as golden with metadata, exact-byte identity and administrator enforcement.
- Logo validation, stale edits, login image, confirmed removal and role restrictions.
- Monthly reports retain independent repeats; typed missing/error states; immutable sources/reports and permission checks.
- Restore pre-change backup into isolated database and run full upgrade; compare all archived rows and prior reports/audits; verify combined database/file backup.
- Real browser desktop/tablet/phone/print checks and native Excel Open/Save-to-report test using isolated labeled synthetic data, retired afterward.

No clinical validation is inferred from these software checks. See TASKS.md for measured outcomes and CHANGELOG.md for superseded workflow history.

## Follow-up authorized tasks — implemented
1. Personal themes and consistent prepared buttons: per-user persistence/default/validation, three-width theme checks.
2. Project-local AllSites relocation and editable linac masters: full-tree hashes, preserved immutable lineage, scoped Open/download/QA-copy tests.
3. Admin site tree, 12-at-a-time QA list, confirmed owner deletion and report run selection/deletion: clarify dependent-history policy, then verify permissions, snapshots, pagination and backup.

Follow-up evidence: 79 automated tests, three-theme/three-width browser checks, native saved-master → new QA lineage, run selection/owner report deletion/admin cascade, full historical upgrade, and verified 32-table/55-file restore. All 51 original sibling files matched the project copy. See TASKS.md for current checkpoint and limits.

## November 21 authorized interface rebuild
1. Rebuild shell, grouped settings, login, tables/toolbars and three-theme tokens, preserving routes and controls.
2. Add immediate press feedback, interruptible springs and mobile editor sheets, with keyboard and accessibility alternatives.
3. Verify regression suite, both roles, three widths/themes, modal focus/dirty forms, reduced motion/contrast/transparency, responsive and print layouts; update docs and Git checkpoint. No data mutations in live-account testing.

Completed and locally verified November 21: all three interface tasks passed; evidence and remaining platform limits are in TASKS.md.


November 21 follow-up (implemented and verified): (1) preference-backed decorative technical SVG motion; (2) audited revision-checked linac root edits with disabled identity fields for regular users and local folder chooser; (3) per-run analysis dialog with repeated folder selection and explicit not-implemented processing state. Verify permissions, persistence, cancellation, themes/motion, regressions and backup restore before checkpoint.

November 21 authorized refinement: fixed-origin lighthouse fan with widest aperture at mid-sweep; Dark charcoal default for new/unconfigured profiles and sign-in (saved choices preserved); uploaded organization logo beside the header target mark. Verified: fixed-target/aperture samples through both directions, logo loading, six theme/viewport layouts, reduced motion and charcoal sign-in default. 82 tests passed; existing saved choices preserved.

Authorized branding follow-up: shared radio-switched management of named/logo-icon slots; verify independent revisions, permission/validation/removal, header/login placement, browser layouts and restore.

Branding follow-up complete: 83 tests, responsive shared-control review and combined restore passed; named logo preserved, icon initially empty.

November 22 slice: additive MLC field/form/audit with permission checks; fixed target shift by one 44-unit circle diameter; five MathML equations. Verify persistence, invalid choices, edit permissions, formula rendering/random numeric pool, motion fallback and restore before checkpoint.

November 22 slice complete: 84 tests, browser form/equation review, clean schema and combined backup restoration passed; existing MLC values remain unspecified until chosen.

Authorized shelf slice: server year grouping and progressive-enhancement UI, physical year books with interruptible spring spacing/opening, responsive page cards and accessible disclosures, local folder-open service. Verify years/repeats/pagination, role/CSRF/path guards, rapid toggling, keyboard/touch/reduced motion/themes and backup restore; local checkpoint.

Year-shelf slice complete November 22: acceptance verified by 86 tests, role/theme/viewport/motion/keyboard/touch/no-JS browser checks, native Explorer parent-folder check and combined restore. Evidence/limits in TASKS.md.

Book follow-up: additive book model/backfill and verified folder reorganization; shared date/template dialog and empty-book creation; two-page shelf with horizontal overflow. Check duplicate labels/path safety, single/multiple/no source, permissions, transactional file rollback/migration hashes, frozen reports, browser keyboard/touch/motion/layout, and combined restore before checkpoint.

Book-management/storage follow-up complete November 22. Acceptance: 90 tests; duplicate/default/custom empty books; one/multiple/no matching source; valid period/date creation; failed file/audit migration restores original paths; five-file isolated pre-upgrade verification with frozen evidence unchanged; nine theme/width layouts, keyboard/touch/no-JS/reduced motion/history, no vertical shelf overflow, horizontal crowded-shelf scroll, and native custom-label folder Open. Final combined restore verified 33 tables/53 files and empty-book directory entries/timestamps.

Authorized next slice: template state + default assigned QA selection; book depth/explicit left actions; transactional whole-folder rename and confirmed container deletion. Verify owner/contained-QA policy, stale impact, open-file/collision/audit rollback, nested unmanaged content, frozen evidence, source activation and all UI access modes; restore and checkpoint.

Lifecycle follow-up complete November 22: 97 regression tests; report-preserving rename and all-or-nothing tree/report deletion failure tests; native Windows file-lock warning and successful retry; browser activation/status/source filtering, explicit close, confirmed folder deletion, first-assigned default, nine theme/size layouts and keyboard/touch/no-JS access. Final restore: 33 tables/57 managed files, directory entries and modification times verified. See TASKS for checkpoint and cleanup limits.

DICOM pilot: verify current release/Python dependencies; inventory/classify inputs; inspect phantom/MLC geometry and resolve ambiguous protocols; execute supported requested tests; compare relevant legacy parameters and validate overlays; export structured results and a reviewed PDF, including missing/ambiguous/failed tests and limits. Integration requires a separate approved plan.

## Authorized DICOM integration slice - November 25
1. Add revision-checked linac defaults/job state and scoped selection/progress/Open UI.
2. Generalize standalone classification/phantom dispatch, recursive bounded input and dynamic PDF; retain missing/error/warning evidence.
3. Verify permission/CSRF/default sharing/stale choices/lifecycle guards; run real sample end-to-end, inspect PDF/browser/native opening and combined backup restoration; checkpoint locally. Alternative phantom dispatch is verified as software wiring; clinical/reference validation requires corresponding datasets.

## Scene2 login intro - authorized November 26
Integrate the reviewed alpha asset; preserve technical background and login behavior. Verify centered feathering/sequential reveal at desktop/mobile widths and themes, real playback/alpha, skip, repeat entry, invalid login, reduced motion, media failure and no-JS. Update docs and create local checkpoint; no random scene selection yet.

Theme/replay follow-up: generate and verify three alpha variants; choose by theme; route logo to repeatable intro while preserving authentication; verify palette/brightness, repeated clicks, both roles and access fallbacks; maintain docs and checkpoint.

Four-scene follow-up: render Scenes1/3/4 with approved pipeline, verify all nine new alpha assets and source integrity, integrate random scene/theme selection, test every combination plus longest-clip completion/replay/fallbacks, document and checkpoint.

## Historical monthly spreadsheet import - authorized November 27
1. Build conservative layout-tolerant matching and narrow name/catalog injection; verify native-part preservation and output date handling.
2. Add scoped multi-upload/active-template selection and editable review; commit into year books/date folders with repeat suffixes and source provenance.
3. Verify shifted/renamed/missing/conflicting cells, dates, permissions/CSRF/stale template, rollback/deletion/trend eligibility; browser and sample native preservation checks; paired restore and checkpoint.

Historical import acceptance met: scoped upload/review/filing, repeat folders, source immutability, rollback/deletion and native preservation verified. Evidence and remaining limits: [historical import](docs/HISTORICAL_IMPORT.md).

Authorized shelf/import follow-up: add/test photon aliases, QA-date ordering and seasonal covers. Inspect cleanup examples before implementing deletion rules; retain all managed evidence.

## Storage cleanup — approved slice
Approved archive location/retention; implement preview and guarded migration, golden lifecycle/UI, regression and paired restore, and apply the reviewed cleanup. Acceptance: [storage cleanup proposal](docs/STORAGE_CLEANUP_PROPOSAL.md).

Storage cleanup acceptance met November 27: preview/application, historical access and golden lifecycle verified; approved files archived and paired restoration passed. Result and rollback references: docs/STORAGE_CLEANUP_PROPOSAL.md.

Legacy-label slice authorized November 27: implement normalization, integrate pending/new import review and commit with provenance/stale-token checks, verify on synthetic and supplied January workbooks, run regression/browser/paired restore, document and checkpoint. Numeric-tolerance changes and the proposed hierarchical matcher remain separate.

Legacy-label acceptance met: all 11 existing previews derive current corrections and future imports save normalized working copies. Original-source retention, stale review rejection, states/criteria/native preservation and end-to-end commit verified; 131 regression tests passed.

Authorized preview-cancel follow-up: add tested cancellation service/POST UI, verify ownership/CSRF/rollback/completed-record protection, back up and discard the current unfinished previews, then checkpoint.

Preview-cancel acceptance met: 11 pending uploads removed, browser Cancel verified, 133 tests passed and paired backup restored. No completed imports or original spreadsheets changed.

Authorized mechanical outcome fix: reproduce the November source read-only, add bounded formula-dependency matching with synthetic ambiguity/shared-reference cases, verify exact expected mechanical cells, full regression/native-byte preservation and checkpoint. Do not complete a live import or alter the supplied file.

Outcome-linkage acceptance met: exact November mechanical reference list and ambiguity/shared-reference tests passed, all 136 regression tests passed, browser verified 18 recovered bindings without submitting import. Both input hashes unchanged.

Content-table slice authorized: diagnose D1/E/F/G, add content-role/energy/quantity/setup matching, test reordered/moved/duplicated tables and method separation, independently verify expected November bindings, preserve source bytes, run regression/browser/paired restore and checkpoint.

Energy-table acceptance met: all 82 D/E/F/G fields verified against independently checked source references; 141 regression tests passed, 127 total expected references checked, browser and paired restore passed. Source/template unchanged; remaining 13 fields outside those worksheets stay explicitly unresolved.

November 29 missing-label slice authorized: implement additive heading sheet, preview/provenance and import integration; test absent/duplicate/existing headings, deterministic/idempotent output and source/formula/native preservation; verify sample/native/browsing/paired restore and checkpoint.

Missing-heading acceptance met November 29: deterministic copied-label materialization and end-to-end import passed, source/template and old worksheet bytes preserved, native Excel resolved the copied title, 147 regressions and 21 focused tests passed; combined restore verified.

## Equation-panel rollout — approved
Five spatial panels rendered in three transparent theme variants and integrated with sparse floating playback. Verify decoding, browser lifecycle, regression and paired restore before checkpoint. See docs/PHYSICS_BACKGROUND_PLAN.md.

Equation-panel acceptance met: 15 transparent variants decoded/played, theme/mobile/accessibility/lifecycle checks and 147 regressions passed; paired 36-table/67-file restoration verified.

## Trend axes and print layout — approved November 30
1. Implement metric-aware axes: output includes 1.00/two decimals, photon PDD one-decimal percent, electron offset two decimals. Verify constant/narrow/all-above/all-below ranges and unmodified source values.
2. Implement compact output/energy tables with MM_YYYY rows, energy columns and distinct repeats; preserve missing/error states and method separation.
3. Add selective-print dialog (diagrams only by default), omission warning and print CSS. Verify checkbox combinations, keyboard/cancel, outcome-only sections, browser PDF layout, regressions and paired restoration; update docs and create local checkpoint. No push requested.

Trend presentation acceptance met: 151 tests passed, including narrow/reference axes, percent/offset precision, repeats, missing values and immutable payload tests. Chromium PDF/print option checks passed; paired 36-table/155-file restoration verified. Native Windows printer UI was not automated; PDF layouts were verified through browser print rendering.

November 30 runtime correction: the --noreload preview retained the old report module/template while static JavaScript updated. Restarted preview and verified live saved report 22: all output axes include 1.00, labels use two decimals, print-options dialog opens with diagrams-only defaults and invokes printing. After backend/template changes, restart this preview and verify an actual saved report before claiming deployment complete.

## Update Tracking Items — authorized November 30
Implement scoped review dialog after Open, with section/energy selectors, evidence state and explicit confirmation/reason; retain/restore registered definitions and protect attribution. Verify stale template/file/actor tokens, permissions/CSRF, immutable native parts and old sources, then browser-check using synthetic records. Remove filenames from compact report tables; retain repeat rows. Run regression, paired restoration, restart --noreload preview and verify live HTTP rendering before checkpoint.

Tracking review acceptance met: 155 full regressions and 5 final focused tests passed, including late-change rollback, keep/retire/restore, attribution, CSRF/site+linac scope and exact non-catalog ZIP/history preservation. Restarted preview and checked real template 36 review/cancel (14 15MV fields toggled only in unsaved UI), action order and filename-free report 23 tables. Live template was not modified. Combined restore matched 36 tables/198 files. Annual tracking and automatic metadata inference for new names remain out of scope.

## Report tracking selection — authorized November 30
Add default-on current-template option and scoped active-monthly selector, with historical fallback only by explicit user choice. Freeze policy revision/provenance, filter extraction before dataset assembly and disclose exclusions. Verify retirement removes historical 15MV output from new current-mode reports, historical mode retains it, metadata mismatches/missing names remain explicit, unauthorized/inactive/ambiguous templates fail, frozen sources and old snapshots remain unchanged. Browser/live preview, regressions, paired restoration and local checkpoint required.

Current-template report acceptance met: all 161 tests passed, including form POST, explicit historical mode, default retirement filtering, immutable prior policies/sources, ambiguous/inactive choices, metadata mismatch and excluded-label handling. Restarted preview; live form default selected template 36 and retained mode/template across refreshes. Read-only check on report 24 sources: 43 workbooks, 86 historical 15MV output field observations reduced to zero, zero metadata diagnostics/unknown names. Paired restore matched 36 tables/242 managed files. Existing reports were not regenerated or changed.

November 30 report-form layout slice: update default section, duplicate top actions and explicitly lay out tracking/date fields; verify live desktop/mobile control positions, both refresh actions and existing form regression behavior after preview restart.

Report-form acceptance met: nine report/form regressions passed. Live 1440px and 390px checks confirmed E output selected, two action sets, top actions → tracking option → same-row month inputs, aligned checkbox edge, and working top/bottom refresh buttons. Preview restarted; paired restore matched 36 tables/178 files.

Output table precision slice: use three decimals only for normalized-output table cells, verify two-decimal axes and source immutability, then restart preview and checkpoint.

MLC extension authorized: update model/configuration choices and additive migration; dispatch to built-in Agility/MLCi geometries. Check leaf counts/widths in isolated runtime, synthetic PF analysis, defaults/config persistence and existing permission tests; restart and browser-check dropdown order, run regressions/paired restore, document limits and checkpoint.

MLC extension acceptance met: 162 regressions passed, schema check clean, live Add Linac order and DICOM choices verified. Isolated PyLinac verified 80×5 mm/40×10 mm pair geometries; synthetic static/rotational processing computed four results and preserved input hashes. Pre/post migration paired restoration passed; final 36 tables/221 files. Representative Elekta acquisitions remain pending clinical review.

## Introduction/demo — staged media work
User selected charcoal/blue, new-site-to-first-report onboarding and 5–6 minute English AI narration. First milestone is static structure/workflow diagram review. Subsequent script/capture/audio/preview/render gates are owned by https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/PRODUCTION_PLAN.md. This is a demo artifact workflow, not a change to product behavior or clinical acceptance.

Demo production complete: the original 5:56 walkthrough was superseded by the approved result-first film. Capture, narration, music and preview review gates were completed; final v2 is 2:30, 1080p/30fps H.264/AAC. See https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/EXPORT.md for measured verification, preserved sources and local delivery paths. No external publication or clinical acceptance is implied.

December 1 shelf click-target correction: reproduced visible 2026→2025 and 2025→2024 target mismatches on real book labels. Decorative 3D descendants must ignore pointer events; the owning spine/cover link remains the target. Verify label hit-testing, open/Close Book, keyboard and reduced-motion paths without altering book data; paired restore and local checkpoint.

Shelf correction acceptance met: visible-label hit-testing now matches all four actual book identifiers; real click/open/Close Book cycles, keyboard and reduced-motion checks passed. Browser CSS was stale, so the updated asset URL was versioned and preview restarted. Paired backup restored 36 tables/264 managed files.

December 1 open-book paper refinement authorized: charcoal-theme open books use a local white-paper/dark-ink palette, including left/right menus and exposed stacked-page edges. Preserve closed spines, other themes, click targets and book lifecycle. Verify normal/hover page surfaces and scoped palette behavior after restarting preview.

December 1 demo creative revision: user requested powerful, exciting narration with selective feature proof rather than a manual. Archived v1 and drafted a proposed 2:25 result-first film: 12 scenes/209 words, revised capture groups, micro-cuts and voice/sound brief. Runtime/story direction requires review before footage/audio production; no app changes.
