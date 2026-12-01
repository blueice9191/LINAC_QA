# QA Platform introduction/demo — review draft

## Agreed direction
- Story: a new site progresses from setup to its first QA and reports.
- English AI narration, target 5–6 minutes; screen-led walkthrough for administrators and QA staff.
- Master canvas: 1920 × 1080, 30 fps, 16:9. Charcoal/blue matches the existing website; no extra decorative effects over working screens.
- Diagrams first, then narration/shot list, then user screen recordings, audio review, editable HyperFrames preview, final render after approval.

## Stage 1 — diagram review
Primary diagrams are diagrams/structure-dark.html and diagrams/workflow-dark.html. Each is a self-contained editable HTML/SVG figure at 1280 × 720, suitable for later scaling to 1920 × 1080. Light and full editorial variants are supplied for review. STYLE_GUIDE.md records the approved local palette and system typography.

Structure uses nested ownership scopes, not runtime servers. Workflow uses a simplified process/flow view; actors and database detail are omitted to keep it introductory. Named source items remain separate; no measured efficiency or clinical-safety claims are made.

## Stage 2 — timed script and shot list (after diagram review)
| Chapter | Approximate allocation | Evidence to show |
|---|---:|---|
| Purpose and structure | 25 seconds | One organization, assigned machines, Excel-centered records |
| Setting | 85 seconds | Personal theme, organization logo/icon; admin adds site, linac/MLC/DICOM root, user and assignments |
| Templates | 60 seconds | Golden monthly/annual; inherit to linac, Open/Edit master, custom tracking selection |
| QA records | 65 seconds | Regular-user login, assigned linac, book, monthly/annual creation; reviewed monthly historical import |
| DICOM | 45 seconds | Folder/model dialog, analysis progress, generated technical-review PDF |
| Trends and print | 60 seconds | Inclusive month range, Output default, current-template selection, itemized charts/tables, print options |
| Close | 10 seconds | One machine's retained QA evidence |

Total: about 350 seconds. Exact shot lengths follow approved narration audio, not these estimates. Slow operations may be shortened with a visible elapsed-time edit; never imply an unmeasured processing speed.

## Recording handoff
Wait for the timed shot list before recording the full demonstration. Record separate clips per scenario rather than one long take. Capture the whole display when switching between browser, desktop Excel and PDF reader; capture the application window only for self-contained browser steps. Use 1920 × 1080, 30 fps, 100% browser zoom and a consistent window size. Keep 2–3 seconds of stillness before the first click and after each result. Leave narration out of the screen recording; record computer audio separately only if needed. Use demo site/user names and hide passwords. Keep the cursor deliberate and menus readable.

Proposed clip inventory (order/timing still draft):
01_intro; 02_theme; 03_logo; 04_add_site; 05_add_linac; 06_add_user_assignments;
07_golden; 08_inherit_master; 09_customize_excel; 10_update_tracking;
11_create_qa; 12_import_preview_confirm; 13_dicom_options; 14_dicom_pdf;
15_trend_range_sections; 16_trend_charts_tables; 17_print_options.

## Roles and fidelity
Record administrator setup and the regular-user QA workflow as separate sessions. Administrators can browse QA and generate reports; creating QA uses a regular account. Annual workbook copy/Open is supported; annual extraction/trending is pending. Historical import is monthly only. Direct Excel/Open runs on the local hosting Windows computer, not remote SharePoint. Workbook values shown must be labeled demo/retained examples, not newly performed measurements. DICOM PDFs are technical review, not clinical acceptance. Current-template tracking affects newly generated reports; saved reports remain frozen.

## Assembly responsibilities
You supply the screen recordings and review the content. I prepare the script, shot list, AI voice samples/audio, callout timing, diagrams, edits and HyperFrames composition. HyperFrames can combine footage, audio and overlays and export a single video; a separate manual assembly pass is not inherently required. Local encoding tools can handle media preparation or final technical conversion if needed.

No voice vendor/voice identity or music track has been selected. Review narration and background music before mixing them with the screen clips. Review the HyperFrames editable preview before final export. The HyperFrames desktop app can be used for later editing; it is optional.

## Current status
Diagrams drafted; self-check passed for all six variants. Browser review confirmed Segoe UI/system font rendering, content within 1280 × 720 bounds, primary diagram readability, and local mobile scrolling without page overflow. Connectors were manually reviewed for orthogonal routes, separated attachment points and no intervening node transit; the installed skill has no repository geometry-verifier script. No screen recordings, audio or final video have been produced or assembled. No application behavior, configuration, real templates or QA data is changed by this planning work.

HyperFrames preflight: usage-note command sent as disclosed; usage query returned a known plan. This establishes CLI availability, not successful video rendering. No project composition, voice generation, media upload or final render has started.

Optional: save the approved project-local style as a named reusable Diagram Design client profile after diagram review. Do not alter the installed/global style without that request.
