"""Create a minimal environment for watch-video subprocesses."""

from __future__ import annotations

import os
from pathlib import Path


def child_environment(python: Path) -> dict[str, str]:
    """Return only environment values required by skill subprocesses.

    Credentials, proxy settings, and unrelated environment values are
    intentionally excluded.
    """
    allowed_names = (
        "PATH",
        "SYSTEMROOT",
        "WINDIR",
        "TEMP",
        "TMP",
        "HOME",
        "USERPROFILE",
        "LANG",
        "LC_ALL",
        "PYTHONUTF8",
    )
    env = {name: value for name in allowed_names if (value := os.getenv(name))}
    env["PATH"] = os.pathsep.join((str(python.parent), env.get("PATH", "")))
    return env
