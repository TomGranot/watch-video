# Install watch-video

## Requirements

Every local installation needs:

- Python 3.10 or newer;
- `ffmpeg` and `ffprobe` on `PATH`;
- a host that can run shell commands, read local files, and inspect generated JPEG contact sheets.

Pillow is installed into the skill’s private `.venv`. `yt-dlp` is installed for straightforward public-URL support, but local files do not need it.

Verify the system tools:

```bash
python3 --version
ffmpeg -version
ffprobe -version
```

Use the official [Python downloads](https://www.python.org/downloads/) and [FFmpeg download page](https://ffmpeg.org/download.html) if a command is missing.

## Local coding agents

Install the same skill across detected agents:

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

The installer stores one canonical copy under `~/.agents/skills/watch-video` and links it into the eight named agent formats where needed.

Set up and test the runtime on macOS or Linux:

```bash
python3 ~/.agents/skills/watch-video/scripts/setup_runtime.py
python3 ~/.agents/skills/watch-video/scripts/run.py smoke-test
```

On Windows PowerShell:

```powershell
py "$HOME\.agents\skills\watch-video\scripts\setup_runtime.py"
py "$HOME\.agents\skills\watch-video\scripts\run.py" smoke-test
```

Use `--local-only` during setup if you never want URL support:

```bash
python3 ~/.agents/skills/watch-video/scripts/setup_runtime.py --local-only
```

### Change the agent list

The quick-start command is explicit because automatic agent selection can include clients that reject global skill installation. Remove any `-a` entries you do not need, or add another identifier supported by the installer.

The full tested command is:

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

On Windows, let the installer link or copy as the system permits. If it reports an independent copy for an agent, locate that copy and run `scripts/setup_runtime.py` and `scripts/run.py smoke-test` inside it. Private `.venv` directories are not shared between copied skill folders.

Restart an agent if it was open when its top-level skills directory was created.

## Claude chat and Cowork

Claude chat and Cowork do not use a filesystem skill path. They share custom skills uploaded to your Claude account.

1. Download [`watch-video.zip`](https://github.com/TomGranot/watch-video/releases/latest/download/watch-video.zip).
2. In Claude, open **Customize → Skills**.
3. Upload the ZIP and enable it.
4. Make sure code execution is enabled.

The ZIP installs the skill instructions and scripts. It cannot add FFmpeg to Anthropic’s hosted runtime. Video analysis will work only when that session can execute the scripts, access the video, and inspect generated images. If those capabilities are unavailable, run the skill through Claude Code, Codex, Cursor, or another local agent.

## Manual installation

Clone the repository and register the local folder:

```bash
git clone https://github.com/TomGranot/watch-video.git
cd watch-video
npx skills add . -g
python3 ~/.agents/skills/watch-video/scripts/setup_runtime.py
python3 ~/.agents/skills/watch-video/scripts/run.py smoke-test
```

To install into a project instead of globally, omit `-g`:

```bash
npx skills add TomGranot/watch-video
```

## What each installer does

The `skills` CLI registers `SKILL.md` and its supporting files with compatible agents. It does not install Python, FFmpeg, or Python packages.

`scripts/setup_runtime.py` creates `.venv` inside the canonical skill folder, installs Pillow and optional `yt-dlp`, and checks `ffmpeg` and `ffprobe`.

`scripts/run.py` routes skill commands through that private environment. `scripts/smoke_test.py` generates a temporary local video, finds its sidecar captions, samples frames, and checks the outputs.

## Troubleshooting

- **`ffmpeg` or `ffprobe` is missing:** install FFmpeg, open a new terminal, and rerun `scripts/setup_runtime.py`.
- **Pillow or `yt-dlp` is missing:** rerun `scripts/setup_runtime.py`. Use `--recreate` if the private environment is damaged.
- **A public URL fails:** provide an authorized local copy. The skill will not use cookies, sign-in, paywall access, DRM bypass, or browser automation.
- **No transcript appears:** the platform did not expose captions and no supported sidecar was found. Visual analysis can continue, but speech remains unavailable.
- **The agent does not list the skill:** restart the agent, then verify that `~/.agents/skills/watch-video/SKILL.md` exists.
- **Claude or Cowork cannot execute the scripts:** use a local coding agent whose environment provides Python, FFmpeg, file access, and image inspection.

## Remove

Use the installer to remove the global skill registrations:

```bash
npx skills remove watch-video -g
```

If you made a manual clone, remove it separately after unregistering the skill.
