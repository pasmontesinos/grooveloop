from __future__ import annotations

from datetime import UTC, datetime

import pytest

from grooveloop.shared.infrastructure.github_default_branches import GithubDefaultBranches
from grooveloop.shared.infrastructure.github_read_cache import GithubReadCache
from tests.playground.shared.infrastructure.clock import clock_at
from tests.playground.shared.infrastructure.github_client import github_client_for_any_repo

_NOW = datetime(2026, 12, 23, 12, 0, tzinfo=UTC)


@pytest.mark.integration
class TestGithubDefaultBranches:
    def test_should_read_the_default_branch_of_the_repository_once(self) -> None:
        github = github_client_for_any_repo()
        github.get_repo.return_value.default_branch = "main"
        default_branches = GithubDefaultBranches(github, GithubReadCache(clock_at(_NOW)))

        branches = [default_branches.of("owner/repo"), default_branches.of("owner/repo")]

        assert branches == ["main", "main"]
        github.get_repo.assert_called_once_with("owner/repo")
