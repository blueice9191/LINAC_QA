# Screen-recording checklist

## Before recording
- [ ] Review NARRATION_SCRIPT.md and SHOT_LIST.md. Approve/correct the wording first.
- [ ] Use an isolated demo instance/copy for organization-wide logo changes and setup. No assistant changes to the live configuration are part of this task.
- [ ] Prepare an administrator and a regular demo user. Use regular login as the primary editor when creating QA.
- [ ] Prepare Demo Site / Demo Linac. Its serial and MLC type must match the demonstration workbooks/acquisition; a fictional serial can cause saved-result identity checks to exclude those files.
- [ ] Have monthly and annual golden templates, an active monthly linac master and (for the annual shot) an annual linac master. Use dedicated demo copies for modifications.
- [ ] Have older monthly spreadsheets with original dates and known source identity, preferably covering several months. Do not invent historical measurements/dates to produce an attractive curve. A single point is acceptable if that is the available evidence.
- [ ] Know which import matches/unresolved items are expected and have a suitable reviewed example for confirmation.
- [ ] Have a verified example DICOM folder and its actual MLC and phantom selections. Synthetic evidence must be labeled synthetic; retained example measurements must be labeled retained examples.
- [ ] Have a completed DICOM PDF available as a fallback view, with provenance clear. Do not imply it came from a different run.
- [ ] Use demo staff details or crop identifiable staff fields in the edited video. Never capture passwords, tokens or private notifications.

## Capture setup
- [ ] 1920 × 1080, 30 fps; keep the display/window dimensions consistent.
- [ ] Browser zoom 100%, maximized; dark charcoal is the main presentation theme.
- [ ] Use whole-display capture for browser → Excel → PDF transitions. Window capture is fine for browser-only steps.
- [ ] Keep microphone narration off. We will generate and synchronize the approved English voice separately.
- [ ] Disable desktop notifications and keep unrelated windows out of the capture.
- [ ] Move the cursor deliberately; leave 2–3 seconds of stillness around each action/result.

## First technical sample
After script review, record **03-theme** first: about 20–30 seconds showing the theme choices and returning to charcoal. Send that sample for a readability/size/cursor check before recording all scenarios.

## Files and handoff
Create `output/demo_video/recordings/` inside this project (generated media stays out of Git). Use the file stems from SHOT_LIST.md, with `_take01`, `_take02`, etc. MP4/MOV/WebM is acceptable; keep original-quality recordings and do not add transitions or music. Put retakes in separate files. Include a short note listing skipped steps, saved-versus-preview-only actions and any wait that was omitted.

The planned stems run 03-theme through 25-close; S01/S02 use the diagrams. Split multi-application and long-result views as indicated in the shot list. No need to record everything in one session.

## Review gates
1. Script/shot-list review.
2. One technical screen-capture sample.
3. Remaining footage and missing-shot review.
4. Voice sample, full narration and music review (if music is used).
5. Editable HyperFrames preview.
6. Final render only after preview approval.

No audio or final video has been generated at this stage.
