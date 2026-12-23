from __future__ import annotations

from typing import Any
from unittest.mock import create_autospec

from grooveloop.shared.domain.default_branches import DefaultBranches


def default_branches_of(branches: dict[str, str]) -> Any:
    default_branches = create_autospec(DefaultBranches, spec_set=True, instance=True)
    default_branches.of.side_effect = branches.__getitem__

    return default_branches
