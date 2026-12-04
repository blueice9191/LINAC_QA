# Tasks and current status

- [x] Moved demo-production material to private Linac_QA_Demo; verified all 47 transferred hashes and remote commit before removing the main-project copies. Application runtime and database migrations unchanged.

## Current status — December 3, 2026

- [x] Setting/Templates/QA organizer, permissions, book lifecycle, local Excel/folder Open and white open-book paper across themes.
- [x] Marked-template preparation, tracking-item retirement/restoration and current-master selection for new monthly reports.
- [x] Historical monthly imports, content/energy matching, legacy outcomes/labels, cancel cleanup and dated filing.
- [x] DICOM processing/PDFs with shared linac defaults, four supported MLC geometries and explicit missing/ambiguous evidence.
- [x] Metric-aware monthly plots, compact tables, run selection and selective printing.
- [x] Themes, branding, animated technical backgrounds and four-scene intro/replay.
- [x] Approved demonstration exported as 2:30 v2; sources retained locally. See https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/EXPORT.md.
- [x] README refreshed on GitHub; core and current demo Markdown reconciled with completed work.

Remaining work: provisional clinical/catalog review, annual extraction/import/trends, remote/SharePoint and Active Directory integration, clinical locking/sign-off/concurrency and additional commissioned DICOM reference cases. Earlier counts and pending notes below are dated checkpoint evidence, not a current deployment inventory. This documentation pass does not rerun or extend prior clinical/software validation.

## Historical verification log

Initial follow-up snapshot: November 21, 2026. The requested theme/storage/master/QA/report follow-up is implemented and verified. Requirements: [PRD.md](PRD.md); design: [ARCHITECTURE.md](ARCHITECTURE.md); acceptance: [PLAN.md](PLAN.md).

## Current follow-up — complete
- [x] Personal White/silver, Crème and Dark charcoal themes below the Setting logo; saved per profile, isolated between users and applied across pages.
- [x] Matching prepared-workbook Download / Save as Golden Template button backgrounds.
- [x] Project-local `AllSites`: all 51 original sibling files and directories copied/verified; active root is `D:/Codex_Projects/QA_Platform/AllSites`. Old sibling moved into project-local rollback storage, with an audit/manifest. Entire AllSites excluded from Git and public static serving.
- [x] Linac template shared Duplicate/Edit/Open/Download/Delete toolbar; remove per-row Download link. Open uses a mutable master, saved changes snapshot before QA copying/duplication; prior QA lineage remains unchanged. Downloads serve saved bytes through authenticated XLSX responses.
- [x] QA list shows 12 newest records, More adds another batch. Regular creators may delete their own records; admins browse folded sites/linacs, Open any QA and delete any QA with confirmation.
- [x] User-confirmed deletion policy: deleting QA also deletes all affected reports and their retained sources, including other authors' reports. Preview lists impact and rechecks it at submission. File journal restores staged files on failure; minimal audit and unrelated QA/configuration history remain.
- [x] Report creators, including admins, can delete their own reports. Per-report workbook checklist starts with all matching runs selected; uncheck to exclude, with selection frozen in the report. No permanent exclusion flag.
- [x] Documentation and operating guide updated; local Git checkpoint after verification.

## Verification
- **79 automated tests passed**. Coverage includes themes/defaults/profile isolation, scoped master Open/download, saved-master lineage, nested snapshot rollback, 12-at-a-time lists, admin access, explicit run selection, report ownership, cross-author cascade, stale confirmation, busy-file/audit-failure rollback and restored immutable guards.
- Full historical upgrade from a pre-change backup passed in an isolated database/storage root; schema check found no pending changes. Historical-model access remains compatible with later master fields.
- Browser: three themes × desktop/tablet/phone, persisted reloads, More, shared toolbar, owner report deletion, admin tree/Open/cascade, selected-workbook report and matching preparation-button colors. Final admin layout keeps the tree beside the workbooks; all three widths checked.
- Native Excel: saved synthetic master value 0.85; a new QA copied 0.85 with a new immutable master version. Saved QA value 0.91 appeared in the selected-run report. Admin Open of another user's QA also passed. Only synthetic files were edited.
- Browser cascade removed one synthetic task, two reports by different authors and all their dedicated source files/rows; all remaining synthetic QA tasks purged and test accounts/site/templates retired. Live user themes/logo/QA contents were not edited.
- Combined backup/restore: **32 tables / 55 managed files**, matching hashes. Latest verified pair: `.runtime/backups/20261121T032251Z-07eef9.dump` / `.workbooks.zip`. Prior backups remain local; confirmed deletion does not rewrite old backups.

