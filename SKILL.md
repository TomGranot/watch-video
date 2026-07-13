---
name: watch-video
description: Watch and understand local video files or supported public video URLs by retrieving creator-provided or automatic platform captions, building timestamped visual contact sheets, inspecting important moments at finer frame intervals, and reporting grounded conclusions. Use when the user asks to watch, analyze, summarize, explain, review, compare, chapter, or find moments in a video. Do not use for editing, generating, grading, caption burning, uploading, publishing, or thumbnail creation.
---

# Watch Video

Build a timestamped account of what the video shows, says, and supports. Keep observations, spoken claims, and inferences separate.

## Requirements

Require `ffmpeg`, `ffprobe`, `yt-dlp`, Python 3.10+, and Pillow. Resolve `SKILL_DIR` to the directory containing this file. If Pillow is missing, install it from `$SKILL_DIR/requirements.txt`. Do not bypass DRM, paywalls, or access controls.

## Workflow

1. Create a dedicated analysis directory. Never modify the source video.
2. Acquire the source and platform captions:

   ```bash
   python "$SKILL_DIR/scripts/acquire.py" <video-path-or-url> \
     --output-dir <analysis-dir> [--language en]
   ```

   For URLs, prefer creator-provided captions, then automatic captions. If neither exists, record `transcript unavailable`; do not start a paid transcription service without the user's approval. For local files, detect same-name `.vtt`, `.srt`, or `.json3` sidecars.

3. Read `<analysis-dir>/source.json` and `<analysis-dir>/transcript.md` when present. Treat captions as speech evidence, not visual evidence.
4. Build a coarse visual index:

   ```bash
   python "$SKILL_DIR/scripts/sample_frames.py" <video-path-from-source.json> \
     --output-dir <analysis-dir>/visual-overview --mode overview --scene-threshold 0.32
   ```

5. Open every contact sheet listed in `visual-overview/index.md`. Record visible events, demonstrations, slide changes, on-screen text, and notable mismatches with the transcript.
6. Run targeted dense passes around important or ambiguous timestamps:

   ```bash
   python "$SKILL_DIR/scripts/sample_frames.py" <video> \
     --output-dir <analysis-dir>/window-<start> \
     --mode dense --start <seconds> --end <seconds> --fps 4
   ```

   Use `--mode every-frame` only for short forensic windows. The script caps output by default. Increase the cap only when the user needs literal frame inspection.
7. Synthesize findings with timestamps. For each substantive claim, label its basis as:
   - `observed`: visible in sampled frames
   - `spoken`: present in captions or supplied transcript
   - `inferred`: a reasoned conclusion from observed or spoken evidence
8. Mark support as `supported`, `conflicted`, or `not_found`. State what evidence is missing when confidence is low.
9. For detailed work, save `report.json` using the schema in [references/analysis-protocol.md](references/analysis-protocol.md), then validate it:

   ```bash
   python "$SKILL_DIR/scripts/validate_report.py" <analysis-dir>/report.json \
     --manifest <analysis-dir>/visual-overview/manifest.json
   ```

   Repeat `--manifest <path>` for each dense window cited in the report.

## Analysis rules

- Start coarse, then inspect important windows at higher temporal density.
- Never describe a transcript claim as something the video visibly proves.
- Quote captions sparingly; paraphrase by default.
- Attach timestamps to chapters, findings, discrepancies, and requested moments.
- Inspect frames at higher resolution when slides, code, diagrams, or small interface text matter.
- Say when captions are automatic, absent, incomplete, or out of sync.
- If the question spans many scattered facts, answer it in focused passes instead of one broad scan.
- Do not infer identity, intent, causation, or off-screen events without evidence.

Read [references/analysis-protocol.md](references/analysis-protocol.md) for sampling modes, the evidence schema, long-video handling, and failure cases.
