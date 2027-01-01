"""Process-stable save layout shared with the native KH3 seed reader."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

from .game_discovery import is_likely_steam_kh3_root_dir


def supports_seed_saves(game: Path) -> bool:
    """Check launch compatibility independently of seed selection."""
    from ..installer_support.paths import path_specific_probe_dll_path, probe_dll_path
    dll = path_specific_probe_dll_path(game) or probe_dll_path(game)
    return dll.is_file() and "KH3AP/Saves".encode("utf-16-le") in dll.read_bytes()


def storefront(game: Path) -> str:
    return "steam" if is_likely_steam_kh3_root_dir(game) else "egs"


def storage_root(game: Path) -> Path:
    if sys.platform.startswith("linux"):
        base = game / "Archipelago" / "Saves"
    else:
        local = Path(os.environ.get("LOCALAPPDATA", ""))
        if not local.is_absolute():
            raise ValueError("Cannot locate LocalAppData for KH3 seed saves.")
        base = local / "KH3AP" / "Saves"
    return base / storefront(game)


def folder_name(seed: str, player: int) -> str:
    """Canonical identity shared by the bridge and native save directory."""
    if not re.fullmatch(r"[0-9]{1,64}", seed) or type(player) is not int or not 0 < player <= 2147483647:
        raise ValueError("Invalid KH3 save seed or player number.")
    return f"AP_{seed}-{player}"


def directory(root: Path, seed: str, player: int) -> Path:
    return root / folder_name(seed, player) / "SaveGames"