## Earlier foundation retained
- Versioned golden/linac templates, assignment approval, monthly saved-value reports, immutable source/catalog snapshots and audited permissions.
- Current user-selected catalog: 219 fields / 27 label names; registry: docs/MONTHLY_MARKED_CATALOG.md/json. Three accidental blank marks excluded. Legacy 193-field registry/crosswalk retained; D1 has explicit grouping approval.
- Instruments/Mapping review and the old upload/import/completion pages/tables retired. Existing archived evidence survives unless its QA/report is explicitly deleted under the current policy.

## Next work — requires relevant review/scope
- [ ] Remaining provisional catalog labels/units/source criteria; no clinical validation inferred.
- [ ] Annual selected-field catalog, native value verification and annual trends. Annual copy/Open already works.
- [ ] SharePoint/internal hosting, remote desktop Excel integration, authentication/save detection and shared-file concurrency.
- [ ] Clinical acceptance/locking/correction rules, authenticated second sign-off, failed/not-applicable handling and backup retention.
- [ ] Active Directory/self-service recovery, cross-machine comparisons and clinical DICOM acceptance/additional phantom reference datasets.

## Limits
Open launches Excel only on this Windows/loopback hosting computer. Users must save in Excel; cached values do not establish recalculation freshness. Working files are mutable, without per-cell web audit or clinical locks. Surviving reports retain exact snapshots; explicitly confirmed deletion can purge reports/evidence. Original supplied workbooks were not changed by implementation. Source discrepancies are never silently repaired.

## November 21 Apple-style interface — complete
- [x] New shell/system typography/materials/grouped controls across existing workflows.
- [x] Interruptible spring feedback and mobile sheets with accessible fallbacks.
- [x] Regression, role/viewport/theme/motion/keyboard/print verification and local checkpoint.

Interface evidence: 79 regression tests passed; authenticated admin and isolated regular-user checks covered three themes at 1440/768/390px, persisted fixture preferences, native modal keyboard/focus return, direct/reversed/interrupted sheet dragging, dirty-form cancellation, reduced motion/transparency/contrast and printable reports. Synthetic directory records retired; live logo, preferences and workbook contents preserved. Final browser inspector has no failures (system-font exception follows the requested Apple direction); its compact secondary-text warning remains, with primary data/controls at readable sizes. Combined database/file restore verified 32 tables and 42 current managed files. No schema or backend workflow changes. Browser evidence is local Chromium; other browsers and production clinical acceptance remain unverified.


## November 21 background and DICOM preparation — complete
- [x] Technical motion/background preference.
- [x] Optional DICOM root and role-scoped editor/picker.
- [x] QA analysis folder-selection UI; no analysis execution.
- [x] Tests, browser review, restore check and local checkpoint.

Evidence: 82 tests passed, including profile isolation/defaults, CSRF, forged identity protection, audited DICOM edits, stale revisions, site/linac/editor access, configured/fallback paths and cancellation. Browser checked all themes at 1440/768/390px, animation movement/reduced-motion freeze, editor field and mocked repeated-folder/dedup/removal UI. Native Windows picker opened and cancelled successfully (empty result). No image contents were read. Live account theme/logo/workbooks were not edited. Additive migration applied with no pending schema changes; backup/restore matched 32 tables and 43 managed files (`20261121T210206Z-60d867`). Folder lists are temporary previews; processing, result merging/replacement and report integration remain unimplemented.

