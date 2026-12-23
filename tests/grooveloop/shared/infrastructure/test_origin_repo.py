from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

import pytest

from grooveloop.shared.infrastructure.origin_repo import origin_repo
from grooveloop.shared.infrastructure.target_repo import TargetRepo

if TYPE_CHECKING:
    from pathlib import Path


def _run_git(*args: str) -> None:
    subprocess.run(["git", *args], check=True, capture_output=True)


@pytest.mark.integration
class TestOriginRepo:
    @pytest.mark.parametrize(
        "url",
        [
            "git@github.com:acme/sample.git",
            "git@github-work:acme/sample.git",
            "ssh://git@github.com:22/acme/sample.git",
            "https://github.com/acme/sample.git",
            "https://github.com/acme/sample",
            "https://github.com/acme/sample/",
        ],
    )
    def test_should_read_the_repository_from_the_origin_url(self, tmp_path: Path, url: str) -> None:
        _run_git("init", str(tmp_path))
        _run_git("-C", str(tmp_path), "remote", "add", "origin", url)

        assert origin_repo(str(tmp_path)) == TargetRepo("acme/sample")

    def test_should_raise_when_the_checkout_has_no_origin(self, tmp_path: Path) -> None:
        _run_git("init", str(tmp_path))

        with pytest.raises(RuntimeError, match=rf"cannot read the origin remote of {tmp_path}: .*origin"):
            origin_repo(str(tmp_path))

    def test_should_raise_without_the_url_when_it_does_not_name_a_repository(self, tmp_path: Path) -> None:
        _run_git("init", str(tmp_path))
        _run_git("-C", str(tmp_path), "remote", "add", "origin", "secret-token")

        with pytest.raises(RuntimeError) as raised:
            origin_repo(str(tmp_path))

        assert str(raised.value) == f"the origin remote of {tmp_path} does not name an owner/repo repository"
