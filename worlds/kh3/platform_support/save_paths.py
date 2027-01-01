"""Resolve KH3 save directories for the client and bridge."""

from __future__ import annotations

import os
import re
from pathlib import Path

STEAM_ACCOUNT_ID_RE = re.compile(r"^\d{17}$")


def normalize_save_directory(save_dir: Path | str) -> Path:
    """Use the sidecar SaveGames root without changing the selected account."""

    path = Path(save_dir).expanduser()
    if path.name.casefold() == "kh3sv2" and path.parent.name.casefold() == "savegames":
        path = path.parent
    try:
        return path.resolve()
    except OSError:
        return path.absolute()


def default_save_directory() -> Path | None:
    """Standalone readers require an explicit path. Never infer a vanilla save target."""
    configured = os.environ.get("KH3_SAVE_DIR")
    return normalize_save_directory(configured) if configured else None