## Authorized motion refinement — November 21
- [x] Broad beam sweep, seamless left-to-right traveling waveforms and lower-right scanning detector lattice. Browser transform sampling confirmed beam/wave/detector/orbit motion; all three themes at desktop/phone widths passed overflow checks, reduced-motion freezes all elements. No data/backend changes; local checkpoint created.

November 21 authorized refinement: fixed-origin lighthouse fan with widest aperture at mid-sweep; Dark charcoal default for new/unconfigured profiles and sign-in (saved choices preserved); uploaded organization logo beside the header target mark. Verified: fixed-target/aperture samples through both directions, logo loading, six theme/viewport layouts, reduced motion and charcoal sign-in default. 82 tests passed; existing saved choices preserved.

Latest combined restore: 32 tables / 43 managed files (`20261121T211814Z-ff278f`); default-only migration does not overwrite existing profiles. Local Git checkpoint; no push.

- [x] November 21 visual adjustment: fan projects upward from a fixed lower-center origin across the upper-middle field. Browser sampled both endpoints/midpoints through the return sweep: all point upward, target stays fixed, center aperture remains widest; reduced-motion check passed.

- [x] Restored fixed left-side target (180,420), retained upward sweep angles, and added a stationary gradient mask fading waveforms to invisible before the right dashed line. Browser anchor/mask/reduced-motion checks and unobstructed visual review passed.

- [x] Lowered sweep by 13 degrees without moving target. Browser verified refreshed endpoint angle 78 degrees; beam center crosses login at y305 within measured upper-third y166–367 (1440×1000).

- [x] Decorative MathML equations and randomized 0.00–100.00 values: randomized positions/durations and upward/sideways drift, recurring bottom arrivals, 14-element desktop/8-element phone cap. Browser verified superscripts, two-decimal range, movement/new arrivals, completed-element cleanup, simulated hidden-tab pause and six theme/width layouts. Reduced motion uses four stationary equations; existing background-off omits the entire layer.

- [x] Two-slot branding with one radio-switched preview/upload/removal set. 83 tests passed including independent revisions/files, admin-only changes, validation and confirmed removal, header icon/login named-logo placement. Browser checked both radio choices and desktop/phone layout without editing live branding. Combined restore matched 32 tables/43 files (`20261121T215224Z-90f173`); no schema change.

- [x] November 22: MLC dropdown/audit, 44-unit left target shift, five additional typeset equations. 84 tests passed, including all MLC choices/creation, invalid selection, auditing and regular-user guard. Browser checked field order, four choices, phone layout and all nine MathML equations; target verified at (136,420). Native symbolic formulas use fractions, operator hat, derivatives, dotted q and subscripts. Random selection includes the expanded equation pool and numeric values. No pending migration changes. Restore matched 32 tables/44 files (`20261122T161916Z-fbe2f3`); live branding/workbooks/preferences preserved. Local checkpoint; no push.

- [x] Year-book shelf and page-card grid, accessible hover/focus/touch actions, Open Spreadsheet/Open Folder. 86 tests passed: year/repeat grouping, within-year paging, forbidden scope/CSRF/remote access and missing/archived folder handling. Browser checked rapid interruptible switching/closing, equal closed widths, keyboard/touch/no-JS access, three themes × three widths, admin tree and reduced motion. Native Explorer opened the correct synthetic QA folder; only that verification window was closed.
- [x] Final layout inspector has no failures with intentional system-font, physical-book neutral shading and clipped decorative background-text allowances. Three typefaces remain intentional: interface, mathematical notation, book serif. Readability corrections kept all book/page labels at least 11px.
- [x] All 19 synthetic QA copies purged through the confirmed deletion service; four fixture templates/account/site/linac retired with audit history. Live QA/branding/preferences unchanged. Combined restore verified 32 tables/48 managed files (`20261122T170640Z-2b0f75`); schema unchanged. Local checkpoint; no push.

