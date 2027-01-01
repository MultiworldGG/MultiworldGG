"""Read-only KH3 save-directory and Steam account discovery."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

from ..client_support.settings import KH3ClientSettings, load_kh3_client_settings
from .game_discovery import (
    KH3_STEAM_APP_ID,
    _steam_root_for_executable,
    is_epic_kh3_root_dir,
    normalize_kh3_root_dir,
    resolve_kh3_executable_path,
)
from .save_paths import STEAM_ACCOUNT_ID_RE


def _parse_steam_loginusers(text: str) -> list[tuple[str, dict[str, str]]]:
    users: list[tuple[str, dict[str, str]]] = []
    current_id: str | None = None
    current_fields: dict[str, str] = {}

    def flush_current() -> None:
        nonlocal current_id, current_fields
        if current_id is not None:
            users.append((current_id, current_fields))
        current_id = None
        current_fields = {}

    for line in text.splitlines():
        match = re.match(r'\s*"([^"]+)"(?:\s+"([^"]*)")?', line)
        if match is None:
            continue
        key = match.group(1)
        value = match.group(2)
        if value is None:
            if STEAM_ACCOUNT_ID_RE.fullmatch(key):
                flush_current()
                current_id = key
            continue
        if current_id is not None:
            current_fields[key] = value
    flush_current()
    return users


def _steam_loginusers_timestamp(fields: dict[str, str]) -> int:
    try:
        return int(fields.get("Timestamp", "0") or "0")
    except ValueError:
        return 0


def _active_steam_account_id_from_loginusers(loginusers_path: Path) -> str | None:
    try:
        users = _parse_steam_loginusers(loginusers_path.read_text(encoding="utf-8-sig", errors="replace"))
    except OSError:
        return None
    if not users:
        return None
    return max(
        users,
        key=lambda entry: (
            1 if entry[1].get("MostRecent") == "1" else 0,
            _steam_loginusers_timestamp(entry[1]),
            entry[0],
        ),
    )[0]


def active_steam_account_id_for_kh3_root(
    kh3_root: Path,
    settings: KH3ClientSettings | None = None,
) -> str | None:
    """Discover the configured or most recently active Steam account."""

    settings = settings or load_kh3_client_settings()
    configured = settings.kh3_steam_account_id
    if configured and STEAM_ACCOUNT_ID_RE.fullmatch(configured.strip()):
        return configured.strip()
    executable_path = resolve_kh3_executable_path(kh3_root)
    steam_root = _steam_root_for_executable(executable_path, settings)
    if steam_root is None:
        return None
    return _active_steam_account_id_from_loginusers(steam_root / "config" / "loginusers.vdf")


def _candidate_documents_dirs() -> list[Path]:
    home_value = os.environ.get("USERPROFILE")
    try:
        home = Path(home_value).expanduser() if home_value else Path.home()
    except RuntimeError:
        home = Path(".")
    candidates = []
    if os.name == "nt":
        # Windows redirects Documents (often to OneDrive); use its configured
        # location before fallbacks rather than picking a stale local folder.
        try:
            import ctypes

            documents = ctypes.create_unicode_buffer(32768)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, documents) == 0 and documents.value:
                candidates.append(Path(documents.value))
        except (AttributeError, OSError):
            pass
    candidates.extend([home / "Documents", home / "OneDrive" / "Documents"])
    try:
        candidates.append(Path.home() / "Documents")
    except RuntimeError:
        pass
    unique: list[Path] = []
    seen: set[str] = set()
    for candidate in candidates:
        key = str(candidate).casefold()
        if key not in seen:
            seen.add(key)
            unique.append(candidate)
    return unique


def _epic_config_save_dir(store: Path) -> Path:
    """Choose an Epic account from its configuration, without probing save files."""
    accounts = [
        path for path in store.iterdir()
        if re.fullmatch(r"[0-9a-fA-F]{32}", path.name) and path.is_dir()
    ] if store.is_dir() else []
    if len(accounts) > 1:
        accounts = [path for path in accounts if (path / "Config").is_dir()]
    if len(accounts) == 1:
        return accounts[0] / "SaveGames"
    return store / "SaveGames"


def _steam_save_root_candidates() -> list[Path]:
    return [documents / "My Games" / "KINGDOM HEARTS III" / "Steam" for documents in _candidate_documents_dirs()]


def _steamapps_dir_from_kh3_root(kh3_root: Path) -> Path | None:
    try:
        kh3_root = kh3_root.expanduser().resolve()
    except OSError:
        kh3_root = kh3_root.expanduser()
    for parent in kh3_root.parents:
        if parent.name.casefold() == "steamapps":
            return parent
    return None


def _steam_save_root_candidates_for_kh3_root(kh3_root: Path) -> list[Path]:
    candidates: list[Path] = []
    steamapps_dir = _steamapps_dir_from_kh3_root(kh3_root)
    if sys.platform.startswith("linux") and steamapps_dir is not None:
        candidates.append(
            steamapps_dir
            / "compatdata"
            / KH3_STEAM_APP_ID
            / "pfx"
            / "drive_c"
            / "users"
            / "steamuser"
            / "My Documents"
            / "My Games"
            / "KINGDOM HEARTS III"
            / "Steam"
        )
    candidates.extend(_steam_save_root_candidates())
    return candidates


def _epic_save_root_candidates() -> list[Path]:
    return [documents / "KINGDOM HEARTS III" / "Epic Games Store" for documents in _candidate_documents_dirs()]


def _first_existing_save_root(candidates: list[Path]) -> Path:
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    return candidates[0]


def resolve_kh3_save_dir_for_root(
    kh3_dir: Path,
    settings: KH3ClientSettings | None = None,
) -> Path:
    """Locate the storefront account used for Engine.ini, independently of AP saves."""

    settings = settings or load_kh3_client_settings()
    kh3_root = normalize_kh3_root_dir(kh3_dir)
    if is_epic_kh3_root_dir(kh3_root, settings):
        return _epic_config_save_dir(_first_existing_save_root(_epic_save_root_candidates()))

    steam = _first_existing_save_root(_steam_save_root_candidates_for_kh3_root(kh3_root))
    account = active_steam_account_id_for_kh3_root(kh3_root, settings)
    if account:
        return steam / account / "SaveGames"
    if steam.is_dir():
        accounts = [path for path in steam.iterdir() if STEAM_ACCOUNT_ID_RE.fullmatch(path.name) and path.is_dir()]
        if len(accounts) == 1:
            return accounts[0] / "SaveGames"
    # An unrecognized account fails the Engine.ini path check without creating any files.
    return steam / "SaveGames"


__all__ = [
    "STEAM_ACCOUNT_ID_RE",
    "active_steam_account_id_for_kh3_root",
    "resolve_kh3_save_dir_for_root",
]
