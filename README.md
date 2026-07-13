# watch-video

Give an AI agent a video file and get a timestamped account of what it shows, what its captions say, and which conclusions the evidence supports.

`watch-video` is built for questions such as:

- “Summarize this recording and give me chapters.”
- “What happens in the product demo around 04:20?”
- “Do the visuals support the presenter’s claim?”

It retrieves existing captions when the platform provides them, samples frames across the full runtime, and inspects important moments at higher frame density. It does not edit, render, grade, upload, or generate videos.

## Install

For Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Windsurf, Augment, and other local agents that support Agent Skills:

```bash
npx skills add TomGranot/watch-video -g -y \
  -a claude-code \
  -a codex \
  -a cursor \
  -a gemini-cli \
  -a github-copilot \
  -a opencode \
  -a windsurf \
  -a augment
```

Then ask the agent to finish the runtime setup:

> Locate the installed `watch-video` skill. Run `scripts/setup_runtime.py`, then run `scripts/run.py smoke-test`. Do not configure cookies or authenticated video access.

The command registers one canonical skill with the eight named local-agent formats. The setup script creates an isolated Python environment and checks FFmpeg. See [INSTALL.md](INSTALL.md) for prerequisites, Windows commands, manual installation, and Claude/Cowork upload instructions.

### Claude and Cowork

Claude chat and Cowork use an account-level ZIP upload instead of a local skill directory. Download [`watch-video.zip`](https://github.com/TomGranot/watch-video/releases/latest/download/watch-video.zip), then upload it under **Customize → Skills**. The session still needs code execution, file access, FFmpeg, and the ability to inspect local images. See [INSTALL.md](INSTALL.md#claude-chat-and-cowork) for the limits.

## Inputs

Local video files are the primary input. Supported formats include MP4, MOV, MKV, WebM, M4V, AVI, MTS, and M2TS.

Public URLs work on a best-effort basis only when `yt-dlp` can inspect and download the media directly without sign-in, cookies, paywalls, DRM, or browser automation. If a URL fails, provide an authorized local copy.

For speech evidence, the skill uses:

1. manual platform captions;
2. automatic platform captions;
3. a same-name local VTT, SRT, JSON, or JSON3 sidecar.

It does not run speech-to-text. If no captions exist, it continues with visual analysis and marks spoken content as unavailable.

## How it watches a video

The skill uses a coarse-to-fine pass:

1. It probes the source and normalizes any available captions.
2. It samples the complete runtime with uniform frames and scene changes.
3. It builds timestamped contact sheets for fast visual review.
4. It samples selected windows more densely when timing, motion, text, or a claim needs closer inspection.
5. It can sample at the reported source frame rate inside a short forensic window. This is not literal source-frame enumeration, especially for variable-frame-rate video.
6. It reports each important claim as `observed`, `spoken`, or `inferred`, with timestamps and an explicit support state.

This keeps visual evidence separate from caption evidence. A sentence in the transcript is not treated as something the video visibly proves.

## Example

After installation, attach or name a video and ask:

> Use `watch-video` on `/path/to/demo.mp4`. Summarize it, create timestamped chapters, and flag any spoken claims that the visuals do not support.

For a directly downloadable public video:

> Use `watch-video` on this public URL. If it needs sign-in, cookies, a paywall, DRM bypass, or browser automation, stop and ask me for a local copy.

Detailed analyses can produce a validated `report.json` with bounded timestamps and paths to the supporting frames.

## Compatibility

The skill uses the open Agent Skills format. One source folder is installed across local agents by the [`skills`](https://github.com/vercel-labs/skills) CLI.

| Host | Installation | Status |
|---|---|---|
| Claude Code | `npx skills add … -g` | Installer route verified; runtime depends on host tools |
| Codex | `npx skills add … -g` | Installer route and local runtime verified |
| Cursor | `npx skills add … -g` | Installer route verified; runtime depends on host tools |
| Gemini CLI, Copilot, OpenCode, Windsurf, Augment | `npx skills add … -g` | Installer-supported; not runtime-tested here |
| Claude chat and Cowork | Upload release ZIP | Host runtime depends on code execution and available binaries |

Packaging compatibility does not guarantee that every host includes FFmpeg or local-image inspection. The smoke test verifies the local FFmpeg, sidecar-caption, frame-sampling, and contact-sheet pipeline. It does not verify URL retrieval, agent discovery, or the host’s ability to inspect the generated images.

## Origin and scope

`watch-video` is an independently maintained, focused fork/derivative of Browser Use’s [`video-use`](https://github.com/browser-use/video-use). `video-use` is a conversation-driven video editor. This project keeps its transcript-first, on-demand visual-inspection approach and strips out editing, grading, rendering, animation, subtitle burning, and paid transcription. It adds platform-caption retrieval, local sidecar normalization, whole-video visual indexing, dense frame drill-down, and evidence validation.

This repository has its own Git history and is not affiliated with or endorsed by Browser Use. The upstream source was released under MIT. Provenance is pinned to commit [`92c2b34`](https://github.com/browser-use/video-use/tree/92c2b34e44c205cbc2acae7f6ca7c1c219d5dd66), and the notices are preserved in [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## License

MIT. See [LICENSE](LICENSE).