## Book management/storage follow-up — November 22 — complete
- [x] Constrain shelf overflow to horizontal scrolling only.
- [x] Two-page open book hides spine, shows identity/file count and accessible Monthly/Annual menu; single matching source automatic, multiple choices explicit, missing source explained.
- [x] User confirmed custom labels/duplicate calendar years and date dialogs. Empty/custom books persist with unique per-linac folder labels; existing five working folders upgraded into default year books with retained rollback copies.
- [x] 90 tests passed, including date/source validation, scope/CSRF, case-insensitive duplicate labels, file/audit failure rollback, busy/colliding destinations and frozen-source preservation. Full isolated pre-book upgrade preserved five working-file hashes and exact report/source/template/archive rows.
- [x] Browser: default/duplicate/custom empty-book creation, Monthly/Annual copy/folder creation, explicit alternative master, 13-book overflow case, nine theme/width combinations, hidden spine, centered spread, menu keyboard order/touch/no-JS, legacy history and reduced motion. Native Explorer opened the correct Unicode-label book folder. Final layout inspector has no failures with intentional existing book/background allowances; three typefaces remain intentional.
- [x] All 22 synthetic QA copies purged, five fixture templates and account/site/linac retired; 13 empty test books remain only under retired linac history. Live logo/preferences/QA values untouched. Final restore verified 33 tables/53 managed files, empty-book directory entries and original modification times (`20261122T175519Z-0ba121`). No pending schema changes; local checkpoint, no push.


## Thick books and lifecycle follow-up — complete
- [x] Thick right-side page block, cover depth and first-page marker. Explicit left Close/Edit/Delete controls; clicking the open cover no longer closes. Keyboard/touch/no-JS actions verified.
- [x] Admin/book-creator rename; regular creator deletion only with no other editors’ QA inside. Unique/stale rename guards, nested-content moves, native file-lock warning and rollback tested. Confirmed tree purge covers unmanaged/readonly files and dependent reports, preserves unrelated data, and refreshes stale confirmation with checkbox reset. Deferred cleanup warnings and validated retry command implemented.
- [x] Regular QA defaults to first permitted linac. Linac template activation toggle/status with revision/audit and active-by-default inheritance; inactive templates remain editable but are rejected by both source picker and direct creation. Existing QA/source bytes preserved.
- [x] 97 tests passed. Browser verified nine book theme/width layouts, no vertical/page overflow, status placement at three widths, activation round trip/picker exclusion, explicit close, native locked-file rename warning then successful rename, whole-folder confirmation/deletion and sibling preservation. Keyboard order, touch edit and no-JS close passed. Inspector has no failures with existing deliberate book/background exceptions; three-font and 48px book-count warnings are intentional.
- [x] Synthetic book deletion removed 15 QA and nested attachment; remaining four synthetic QA purged and four fixture templates/account/site/linac retired. Live QA, branding and preferences unchanged. Restore verified 33 tables/57 managed files, empty directories and modification times (`20261122T185519Z-aefe86`); no pending schema changes. Local checkpoint, no push.


## November 25 standalone DICOM assessment - complete (technical pilot)
- [x] PyLinac 3.50.0 installed/imported on Python 3.13.7 in isolated .runtime/pylinac-py313; website dependencies unchanged.
- [x] 110 sources inventoried; user confirmed Millennium120, CatPhan604, QC-3, QC kV-1 and FC-2. All 21 RT images and 88 CT slices used; one RTSTRUCT excluded.
- [x] 20 analysis jobs computed; numerical JSON, overlays and 25-page PDF retained locally. First kV non-monotonic MTF explicitly withheld from reliable interpretation; warnings retained. See docs/DICOM_PILOT.md.
- [x] All 110 source hashes unchanged; finite numerical outputs and 20 plots verified; independent DRGS/DRMLC arithmetic matched. Rendered PDF reviewed. Local code/docs checkpoint only; no push. Clinical acceptance, HD sample validation and platform integration remain separate work.

