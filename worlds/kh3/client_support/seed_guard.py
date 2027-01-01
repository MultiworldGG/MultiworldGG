"""Seed identity for the selected player directory."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Protocol


class SeedGuardSource(Protocol):
    """Seed and save location selected by the client."""

    seed_name: str | None
    offline_seed_name: str | None
    seed_save_root: Path | None
    seed_save_dir: Path | None


class SeedGuardService:
    """Read the seed identity without modifying the user’s save history."""

    def __init__(self, source: SeedGuardSource) -> None:
        self.source = source

    @staticmethod
    def extract_seed_id(seed_name: Any) -> str | None:
        match = re.search(r"\d{8,}", str(seed_name or ""))
        return match.group(0) if match else None

    def expected_seed_id(self) -> str | None:
        return self.extract_seed_id(self.source.seed_name or getattr(self.source, "offline_seed_name", None))
