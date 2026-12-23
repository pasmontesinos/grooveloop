from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

from github.GithubException import GithubException

from grooveloop.shared.application.probes.probe import Probe

if TYPE_CHECKING:
    from github import Github

_NO_MATCHING_REF = 2


class DefaultBranchProbe(Probe):
    name = "default-branch"

    def __init__(self, github: Github, repo: str, workdir: str) -> None:
        self._github = github
        self._repo = repo
        self._workdir = workdir

    def check(self) -> None:
        branch = self._default_branch()

        result = subprocess.run(
            ["git", "-C", self._workdir, "ls-remote", "--exit-code", "origin", f"refs/heads/{branch}"],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode == _NO_MATCHING_REF:
            raise RuntimeError(
                f"the default branch {branch} of {self._repo} does not exist on origin of {self._workdir}"
            )

        if result.returncode != 0:
            reason = " ".join(result.stderr.split())
            raise RuntimeError(f"cannot read the branches on origin of {self._workdir}: {reason}")

    def _default_branch(self) -> str:
        try:
            return self._github.get_repo(self._repo).default_branch
        except GithubException as error:
            raise RuntimeError(f"cannot resolve the default branch of {self._repo}: {error}") from error