## DICOM integration - complete (local technical workflow)
- [x] Shared revision-checked linac defaults, scoped signed configuration/picker, asynchronous worker/progress and hash-checked PDF Open/download.
- [x] Recursive bounded classification and all requested phantom/test dispatch; explicit missing/ambiguous/unsupported handling. Two real sample runs each computed 20 jobs; 4,065 numerical values matched the pilot within 1e-9. Alternate planar classes verified for dispatch; no alternative clinical datasets validated.
- [x] 104 tests passed, including scope/CSRF/shared defaults/stale edits/confirmation, lifecycle guards, PDF integrity and rollback. Two browser sample runs generated/opened independent reports; 22-page PDF and desktop/mobile layouts reviewed; all 10 planar class mappings checked. Missing static angles/optional rotational and Other behavior verified. Native PDF lock refused deletion and restored staged files; closing only fixture PDFs allowed cleanup. Synthetic QA/artifacts purged; fixture accounts/site/linac/templates retired.
- [x] Combined restore with DICOM outputs verified 34 tables/112 files; final post-cleanup restore verified 34 tables/59 files (`20261126T034304Z-07270a`). All 110 original input hashes unchanged; no pending migrations. Website refreshed; local checkpoint only, no GitHub push.

## Scene2 login intro - complete (single-scene trial)
- [x] Centered four-edge feathered alpha animation and sequential login reveal; skip/Escape, reduced-motion/no-JS/alpha/media/controller fallback and once-per-tab behavior.
- [x] Real-browser playback and timed fade screenshots; 1440/768/390px with three themes, repeat entry/no media refetch, skip, no-JS, reduced motion, opaque decoder, failed media/controller and invalid login verified. 104 existing tests passed; restore verified 34 tables/59 managed files (`20261126T163401Z-6b7b67`). See docs/LOGIN_INTRO.md. Local checkpoint; no push.

## Theme intro variants and brand replay - complete
- [x] Three palette/alpha-calibrated transparent assets generated and verified; current theme selects exactly its asset. Source/build settings and decoder alpha samples retained locally.
- [x] Logo/title /intro/ replays every click, including mid-play. Anonymous sign-in and authenticated Continue to QA paths preserve current identity/theme; reduced-motion/no-JS/media-error bypass remains.
- [x] Browser verified all three real saved themes, matching video/background RGB, muted decoded alpha, repeated clicks, completion/return, mobile and fallbacks. 107 tests passed. Synthetic account retired; combined restore verified 34 tables/59 files (`20261126T164928Z-ed8a1a`). Docs maintained; local checkpoint, no push.

## Four-scene intro pool - complete
- [x] Nine new theme-matched VP9-alpha assets rendered, visually inspected and fully decoded; source hashes unchanged. Approved Scene2 assets retained; 12 files total.
- [x] Independent random scene selection followed by theme lookup; only one selected asset loads. 12-second overall watchdog accommodates longest scene; feathering/reveal/access rules unchanged.
- [x] Browser verified all 12 combinations, natural ended event for each scene, all four mobile choices, replay/skip, reduced-motion/no-JS and failed media. 108 tests passed; combined restore verified 34 tables/59 files (`20261126T170005Z-a20f5f`). Docs/provenance updated; local checkpoint only, no push.

## Historical monthly import - completed November 27
- [x] Conservative matching, original-byte preservation, reviewable naming/date and active template selection.
- [x] Scoped batch upload/review/commit; year book and dated folder creation with provenance and trend eligibility.
- [x] Automated/browser/sample preservation, lifecycle/backup restoration and documentation/checkpoint.

