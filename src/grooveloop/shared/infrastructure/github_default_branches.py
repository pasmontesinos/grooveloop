from __future__ import annotations

from typing import TYPE_CHECKING

from grooveloop.shared.domain.default_branches import DefaultBranches
from grooveloop.shared.infrastructure.target_repo import TargetRepo
from grooveloop.shared.infrastructure.target_repository import target_repository

if TYPE_CHECKING:
    from github import Github

    from grooveloop.shared.infrastructure.github_read_cache import GithubReadCache


class GithubDefaultBranches(DefaultBranches):
    def __init__(self, github: Github, cache: GithubReadCache) -> None:
        self._github = github
        self._cache = cache

    def of(self, repo: str) -> str:
        return target_repository(self._github, TargetRepo(repo), self._cache).default_branch
