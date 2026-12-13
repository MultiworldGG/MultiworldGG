"""Read the Windows Epic Games Launcher Preview installation index."""

from __future__ import annotations

import json
import logging
import os
from collections.abc import Iterator
from pathlib import Path


def registered_preview_index() -> Path | None:
    if os.name != "nt":
        return None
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
