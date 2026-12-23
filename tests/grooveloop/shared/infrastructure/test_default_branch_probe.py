from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING, Any
from unittest.mock import create_autospec

import pytest
from github import Github
from github.GithubException import GithubException
from github.Repository import Repository

from grooveloop.shared.infrastructure.default_branch_probe import DefaultBranchProbe

if TYPE_CHECKING:
    from pathlib import Path


def _run_git(*args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
        check=True,
        capture_output=True,
    )


def _checkout_whose_origin_has(tmp_path: Path, branch: str) -> Path:
    origin = tmp_path / "origin.git"
    checkout = tmp_path / "checkout"
    _run_git("init", "--bare", "-b", branch, str(origin))
    _run_git("clone", str(origin), str(checkout))
    _run_git("-C", str(checkout), "commit", "--allow-empty", "-m", "init")
    _run_git("-C", str(checkout), "push", "origin", f"HEAD:refs/heads/{branch}")

    return checkout


def _github_with_default_branch(branch: str) -> Any:
    repository = create_autospec(Repository, spec_set=True, instance=True)
    repository.default_branch = branch
    github = create_autospec(Github, spec_set=True, instance=True)
    github.get_repo.return_value = repository

    return github


@pytest.mark.integration
class TestDefaultBranchProbe:
    def test_check_should_pass_when_the_default_branch_exists_on_origin(self, tmp_path: Path) -> None:
        checkout = _checkout_whose_origin_has(tmp_path, "main")
        github = _github_with_default_branch("main")

        DefaultBranchProbe(github, repo="acme/sample", workdir=str(checkout)).check()

        github.get_repo.assert_called_once_with("acme/sample")

    @pytest.mark.parametrize("existing_branch", ["master", "feature/main"])
    def test_check_should_raise_when_the_default_branch_does_not_exist_on_origin(
        self, tmp_path: Path, existing_branch: str
    ) -> None:
        checkout = _checkout_whose_origin_has(tmp_path, existing_branch)
        probe = DefaultBranchProbe(_github_with_default_branch("main"), repo="acme/sample", workdir=str(checkout))

        with pytest.raises(RuntimeError) as raised:
            probe.check()

        assert str(raised.value) == f"the default branch main of acme/sample does not exist on origin of {checkout}"

    def test_check_should_raise_when_github_cannot_resolve_the_default_branch(self, tmp_path: Path) -> None:
        github = create_autospec(Github, spec_set=True, instance=True)
        github.get_repo.side_effect = GithubException(404, {"message": "Not Found"}, {})
        probe = DefaultBranchProbe(github, repo="acme/sample", workdir=str(tmp_path))

        with pytest.raises(RuntimeError, match=r"cannot resolve the default branch of acme/sample: .*Not Found"):
            probe.check()

    def test_check_should_raise_with_the_git_error_when_origin_cannot_be_read(self, tmp_path: Path) -> None:
        checkout = _checkout_whose_origin_has(tmp_path, "main")
        _run_git("-C", str(checkout), "remote", "set-url", "origin", str(tmp_path / "gone.git"))
        probe = DefaultBranchProbe(_github_with_default_branch("main"), repo="acme/sample", workdir=str(checkout))

        with pytest.raises(RuntimeError, match=rf"cannot read the branches on origin of {checkout}: .*gone\.git"):
            probe.check()
