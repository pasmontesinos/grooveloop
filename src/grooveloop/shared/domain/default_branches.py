from __future__ import annotations

from abc import ABC, abstractmethod


class DefaultBranches(ABC):
    @abstractmethod
    def of(self, repo: str) -> str: ...
