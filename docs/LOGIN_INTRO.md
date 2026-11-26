# Four-scene login intro - November 26, 2026

All four approved source scenes are now available, with charcoal/silver/creme variants. One scene is chosen independently at random on automatic entry or each explicit logo replay; a random choice may repeat. Only its current-theme video is loaded.

## Behavior
- Anonymous GET login entry plays one randomly selected muted scene once per tab session. Existing precision background (beam, rotating circle, waves, equations) stays visible behind the transparent video.
- Video centered in the visible page, sized to viewport height with four-sided intersecting CSS alpha masks. At the end: 520 ms video fade, followed by a 600 ms sign-in reveal starting at 500 ms. Login becomes interactive at 520 ms; username focus is restored without scrolling.
- Skip intro or Escape reveals sign-in immediately. Reduced-motion preference bypasses playback; changing it during playback also reveals the form. Invalid login POST responses never replay the intro. No-JS defaults to the original visible form.
- A real decoded-alpha corner probe rejects decoders that discard transparency. Playback rejection/media failure, 3.2-second loading timeout and independent 12-second head-bootstrap watchdog fail open. Repeat entry does not request the video again. Session-storage restrictions bypass enhancement.

## Implementation
`templates/registration/login.html` and login-only head bootstrap/controller/CSS. `templates/base.html` adds only an optional head block. Production theme variants `static/media/linac-intro-scene{1,2,3,4}-{charcoal,silver,creme}.webm` have provenance/calibration in that folder's README. Originals, PNG masters and review exports remain under ignored output/video_scenes. Authentication, logos, site data, personal preferences and existing background scripts are unchanged.

## Verification
- Browser: real playback/alpha and timed playing/revealing/ready screenshots; centered at 1440/768/390px in charcoal/creme/silver; skip/repeat, reduced motion, no-JS, media failure, missing controller watchdog, opaque-decoder rejection and invalid sign-in.
- Existing 104 QA regression tests passed. Combined backup/restore verified 34 tables/59 managed files (`20261126T163401Z-6b7b67`). No migrations or live account/configuration edits.
- Screenshot/inspection evidence: output/playwright/login-intro and .taste-skill/login-intro-final (local/ignored). Existing Apple system typography/button shadow and intentional technical background/mask gradients are retained; poster omitted because the decorative layer stays invisible until an actual alpha-capable frame is ready. Small footer/decorative math text is an existing intentional inspector warning.

First load transfers only the current theme asset (approximately 1.01-1.32 MiB). Unsupported decoders get immediate sign-in rather than an opaque video rectangle. This trial does not establish Safari-specific transparent-video support; runtime capability checking is used instead.


## Theme variants and brand replay follow-up
- Charcoal uses RGB 120/184/223 at alpha gain 0.24; silver uses 56/106/148 at 0.24; creme uses 153/118/72 at 0.26. RGB matches the respective existing precision-background color. Gains bring line contrast near background orbit/wave strokes; four-sided feathering is unchanged. Original bright asset is replaced, not layered underneath.
- The header logo/title targets `/intro/`. Anonymous users go to explicit-replay sign-in; authenticated users retain identity/theme and see Continue to QA after the animation. Explicit replay bypasses the session marker on every click, including a click during playback, while reduced-motion and failure safeguards remain. Automatic first-entry behavior stays once per tab.
- Browser verification used a synthetic account to save all three themes through Setting, inspect the actual selected asset/background color and decoded low-alpha pixels, repeat logo clicks, finish playback/Continue to QA and inspect mobile replay. Fresh contexts verified explicit reduced-motion/no-JS/media-failure paths. Existing accounts/preferences untouched; test account retired with audit history.
- Local evidence: `output/playwright/intro-themes`, `.runtime/intro-theme-browser.txt`, and `output/video_scenes/edit/scene2_sketch/themes/{generate.py,settings.json,alpha_checks.json}`. Decoded samples retain transparent pixels; 99th-percentile alpha 64/255 for charcoal/silver, 70/255 for creme. Runtime browser first-frame peaks were 71/255,71/255,77/255. No clinical/workbook data changed.

Follow-up verification: 107 tests passed; combined restore 34 tables/59 files (`20261126T164928Z-ed8a1a`). Synthetic theme-review account retired with audit history.


## Four-scene expansion
Scenes1/3/4 were built with the same approved extraction and palette/alpha settings, preserving Scene2's existing render. Nine new assets plus the existing three form the 12-entry shared JSON manifest. The controller chooses a scene uniformly from its keys with Math.random, then resolves only the selected theme URL. Scene durations: 4.667 / 4.267 / 6.067 / 6.467 seconds. The overall watchdog is 12 seconds so loading plus the longest clip and sequential reveal fit; the independent 3.2-second loading fallback remains.

Rebuild script: scripts/media/build_intro_scenes.py --scene N, using the isolated analysis Python and local segmented source. Source hashes remain unchanged. All nine new assets were fully decoded with libvpx-vp9 and sampled alpha verified. Review settings/images live under ignored output/video_scenes/edit/scene{1,3,4}_sketch; combined review sheet: output/video_scenes/edit/four_scene_themes.jpg. Production asset hashes, sizes and durations are in static/media/README.md.

Browser verification exercised all 12 combinations using deterministic test-only random inputs, checked selected filenames and that no other asset was requested, observed each scene's natural ended event before reveal, tested all four mobile scenes, repeated logo replay, reduced motion/no-JS and failed media. Deterministic test values do not change production random selection. Evidence: .runtime/four-scenes-browser.txt and output/playwright/four-scenes.

Four-scene verification: 108 tests passed; combined restore verified 34 tables/59 managed files (`20261126T170005Z-a20f5f`). No schema, authentication or live preference changes.
