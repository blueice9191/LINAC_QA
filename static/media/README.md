# Four-scene login intro assets

User-authorized edge-only derivatives of the supplied linac footage. Original MOV is not included in Git. Each asset: 486x864 VP9-alpha at 30 fps, silent. Original footage/segmented clips, alpha masters and diagnostics remain in ignored output/video_scenes/edit. Only the selected scene/current theme is requested per intro; other assets are not preloaded.

Theme calibration is unchanged from the approved Scene2 trial: charcoal RGB(120,184,223) at alpha gain 0.24; silver RGB(56,106,148) at 0.24; creme RGB(153,118,72) at 0.26. These match the existing precision-background palettes. CSS supplies the four-sided feathering and fade-out/reveal.

Reproduction: use `.runtime/pylinac-py313/Scripts/python.exe scripts/media/build_intro_scenes.py --scene N` with the local segmented source present. Scene2 retains its previously approved render. Builder uses Canny sigma1.6, thresholds0.045/0.115, connected-component minimum10 pixels, antialiased alpha and normal edge margins. It verifies original segment hash, all full decodes and sampled alpha. Review metadata resides in each local sceneN_sketch/settings.json (Scene2 themes/settings.json).

| Scene | Theme | Seconds | Bytes | SHA-256 |
|---|---|---|---|---|
| 1 | charcoal | 4.667 | 1278254 | f538f09e5b878e4996dfff0d546fa6e0fe6395b3183c0e80f054434fc388454a |
| 1 | silver | 4.667 | 1277282 | 4f5afe1fcb6c3004e6f32812f2e4835bfca240cf432d136093cdaf8e8acbe852 |
| 1 | creme | 4.667 | 1379395 | 4e47af01d6674e30c4d09feb569d449b41bc36c83aa2e58da011b3c21200b308 |
| 2 | charcoal | 4.267 | 1060228 | fff3a563b17acb6a3dbf4fd7e77799169b442efda64acfb1b4120576c38acb0d |
| 2 | silver | 4.267 | 1059742 | 8df76a410ab6e0d884bfcd69f41e5803a95d2f110e2736f4bced2edd93d90a1b |
| 2 | creme | 4.267 | 1138551 | eb87c3e969f655d66b9be4c95e74109f128cd6dd8cdd17d52498702b280dd569 |
| 3 | charcoal | 6.067 | 1204679 | 91ed20bfd09c13b285078c28581bfd377dd866549103994491f0493a54163e28 |
| 3 | silver | 6.067 | 1203707 | f504b12172d2d07f0cd88b3e6298467b1b506576e7ccdfbf974e402f930de29f |
| 3 | creme | 6.067 | 1310006 | c04c0169a411f437e2b249f1d5d70d568cc5fc5b14fb45cbe45a2ac2246b82aa |
| 4 | charcoal | 6.467 | 1224070 | 9618ac035dfed4392aa15d60efd1093c7e925328bf3abb565ce90c65bf7e7d83 |
| 4 | silver | 6.467 | 1223098 | 053cbec033fd7ce2e6ab870d83fbdab826b63682f2dcbbc9563d1c82b2e84548 |
| 4 | creme | 6.467 | 1312253 | 8582c6bb6fe9e895cf35d259e06bab37276ddb0ad25e87aff5d7f65b98933eaa |
