#!/usr/bin/env python3
"""Run watch-video commands through the skill's private Python environment."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


COMMANDS = {
    "acquire": "acquire.py",
    "normalize-transcript": "normalize_transcript.py",
    "sample-frames": "sample_frames.py",
    "smoke-test": "smoke_test.py",
    "validate-report": "validate_report.py",
}


def venv_python(skill_dir: Path) -> Path | None:
    candidates = (
        skill_dir / ".venv" / "bin" / "python",
        skill_dir / ".venv" / "Scripts" / "python.exe",
    )
    return next((candidate for candidate in candidates if candidate.is_file()), None)


def usage() -> str:
    commands = "\n  ".join(sorted(COMMANDS))
    return f"usage: run.py <command> [arguments]\n\ncommands:\n  {commands}"


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        print(usage())
        raise SystemExit(0 if len(sys.argv) >= 2 else 2)

    command = sys.argv[1]
    script_name = COMMANDS.get(command)
    if script_name is None:
        sys.exit(f"unknown command: {command}\n\n{usage()}")

    scripts_dir = Path(__file__).resolve().parent
    skill_dir = scripts_dir.parent
    python = venv_python(skill_dir) or Path(sys.executable)
    env = os.environ.copy()
    env["PATH"] = os.pathsep.join((str(python.parent), env.get("PATH", "")))
    completed = subprocess.run(
        [str(python), str(scripts_dir / script_name), *sys.argv[2:]],
        env=env,
        check=False,
    )
    raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
