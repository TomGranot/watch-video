#!/usr/bin/env python3
"""Run an end-to-end local-video smoke test without external media."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run(command: list[str]) -> None:
    result = subprocess.run(
        command, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False
    )
    if result.returncode != 0:
        detail = "\n".join(
            part.strip() for part in (result.stdout, result.stderr) if part.strip()
        )
        sys.exit(f"smoke-test command failed:\n{' '.join(command)}\n{detail}")


def main() -> None:
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        sys.exit("smoke test requires ffmpeg and ffprobe on PATH")

    scripts_dir = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="watch-video-") as temporary:
        workspace = Path(temporary)
        video = workspace / "sample.mp4"
        caption = workspace / "sample.en.vtt"
        analysis = workspace / "analysis"
        overview = analysis / "visual-overview"

        run(
            [
                ffmpeg,
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=size=640x360:rate=12:duration=2",
                "-pix_fmt",
                "yuv420p",
                str(video),
            ]
        )
        caption.write_text(
            "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nA generated test pattern appears.\n",
            encoding="utf-8",
        )
        run(
            [
                sys.executable,
                str(scripts_dir / "acquire.py"),
                str(video),
                "--output-dir",
                str(analysis),
                "--language",
                "en",
            ]
        )
        run(
            [
                sys.executable,
                str(scripts_dir / "sample_frames.py"),
                str(video),
                "--output-dir",
                str(overview),
                "--mode",
                "overview",
                "--scene-threshold",
                "0.32",
            ]
        )

        source = json.loads((analysis / "source.json").read_text(encoding="utf-8"))
        manifest = json.loads((overview / "manifest.json").read_text(encoding="utf-8"))
        if source.get("transcript", {}).get("status") != "available":
            sys.exit("smoke test failed: sidecar transcript was not found")
        if not (analysis / "transcript.md").is_file():
            sys.exit("smoke test failed: normalized transcript is missing")
        if int(manifest.get("frame_count") or 0) < 1:
            sys.exit("smoke test failed: no visual frames were sampled")
        if not list((overview / "sheets").glob("sheet_*.jpg")):
            sys.exit("smoke test failed: no contact sheet was created")

    print("watch-video smoke test passed")


if __name__ == "__main__":
    main()
