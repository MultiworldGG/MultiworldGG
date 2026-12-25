"""KH3 client save-directory selection, preservation, and vanilla restore."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Callable, Protocol

from .save_file_policy import checked_root, inspect_save_tree
from .save_management import (
    backup_vanilla_save_files as backup_vanilla_saves,
)
from .save_management import (
    delete_save_files as delete_active_save_files,
)
from .save_management import (
    delete_save_files_and_backups as delete_active_save_files_and_backups,
)
from .save_management import (
    find_save_backup_dirs as find_backup_dirs,
)
from .save_management import (
    restore_vanilla_save_files as restore_vanilla_saves,
)
from .save_management import (
    summarize_save_directory as summarize_save_files,
)


class SaveManagementSource(Protocol):
    """Narrow context surface required by save management."""

    bridge_save_dir: Path
    save_dir_override: bool
    save_dir_dynamic_root_override: bool


class SaveManagementService:
    """Own save-directory selection and save preservation operations."""

    def __init__(self, source: SaveManagementSource, *, process_running: Callable[[], bool]) -> None:
        self.source = source
        self.process_running = process_running

    @staticmethod
    def auto_display_save_root_for_save_dir(save_dir: Path | str) -> Path:
        path = Path(save_dir).expanduser().resolve()
        if path.name.casefold() != "savegames":
            return path
        account_root = path.parent
        account_parent = account_root.parent
        if account_parent.name.casefold() == "steam":
            return account_parent.resolve()
        return path

    def display_kh3_save_dir(self) -> Path:
        save_dir = self.source.bridge_save_dir.expanduser().resolve()
        if getattr(self.source, "steam_local_save_dir", None):
            return save_dir
        if getattr(self.source, "save_dir_override", False) and not getattr(
            self.source,
            "save_dir_dynamic_root_override",
            False,
        ):
            return save_dir
        return self.auto_display_save_root_for_save_dir(save_dir)

    @staticmethod
    def delete_save_files(
        save_dir: Path,
        *,
        preserve_root: bool = True,
        archive_label: str | None = None,
        backup_current_save: bool = True,
    ) -> dict[str, Any]:
        return delete_active_save_files(
            save_dir,
            preserve_root=preserve_root,
            archive_label=archive_label,
            backup_current_save=backup_current_save,
        )

    @staticmethod
    def find_save_backup_dirs(save_dir: Path) -> list[Path]:
        return find_backup_dirs(save_dir)

    @staticmethod
    def delete_save_files_and_backups(
        save_dir: Path,
        *,
        preserve_root: bool = True,
        archive_label: str | None = None,
        backup_current_save: bool = True,
    ) -> dict[str, Any]:
        return delete_active_save_files_and_backups(
            save_dir,
            preserve_root=preserve_root,
            archive_label=archive_label,
            backup_current_save=backup_current_save,
        )

    def vanilla_backup_candidates(self) -> tuple[Path, ...]:
        directory = getattr(self.source, "vanilla_save_dir", self.source.bridge_save_dir)
        inventory = inspect_save_tree(directory)
        return inventory.files + inventory.kept

    def backup_vanilla_save_files(self, *, confirmed_files: tuple[Path, ...]) -> dict[str, Any]:
        directory = getattr(self.source, "vanilla_save_dir", self.source.bridge_save_dir)
        if not confirmed_files or self.vanilla_backup_candidates() != confirmed_files:
            raise ValueError("The save folder changed while the prompt was open. No files were moved.")
        if self.process_running():
            raise ValueError("Close KH3 before backing up saves. No files were moved.")
        return backup_vanilla_saves(directory)

    def restore_vanilla_save_files(self) -> dict[str, Any]:
        return restore_vanilla_saves(getattr(self.source, "vanilla_save_dir", self.source.bridge_save_dir))

    @staticmethod
    def summarize_save_directory(save_dir: Path) -> dict[str, int]:
        return summarize_save_files(save_dir)

    @staticmethod
    def steam_sibling_save_dirs(save_dir: Path) -> list[Path]:
        save_dir = checked_root(save_dir)
        steam_root: Path | None = None
        if save_dir.name.casefold() == "savegames" and save_dir.parent.parent.name.casefold() == "steam":
            steam_root = save_dir.parent.parent
        elif save_dir.name.casefold() == "steam":
            steam_root = save_dir
        if steam_root is None or not steam_root.is_dir():
            return [save_dir]

        targets: list[Path] = []
        for account_dir in sorted(steam_root.iterdir(), key=lambda path: path.name.casefold()):
            candidate = account_dir / "SaveGames"
            if account_dir.is_dir() and candidate.is_dir():
                targets.append(checked_root(candidate))
        return targets or [save_dir]

    def should_clean_steam_sibling_save_dirs(self) -> bool:
        if getattr(self.source, "steam_local_save_dir", None):
            return False
        return not getattr(self.source, "save_dir_override", False) or getattr(
            self.source,
            "save_dir_dynamic_root_override",
            False,
        )

    def save_cleanup_targets(self, *, include_steam_siblings: bool = False) -> list[Path]:
        primary = checked_root(self.source.bridge_save_dir)
        targets = (
            self.steam_sibling_save_dirs(primary)
            if include_steam_siblings and self.should_clean_steam_sibling_save_dirs()
            else [primary]
        )
        unique: list[Path] = []
        seen: set[str] = set()
        for target in targets:
            key = os.path.normcase(str(target))
            if key in seen:
                continue
            seen.add(key)
            unique.append(target)
        return unique

__all__ = ["SaveManagementService", "SaveManagementSource"]
