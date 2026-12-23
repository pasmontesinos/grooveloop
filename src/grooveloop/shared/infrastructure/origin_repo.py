from __future__ import annotations

import re
import subprocess

from grooveloop.shared.infrastructure.target_repo import TargetRepo

_REPOSITORY_IN_URL = re.compile(r"[:/](?P<repo>[^/:]+/[^/:]+?)(?:\.git)?/?$")


def origin_repo(workdir: str) -> TargetRepo:
    result = subprocess.run(
        ["git", "-C", workdir, "remote", "get-url", "origin"], check=False, capture_output=True, text=True
    )
    if result.returncode != 0:
        reason = " ".join(result.stderr.split())
        raise RuntimeError(f"cannot read the origin remote of {workdir}: {reason}")

    match = _REPOSITORY_IN_URL.search(result.stdout.strip())
    if match is None:
        raise RuntimeError(f"the origin remote of {workdir} does not name an owner/repo repository")

    return TargetRepo(match["repo"])
