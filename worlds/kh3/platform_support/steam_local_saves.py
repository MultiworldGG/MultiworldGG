"""Opt-in Steam save location shared with the KH3 runtime at startup."""

import os
from pathlib import Path

from .game_discovery import is_likely_steam_kh3_root_dir, kh3_win64_dir_from_root
from .save_paths import steam_shared_savegames_dir

MARKER = "KH3AP-SteamLocalSaves.enabled"


def available(root: Path) -> bool:
    return os.name == "nt" and is_likely_steam_kh3_root_dir(root)


def local_directory() -> Path:
    local = os.environ.get("LOCALAPPDATA")
    if not local or not Path(local).is_absolute():
        raise ValueError("Windows LocalAppData is unavailable.")
    # Preserve progress made with the Steam V3 test DLL.
    return steam_shared_savegames_dir(Path(local) / "KH3AP" / "SteamSaveTestV3" / "KINGDOM HEARTS III" / "Steam")


def selected_directory(root: Path) -> Path | None:
    if available(root) and (kh3_win64_dir_from_root(root) / MARKER).is_file():
        return local_directory()
    return None


def require_support(root: Path) -> None:
    # An older DLL silently ignores the marker and would write to Documents.
    dll = kh3_win64_dir_from_root(root) / "Mods" / "KH3APProbeCpp" / "dlls" / "main.dll"
    if not dll.is_file() or MARKER.encode("utf-16-le") not in dll.read_bytes():
        raise ValueError("Install a KH3 runtime that supports the Steam system data workaround first.")


def select(root: Path, enabled: bool) -> Path | None:
    if not available(root):
        raise ValueError("This setting requires a Steam installation on Windows.")
    marker = kh3_win64_dir_from_root(root) / MARKER
    if enabled:
        require_support(root)
        target = local_directory()
        target.mkdir(parents=True, exist_ok=True)
        marker.touch(exist_ok=True)
        return target
    marker.unlink(missing_ok=True)
    return None
