# Scene2 login intro assets

User-authorized derivatives of the supplied linac footage, Scene2 (source time 4.668333-8.933333 seconds). Original MOV is not in Git. Each asset is 486x864 VP9-alpha, 128 frames / approximately 4.267 seconds, silent. Full source/build/masters remain local under ignored output/video_scenes/edit/scene2_sketch; selected production assets are tracked so a checkout works.

The November 26 follow-up replaces the original bright blue asset with three calibrated variants. Line RGB is taken directly from each existing .precision-background palette; alpha gain scales the approved edge master before encoding. Original four-side CSS feathering remains. Slight alpha overshoot from lossy encoding is retained; real browser decoded samples verified below alpha 100/255.

| Theme | Line RGB | Alpha gain | Bytes | SHA-256 |
|---|---|---|---|---|
| charcoal | [120, 184, 223] | 0.24 | 1060228 | fff3a563b17acb6a3dbf4fd7e77799169b442efda64acfb1b4120576c38acb0d |
| silver | [56, 106, 148] | 0.24 | 1059742 | 8df76a410ab6e0d884bfcd69f41e5803a95d2f110e2736f4bced2edd93d90a1b |
| creme | [153, 118, 72] | 0.26 | 1138551 | eb87c3e969f655d66b9be4c95e74109f128cd6dd8cdd17d52498702b280dd569 |

Only the current theme asset is requested. All three preserve genuine transparency. Other scenes/random selection remain pending.
