"""Read Epic's legacy manifests and Launcher Preview installation index."""

from __future__ import annotations

import json
import logging
import os
import sys
from collections.abc import Iterator
from pathlib import Path


def registered_preview_index() -> Path | None:
    if os.name != "nt":
        return linux_preview_index()
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Epic Games\EpicGamesLauncher") as key:
            directory, _ = winreg.QueryValueEx(key, "AppDataPath")
        if isinstance(directory, str):
            path = Path(os.path.expandvars(directory)) / "installations.jsonl"
            if path.is_absolute() and path.is_file():
                return path
    except OSError:
        pass
    return None


def preview_installs(index: Path) -> Iterator[tuple[dict, str]]:
    """Use the latest row per installation, including incomplete updates and removals."""
    latest = {}
    try:
        with index.open(encoding="utf-8-sig", errors="replace") as stream:
            for line in stream:
                try:
                    item = json.loads(line)
                except ValueError:
                    continue
                identity = item.get("installationId") if isinstance(item, dict) else None
                if isinstance(identity, str) and identity:
                    latest[identity] = item
    except OSError as exc:
        logging.getLogger("Client").warning("Could not read Epic Launcher Preview install list %s: %s", index, exc)
        return

    for item in latest.values():
        if item.get("complete") is not True or item.get("platform") != "Windows":
            continue
        parts = [item.get(key) for key in ("namespace", "itemId", "artifactId")]
        if all(isinstance(part, str) and part.strip() and ":" not in part for part in parts):
            yield item, ":".join(part.strip() for part in parts)


def linux_preview_index() -> Path | None:
    if not sys.platform.startswith("linux"):
        return None
    data = Path(os.environ.get("XDG_DATA_HOME", ""))
    if not data.is_absolute():
        data = Path.home() / ".local/share"
    index = data / "com.epicgames.eglv2/installations.jsonl"
    return index if index.is_file() else None


def local_preview_index() -> Path | None:
    if os.name == "nt" and (local := os.environ.get("LOCALAPPDATA")):
        index = Path(local) / "com.epicgames.eglv2/installations.jsonl"
        if index.is_file():
            return index
    return None


def epic_manifests(manifest_dir: Path, *, registered: Path | None, explicit: bool) -> Iterator[dict]:
    """An explicit directory is isolated. A registered index supersedes stale .item files."""
    if registered is None or explicit:
        for path in sorted(manifest_dir.glob("*.item")):
            try:
                manifest = json.loads(path.read_text(encoding="utf-8-sig"))
            except (OSError, ValueError):
                continue
            if isinstance(manifest, dict) and not manifest.get("bIsIncompleteInstall"):
                yield manifest
        if explicit:
            return

    # Legacy files may exist for unrelated games after a partial migration.
    index = registered or local_preview_index()
    if index is not None:
        yield from preview_manifests(index)


def preview_manifests(index: Path) -> Iterator[dict]:
    for row, app in preview_installs(index):
        location, launch = row.get("dir"), row.get("launchExecutable")
        if not isinstance(location, str) or not isinstance(launch, str) or not launch:
            continue
        launch = launch.replace("\\", "/")
        if ("\0" in location or "\0" in launch or not Path(location).is_absolute()
                or Path(launch).anchor or ".." in Path(launch).parts):
            continue
        yield {"InstallLocation": location, "LaunchExecutable": launch, "AppName": app}


def linux_proton_prefix(executable: Path) -> Path | None:
    """Match the exact installation before choosing Epic's per-artifact prefix."""
    index = linux_preview_index()
    if index is None:
        return None
    for item in preview_manifests(index):
        installed = Path(item["InstallLocation"]) / item["LaunchExecutable"]
        if installed.resolve() != executable.resolve():
            continue
        artifact = item["AppName"].rsplit(":", 1)[1]
        if artifact in (".", "..") or any(c in artifact for c in "/\\\0"):
            continue
        return index.parent / "compat/compatdata" / artifact / "pfx"
    return None
