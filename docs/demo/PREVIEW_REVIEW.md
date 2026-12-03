# First assembled preview — review 01

Current delivery status (December 3, 2026): approved film v2 is exported at 2:30, 1920×1080/30fps, with approved Roderic narration and soundtrack, an extended workflow-diagram hold and recorded website-intro closing. See [EXPORT.md](EXPORT.md) for the final artifact and measured checks. Earlier timings, proposals and pending steps below are retained production history; they do not indicate unfinished export work.

Editable HyperFrames composition: output/demo_video/recordings/edit/preview_v1/. Browser preview: http://localhost:3017/#project/preview_v1. 150 seconds, 1920 × 1080, 30 fps, twelve scenes. This is a first review composition, not a delivery MP4.

## Creative choices

Result-first story: real output chart → organization/shelf → Setting → template inheritance → Excel/tracking → new QA/historical import → DICOM/PDF → trends/print → workflow diagram → real logo/end line. Thirty visible source shots, with explicit retained-example and wait-shortened labels. Thirty-one crops were prepared; the first P11 crop was replaced by the approved workflow diagram. Structure and workflow diagrams reuse approved SVG source. No product UI, measurements, thresholds or medical results invented. Gold/master demo and retained measurement examples remain distinct.

Approved Roderic narration reused unchanged. The opening file spans P01/P02; P02 starts at 8s to fit its delivery, and P03–P11 retain their scene bounds; the revised P12 ends at 150s. Music is the selected Pixabay track, extended to 145s with a 1s crossfade from its first 70s into its last 81s, preserving the ending. Music volume envelopes fall under each voice and rise in gaps. No generated chimes, alarm sounds or fake analysis-speed claims.

## Verification and limitations

HyperFrames 0.10.10 check passed: zero lint/runtime/layout/contrast/craft errors; nine layout samples and five contrast samples. Supporting labels enlarged to 28px; corrected wide trend title spacing. One retained warning: thirty root video clips make the timeline dense. Twelve graphics scenes remain separate/editable, and footage/voice/music have distinct lanes; no functional failure.

A full review snapshot pass produced beat, seam and phone sheets. Scene midpoints and representative cut/phone sheets were visually inspected, then updated frames for all twelve scenes plus the corrected payoff. This was sampled review, not a claim of full real-time viewing. Persistent browser preview loaded 02:25 and Play advanced to 00:04; paused for user review. Local HTTP and actual browser availability verified. All media stays local; no film uploaded/published.

Audio reference mix mirrors authored timing/linear gain ramps: 150s, -19.3 LUFS integrated, -3.9 dBFS true peak, 5.7 LU loudness range. This is a technical reference, not a HyperFrames delivery render. Sound was measured, not heard; user must judge the music-extension seam, speech balance and cadence. Do not call the combined mix approved merely because source voice/music were approved.

Weakest visuals: some source reports scroll rapidly, and dense tables/diagrams require desktop/fullscreen viewing. A later pass can replace a scrolling moment with a held original report frame and tighten repetition after user feedback. The preview deliberately prioritizes real screen evidence over flashy invented UI. Final rendering, final loudness/mastering and complete playback review remain pending.

## Rebuild and review

Tracked source scripts/EDL: docs/demo/production/. Run build scripts from repository root, retaining the referenced original recordings and approved audio locally. build_assets.py creates crops; build_composition.py creates scenes/audio bed; verify_audio_mix.py uses the existing isolated NumPy runtime for a reference-only mix. Project media, local brand icon and generated files are excluded from Git. The registry browser-device-stage component was inspected; its restrained stage/border concept was adapted for real footage, with no skeleton/fake screen inserted. No site/database/workbook changes.

Use Play and fullscreen in the preview. The HyperFrames desktop app can also edit this project; opening it there requires stopping the managed browser preview first. Final render waits for preview approval.


## Revised ending — website intro sketch

User requested the website intro before the final logo/words. Closing now spans 138–150s. Reuses static/media/linac-intro-scene2-charcoal.webm unchanged (hash/source recorded locally), the actual templates/qa/precision_background.html SVG and the website’s four-sided feather mask. Finite GSAP timelines adapt the orbit, wave, beam, scan and detector motion; no random scene selection in the film, no website/authentication changes. Background remains behind the lockup.

Sketch is visible 138.2–142.466s and fades over its last 0.52s; logo/text reveal begins 142.8s. Approved closing voice is delayed to 143.85s, unchanged bytes. Full film is 2:30, adding five seconds; other scenes unchanged. Music extension updated for the longer ending. Original frame/voice sources retained.

Revised full check: zero errors in lint/runtime/layout/contrast/craft. Two understood lint warnings: existing root timeline density and composition-local sketch start=0.2s (intentional local timing). Seven closing snapshots reviewed through video motion, feathering, fade and held lockup. Updated reference audio measured, not subjectively listened to. New ending/mix still await user viewing approval; no final MP4 export.

Rebuild: run production/update_closing.py after build_composition.py; the closing patch is repeatable and retains all earlier scene content. The browser preview remains the review surface.


User approved the revised preview and requested export. Delivery MP4 completed and verified; see EXPORT.md for final-file measurements and review limitations.


## Post-export revision — clean header and readable workflow

User requested removal of REVIEW 01 and more reading time for the workflow diagram. Removed the header label from the composition, and removed P11’s repeat Excel/trend videos plus their source labels. The existing workflow SVG now holds for the full P11 interval, 127–138s (2:07–2:18), then cuts to the approved sketch ending. Total duration stays 150s; narration, music, all other scene content and source files unchanged.

Full composition check passed with zero errors in lint/runtime/layout/contrast/craft; the same two understood lint warnings remain. Five updated frames visually checked: clean header at 1.5s, workflow at 128/132/137.5s, and sketch at138.5s. Intentional reading hold retained. The previously exported QA_Platform_Demo.mp4 remains the previous version; this change is in the editable preview and awaits re-export. No external feedback attempted.

Rebuild sequence: build_assets.py → build_composition.py → update_closing.py → update_workflow_hold.py. Existing source media and prior export retained locally.


## Recorded website intro replaces reconstructed closing

User supplied Intro.mp4 and requested its actual website view, including the top navigation. Replaced P12's reconstructed SVG/alpha composite with the recorded intro segment, source 4.05–8.80s. This includes the sketch's actual fade, stops before the Continue panel returns, then holds the last clean website frame beneath the existing logo/tagline reveal. Menu stays visible throughout P12. Crop removes browser chrome, thin window side edges and bottom prototype notice; source values/text/colors unchanged. Original Intro.mp4 (11.063s,1920×1152) remains untouched; hash and cut/crop in recordings/edit/intro_recorded/provenance.json.

New video is silent 1080p/30fps, 12 seconds, full decode/duration checks passed. Website menu and scientific background are real captured pixels, not mock UI. The final background is a held frame after the sketch; do not describe that portion as live motion. The real Skip intro control remains during the active sketch where captured. Previous source assets retained.

Composition gate passed with zero lint/runtime/layout/contrast/craft errors and one understood root timeline-density warning. Closing snapshots checked for menu visibility, footer removal, sketch fade and logo placement; refined side-edge crop inspected afterward. Total 2:30, extended workflow 2:07–2:18, clean header and all audio timing remain unchanged. Existing MP4 is the prior export and has not been overwritten. No website/database edits.

Rebuild sequence now adds update_recorded_intro.py after update_workflow_hold.py. Revised preview awaits user review before replacement export.


User requested export of the latest revisions. QA_Platform_Demo_v2.mp4 is complete and verified; previous export preserved. See EXPORT.md.
