# R02 shelf recording — take 01 review

Verdict: usable source footage; recommend one cleaner hero take before recording the remaining groups. Original file was not edited or assembled with audio.

## Measured
- Source: output/demo_video/recordings/R02_sites_shelf_take01.mp4
- Duration: 29.146 seconds; H.264, 1920 × 1152, approximately 5.46 Mbps.
- Variable frame rate: average about 27.57 fps; 802 frames. Median frame interval 36.37 ms; maximum 60.60 ms overall and 42.43 ms in the checked 17–22 second book section. No non-increasing frame timestamps; no gap over 100 ms. This is timestamp evidence, not a perceptual playback guarantee.
- AAC track is effectively silent: measured mean/peak -91 dBFS. Sound was measured, not listened to.
- SHA-256: 338c90e0ad8d3253dde22c08fc44c6c744380f0e7b4bc5eb3a32674ae36446a0
- A straightforward decode completed; the default null-output timing produced duplicate-DTS warnings, while source frame presentation timestamps are strictly increasing. Normalize to constant 30 fps for eventual assembly; do not treat the nominal 55 fps metadata as the actual delivery cadence.

## Visually reviewed
A whole-clip contact sheet, finer book-section sheet and full-resolution frames show crisp UI text, the charcoal theme, white open-book pages, site/linac selection and the QA-card grid. Browser tab/address controls occupy approximately the top 80 pixels. The source aspect is 5:3, not 16:9; a proposed 1920 × 1080 crop removing 72 pixels from the top should remove most browser chrome while preserving the product header. Final crop needs review at edit time; no crop/video conversion has been made.

Approximate useful regions (planning marks, not frame-accurate edit points):
- First half: signed-in intro/replay; potentially separate intro B-roll, not the R02 shelf proof.
- Around 18–22s: selected linac and closed shelf; cursor moves toward 2026.
- Around 22–24s: book opens and QA cards appear, but pointer hover exposes the left action menu.
- Around 24–29s: QA-card grid/scroll; briefly hovering cards exposes actions.

## One recommended retake
Keep take 01. For R02_sites_shelf_take02, start already on QA with the correct linac selected. Pause 2–3 seconds on the closed shelf, click the year, move the pointer to empty space above/beside the shelf, and hold the clean white pages for at least 3 seconds. Make one slow scroll to the first QA-card row, move off cards, and hold 3 seconds. End. About 15–25 seconds is sufficient; no intro replay or login is needed.

Use the same sharp capture settings. If convenient, set the capture canvas to 1920 × 1080 and fixed 30 fps. The existing 1920 × 1152/variable-rate source is still usable; fitting/cadence conversion can be done during editing. Keep browser zoom at 100% and add no narration/music/effects.

## Limits and next step
This was file/timestamp/audio-level and sampled-frame inspection, not a rendered HyperFrames preview or a final-film quality signoff. No patient/clinical acceptance claims arise from the footage. Review the cleaner shelf take, then proceed to the remaining capture groups. The account visible here is administrator, suitable for shelf browsing; later new-QA creation should use a regular primary-editor account as planned.