Verification: 118 regression tests passed, including 10 focused import tests; browser/native/paired-restore evidence in docs/HISTORICAL_IMPORT.md. Monthly only; uncertain bindings require review. Native Excel verified 138 proposed names in the sample; no source edits.

## November 27 follow-up
- [x] Photon naming aliases, newest-run-first QA cards and Northern Hemisphere seasonal monthly covers. 120 regression tests passed, including twelve focused import/shelf tests. Synthetic seasonal covers visually checked; paired backup restoration verified. Cleanup remains pending scope clarification.
- [x] Admin cleanup examples reviewed, archive approach approved and implemented; evidence below.

- [x] Inspected user-named storage folders and database references: all listed files are referenced; 15 of 17 golden files belong to deleted templates. Saved docs/STORAGE_CLEANUP_PROPOSAL.md.
- [x] Archive root/retention approved November 27.
- [x] Implemented admin preview/confirmation and automatic golden archival. Applied approved cleanup: 53 files archived, six listed folders removed from AllSites, only two current golden files remain. 127 regression tests passed; retained hashes and paired two-root restoration verified. See docs/STORAGE_CLEANUP_PROPOSAL.md.

- [x] Imported workbook filenames use QA_YYYY_MM.xlsx from the confirmed period; repeat folders preserved. Verification recorded in CHANGELOG.

## Legacy-label normalization
- [x] Normalize authorized ODI headings and QA outcome labels/formula outputs/format checks for all pending and future imports; preserve original and numeric criteria.
- [x] Verify source preservation, flags, idempotency, review/commit provenance and stale tokens; application snapshot has 11 pending previews and no completed historical imports.

Legacy-label verification: 131 regression tests passed; final focused tests, browser review of all 11 pending uploads and native Excel checks passed. Uploaded bytes remained unchanged; no live imports completed. See docs/HISTORICAL_IMPORT.md.

- [x] Deleted 11 requested pending previews/upload copies; zero remain. Added and browser-verified Cancel import, with tests for permissions/CSRF, audit rollback and completed-source protection.

- [x] Fixed formula-linked mechanical outcomes: November 69/69 expected references verified, 18 recovered; overall 159/234. Source/template untouched, 136 regression tests passed, browser bindings and paired restore verified.

- [x] Fixed content-defined D1/E/F/G matching. November D 36/36, E 19/19, F 20/20, G 7/7; overall 221/234. All 141 tests passed; 127 expected references, browser bindings, source preservation and paired restore verified.

- [x] Missing section-label copy implemented with preview/provenance and safe named-blank/additive-tab handling. 147 regression and 21 focused tests passed; sample/native/source preservation and paired restore verified.

- [x] Approved five equation video panels: transparent theme assets, bounded floating playback and browser lifecycle/fallback checks; see docs/PHYSICS_BACKGROUND_PLAN.md.

- [x] November 30 approved trend formatting, compact month-by-energy tables and selective printing implemented. 151 regressions, synthetic browser/PDF checks and paired 36-table/155-file restore passed.

- [x] Update Tracking Items review and filename-free compact tables implemented. 155 regressions plus 5 final focused tracking tests passed; live review/cancel and compact table checks passed. Paired restore verified 36 tables/198 managed files.

- [x] Current-template selection implemented for new trend reports, with explicit historical mode and frozen policy provenance. Real-data read-only check: 43 retained workbooks, 86 retired 15MV output field observations excluded, zero unknown-name warnings; live form defaults/refresh and paired 36-table/242-file restore verified.

- [x] Compact report-form layout and Output default applied. Nine focused report tests passed; live desktop/mobile checks confirmed Output selection, two action sets, same-row month inputs and left-aligned tracking checkbox. Both refresh actions and paired 36-table/178-file restore passed.

- [x] Output table precision changed to three decimals; output axes retain two decimals.

- [x] Agility160/Synergy80 choices and PF dispatch added. Built-in 80×5/40×10 mm pair geometry and four synthetic worker results verified, 162 tests/live dropdowns passed, migration 0039 applied and pre/post paired restore verified. Representative clinical acquisitions remain unvalidated.

