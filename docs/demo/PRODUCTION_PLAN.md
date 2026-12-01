# QA Platform introduction/demo — review draft

## Agreed direction
- Story: a new site progresses from setup to its first QA and reports.
- English AI narration, target 5–6 minutes; screen-led walkthrough for administrators and QA staff.
- Master canvas: 1920 × 1080, 30 fps, 16:9. Charcoal/blue matches the existing website; no extra decorative effects over working screens.
- Diagrams first, then narration/shot list, then user screen recordings, audio review, editable HyperFrames preview, final render after approval.

## Stage 1 — diagram review
Primary diagrams are diagrams/structure-dark.html and diagrams/workflow-dark.html. Each is a self-contained editable HTML/SVG figure at 1280 × 720, suitable for later scaling to 1920 × 1080. Light and full editorial variants are supplied for review. STYLE_GUIDE.md records the approved local palette and system typography.

Structure uses nested ownership scopes, not runtime servers. Workflow uses a simplified process/flow view; actors and database detail are omitted to keep it introductory. Named source items remain separate; no measured efficiency or clinical-safety claims are made.

## Stage 2 — timed script and shot list
Diagrams approved by the user. Narration and shot list are now review drafts:
- script-review.html — browser-readable narration, with expandable capture instructions.
- NARRATION_SCRIPT.md — 569 spoken words across 25 scenes.
- SHOT_LIST.md — scene times, frame ranges, roles, capture steps and file stems.
- RECORDING_CHECKLIST.md — data/account preparation, capture settings and first test clip.
- SCRIPT_SHOTS.json — source of truth for copy and planned timing.
- SPEC.md — production targets and later HyperFrames constraints.

Planned runtime: 356 seconds (5:56), 10,680 frames at 30 fps. Estimated speech at 125 words/minute is 4.55 minutes; the balance is for actions and inspection. Audio has not been generated or measured. The shot manifest supersedes the preliminary chapter budgets.

## Recording handoff
Review the timed script/shot list first, then record the short 03-theme technical sample before the full demonstration. Record separate clips per scenario rather than one long take. Capture the whole display when switching between browser, desktop Excel and PDF reader; capture the application window only for self-contained browser steps. Use 1920 × 1080, 30 fps, 100% browser zoom and a consistent window size. Keep 2–3 seconds of stillness before the first click and after each result. Leave narration out of the screen recording; record computer audio separately only if needed. Use demo site/user names and hide passwords. Keep the cursor deliberate and menus readable.

File stems, alternate takes and split captures are defined in SHOT_LIST.md; avoid a separate competing clip list.

## Roles and fidelity
Record administrator setup and the regular-user QA workflow as separate sessions. Administrators can browse QA and generate reports; creating QA uses a regular account. Annual workbook copy/Open is supported; annual extraction/trending is pending. Historical import is monthly only. Direct Excel/Open runs on the local hosting Windows computer, not remote SharePoint. Workbook values shown must be labeled demo/retained examples, not newly performed measurements. DICOM PDFs are technical review, not clinical acceptance. Current-template tracking affects newly generated reports; saved reports remain frozen.

## Assembly responsibilities
You supply the screen recordings and review the content. I prepare the script, shot list, AI voice samples/audio, callout timing, diagrams, edits and HyperFrames composition. HyperFrames can combine footage, audio and overlays and export a single video; a separate manual assembly pass is not inherently required. Local encoding tools can handle media preparation or final technical conversion if needed.

No voice vendor/voice identity or music track has been selected. Review narration and background music before mixing them with the screen clips. Review the HyperFrames editable preview before final export. The HyperFrames desktop app can be used for later editing; it is optional.

## Current status
Diagrams approved. Narration, timed shot list, recording checklist and specification drafted; script review pending. All six diagram variants passed self-check. Browser review confirmed Segoe UI/system font rendering, content within 1280 × 720 bounds, primary diagram readability, and local mobile scrolling without page overflow. Connectors were manually reviewed for orthogonal routes, separated attachment points and no intervening node transit; the installed skill has no repository geometry-verifier script. No screen recordings, audio or final video have been produced or assembled. No application behavior, configuration, real templates or QA data is changed by this planning work.

HyperFrames preflight: usage-note command sent as disclosed; usage query returned a known plan. This establishes CLI availability, not successful video rendering. No project composition, voice generation, media upload or final render has started.

Optional: save the approved project-local style as a named reusable Diagram Design client profile after diagram review. Do not alter the installed/global style without that request.

Script verification: all 25 scene ranges are contiguous from frame 0 through frame 10,680 (exclusive), with positive duration and estimated speech inside each slot. Browser review showed 25 narration sections/expandable instruction panels, no desktop/mobile page overflow, and readable primary typography. No audio-measured timing or video playback has been verified yet.
