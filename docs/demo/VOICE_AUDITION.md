# Narration — approved voice, full audio review ready

Current delivery status (December 3, 2026): approved film v2 is exported at 2:30, 1920×1080/30fps, with approved Roderic narration and soundtrack, an extended workflow-diagram hold and recorded website-intro closing. See [EXPORT.md](EXPORT.md) for the final artifact and measured checks. Earlier timings, proposals and pending steps below are retained production history; they do not indicate unfinished export work.

User approved the opening Roderic (Authoritative & Refined) voice and authorized all remaining narration. Reused the original opening P01/P02 bytes and generated P03–P12 from docs/demo/SCRIPT_SHOTS.json using the same voice ID. No wording changes. Opening approval does not establish approval of every generated line.

## Review audio

output/demo_video/recordings/edit/narration/full_narration_review.wav — 101.639 seconds, audio only. Generated speech/source durations total 92.839 seconds. Eleven review parts include the combined opening plus ten remaining sections, with 0.8s silence after each part. This is a listening sequence, not the final 145-second film timeline.

Original provider MP3s retained alongside generated.json and review_manifest.json (text, IDs, source hashes and durations). Review WAV uses 2 dB attenuation and 30ms boundary fades; no speech trimmed or time-stretched. All originals and review track decoded successfully; mono 44.1 kHz output. Audio-level checks are technical verification, not subjective listening approval. Upstream clipping cannot be repaired by attenuation. One transient P11 fetch failure was retried once successfully; completed sections were reused.

Voice/pacing/pronunciation review for the remaining lines is pending, especially DICOM, QA and linac. No music/video merge or final render. Music candidate selection remains pending. Generated audio/provider ledgers stay local and outside Git.
