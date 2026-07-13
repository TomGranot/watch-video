#!/usr/bin/env python3
"""Build the nested ZIP accepted by Claude chat and Cowork."""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path


INCLUDE = (
    "SKILL.md",
    "agents",
    "scripts",
    "references",
    "requirements.txt",
    "requirements-url.txt",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
)
SKIP_PARTS = {".venv", "__pycache__"}


def included_files(skill_dir: Path) -> list[Path]:
    files: list[Path] = []
    for name in INCLUDE:
        entry = skill_dir / name
        if entry.is_file():
            files.append(entry)
        elif entry.is_dir():
            files.extend(
                path
                for path in entry.rglob("*")
                if path.is_file()
                and not SKIP_PARTS.intersection(path.relative_to(skill_dir).parts)
            )
        else:
            raise FileNotFoundError(entry)
    return sorted(files)


def main() -> None:
    skill_dir = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Package watch-video for Claude and Cowork"
    )
    parser.add_argument(
        "--output", type=Path, default=skill_dir / "dist" / "watch-video.zip"
    )
    args = parser.parse_args()

    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for source in included_files(skill_dir):
            relative = source.relative_to(skill_dir)
            archive.write(source, Path("watch-video") / relative)
    print(output)


if __name__ == "__main__":
    main()
