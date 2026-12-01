# QA Platform introduction — production specification draft

Status: narration/shot-list review, not an implemented HyperFrames composition.

Selected story: new site → assigned linac/team → customized template → QA records → technical review and trends. Audience: administrators and QA staff.

## Composition targets
- 1920 × 1080, 30 fps; planned duration 356 seconds / 10680 frames (05:56).
- Shot timing and copy: SCRIPT_SHOTS.json is the single source of truth. Current timing is estimated until approved voice audio is measured.
- 569 spoken words at an estimated 125 words/minute; action/inspection holds occupy the remaining time.
- Screen footage is the primary image. One chapter/shot per eventual sub-composition; stable media IDs and swappable asset paths.
- Product-derived palette: charcoal #19191c, surface #252528, ink #f5f5f7, accent #83bbff. Typography: existing website system sans; video font files must be bundled or resolve through HyperFrames supported fonts before render.
- Titles/callouts ≥28px at 1080p; one main callout at once, held ≥3 seconds. No captions selected yet; do not burn a transcript into the footage by default.
- Prefer straight cuts. Optional 0.2-second crossfades between chapters; no new floating particles, glow, fake dashboards or repeated slide-up transitions. Existing product background motion may appear naturally in the recording.
- Focus crops/zooms 1.2–1.6× over approximately 1.5–2 seconds only where readability requires them; do not crop the button and resulting evidence apart.
- Key labels in the 80% title-safe area, meaningful action within the 90% action-safe area where framing allows. Real UI can extend to frame edges; crop/callouts must preserve the relevant control.

## Audio
English AI narrator, calm instructional delivery; provider/voice not selected. Approve a 20–30 second voice sample before generating the full track. Music is optional and must be separately reviewed before mixing. No fake mouse clicks or clinical-device sounds are required. Do not render final media until narration/music and preview are approved.

## Capture and truth
Use real screens, preserve retained-example provenance, and label shortened waits. Clinical acceptance is not claimed. Direct Excel/Open is a local hosting-computer function. Annual extraction/trending is not implemented. Separate administrator setup from regular-user QA creation. See RECORDING_CHECKLIST.md.

## Render gate
After footage/audio review: create editable HyperFrames scene files, run check and snapshot/review, open the preview for approval, then render. No composition/render exists yet; CLI preflight alone is not a render validation.
