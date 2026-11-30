# Five animated equation background panels

Status: approved November 29; implemented and verified.

## Source assessment
The supplied MP4 is 720×1280 at 30 fps, 22.313 seconds, with audio. Five equation/illustration rows are stacked spatially and animate simultaneously throughout the clip: divergence, gradient, curl, Laplacian, and wave operator. Inspection contact sheet is local under output/equation_video/edit/inspection. Preserve the source bytes.

## Treatment
- Crop each row into an independent panel, keeping its formula and corresponding illustration together. Determine exact safe bounds from full-resolution frames and motion extents.
- Remove the near-black background with a soft alpha matte, preserving thin mathematical strokes and arrows. Produce alpha WebM assets suited to the existing background layer; verify decoded alpha and complete temporal coverage.
- Tune the five panels for charcoal, white/silver and crème themes. Match existing decorative line brightness; keep equation text readable and avoid harsh rectangles/edges.
- Mix sparse equation panels into the existing upward-drifting text/number pool, with at most a small number visible at once. Keep page controls readable, pointer events disabled and decorative accessibility semantics.
- Silent playback; preserve current motion setting, reduced-motion behavior and hidden-tab pausing. Load only selected theme/panel assets, with a static/error fallback.
- Verify source hashes, panel cropping across animation frames, alpha decode, all themes, mobile layout, lifecycle/cleanup and unchanged authentication/data behavior. Update documentation, verify paired backup restoration and create a local checkpoint. No GitHub push requested.

## Implementation and verification
Five paired diagram/formula crops render at 600px wide, 24 fps, 535 frames (22.292 seconds), without audio. Original source SHA-256: `160f9f390599f74201db4863687302957a9d21a5a7665f2acbf359ccd6b03453`; unchanged after rendering. See scripts/media/build_equation_panels.py and static/media/equations/manifest.json for crop, color, asset hash and size evidence. Intermediate reviews stay in ignored output/equation_video/edit.

A separate bounded particle layer retains the existing MathML pool and technical SVGs. At most two panels on desktop or one on mobile float upward. Only selected panel/theme assets load. Theme changes dispose prior video sources; hidden tabs pause, pagehide releases resources, and pageshow restores the layer. Alpha decode or playback failure retains a transparent PNG poster. Reduced motion omits video panels entirely; the existing background switch omits the root and all panel media requests.

All 15 variants passed full ffmpeg decoding and Chromium playback/transparent-corner checks. Temporal composites were reviewed across each clip; these are raster crops, not newly typeset equations, and retain original visual quality (including faint source marks). Desktop/mobile layouts, theme changes, hidden/resume, pagehide/pageshow, reduced motion, failed-video poster and motion-disabled no-load behavior passed. Browser evidence is local under output/equation_video/edit. Chromium was tested; other browser decoders use the poster fallback if alpha is unavailable.

Paired database/file restoration passed: 36 tables and 67 managed files with matching hashes. No authentication, clinical data, workbook or database schema changes.

Regression: all 147 Django tests passed; system and JavaScript syntax checks passed. Accelerated browser arrivals confirmed a two-panel desktop/one-panel mobile cap; animation-end removed nodes and released video sources.