## Introduction/demo production
- [x] Draft charcoal/blue structure and workflow diagrams with light/editorial variants; self-check and browser review passed. See https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/PRODUCTION_PLAN.md.
- [x] User approved the structure/workflow diagrams.
- [x] Drafted 569-word English narration, 25-shot/5:56 capture plan and recording checklist; audio/timings remain unmeasured.
- [ ] User review of the v2 product-reveal narration/shot list and proposed 2:25 runtime, then a 20–30 second shelf-opening sample.
- [x] Capture screens, review voice/music, build HyperFrames preview, and render after approval — completed; see https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/EXPORT.md.

- [x] Fixed overlapping 3D shelf click targets. Reproduced 2026→2025 / 2025→2024, then verified all four visible year labels, open/explicit close, keyboard and reduced motion; invalidated stale CSS and restarted preview. Book data untouched.

- [x] Charcoal open books now have white left/right pages, dark ink and white exposed 3D page stacks; live normal/menu and silver/crème checks passed. Paired restore verified 36 tables/264 files.

- [x] Revised demo from manual-style onboarding to a proposed result-first product film. Archived v1; v2 uses 12 scenes and preserves factual scope. Audio/film execution still pending.

- [x] Reviewed first shelf recording: usable sharp source, effectively silent, no >100ms frame gaps; requested cleaner hero take for cursor/menu/hold timing. See https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/recording-reviews/R02_take01.md.

- [x] R02 shelf take02 accepted: clearer pointer-away/open-book hold and card grid; full timestamps/decode/audio levels checked. Continue remaining capture groups; no further shelf retake required.

- [x] Reviewed combined Setting recording and extracted five silent 1080p/30fps source selects. All decode/format/duration and start/mid/end visual checks passed; original hash unchanged. Final montage timing/audio remains pending.


- [x] Reviewed Templates.mp4 and extracted four verified source selects; Excel customization insert remains pending. See https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/recording-reviews/Templates_take01.md.


- [x] Accepted Excel template take02 and retained a verified 16s source select. Next: QA creation and historical import capture.


- [x] Reviewed three QA workflow recordings and extracted five verified source selects; next DICOM dialog and completed PDF capture.


- [x] Reviewed DICOM setup/PDF recordings and retained six verified source selects; next trending capture.


- [x] Reviewed trending workflow/print-preview footage and retained five verified source selects. Core capture groups usable; voice audition and final assembly pending.


- [x] Generated first audio-only opening audition (Roderic, 15.4s); voice/pacing approval pending before full narration/mixing. See https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/VOICE_AUDITION.md.


- [x] Generated all remaining narration with approved voice, retained scene sources, verified decode and built audio-only review. Full narration listening review/music selection/mixing pending.


- [x] Full narration and soundtrack choice approved; selected Pixabay music downloaded with provenance and technical checks. Next: assemble first preview with musical extension and narration ducking.


- [x] Built and verified first editable 2:25 video preview with approved narration/music and real workflow footage. Browser playback checked; awaiting user pacing/mix review before final render. See https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/PREVIEW_REVIEW.md.


- [x] Replaced plain ending with website sketch → fade → logo/closing words; extended preview to 2:30 and verified. Awaiting revised-ending approval.


- [x] User approved revised film; exported delivery MP4 and verified actual duration, dimensions, frame count, full decode, sampled visuals and audio levels. See https://github.com/blueice9191/Linac_QA_Demo/blob/main/docs/demo/EXPORT.md.


- [x] Removed review label and extended workflow diagram across 2:07–2:18. Revised preview verified; replacement MP4 export pending.


- [x] Replaced synthetic closing composite with cropped Intro.mp4 website recording and visible top menu. Source preserved and preview verified; replacement export pending.


- [x] Exported and verified updated QA_Platform_Demo_v2.mp4; previous MP4 preserved.
