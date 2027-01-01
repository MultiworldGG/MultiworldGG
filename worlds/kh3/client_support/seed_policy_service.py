"""Seed, installed-pak, and save-directory policy for the KH3 client."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from ..platform_support.seed_saves import directory
from .save_file_policy import checked_root
from .seed_guard import SeedGuardService

KH3_MINIMUM_SEED_PAK_SIZE_BYTES = 5 * 1024


@dataclass(frozen=True)
class InstalledPakDecision:
    """Compatibility result for the expected seed and installed player paks."""

    status: str
    compatible: bool


@dataclass(frozen=True)
class PakGuardResult:
    """Result of requiring exactly one installed seed pak before connecting."""

    allowed: bool
    warning: str


@dataclass(frozen=True)
class SaveSeedDecision:
    """Whether the selected folder matches the expected seed and player."""

    expected_seed: str | None
    status: str
    mismatch: bool
    restart_required_seed: str | None


@dataclass(frozen=True)
class SaveGuardResult:
    """Result of applying save-seed guard policy."""

    allowed: bool
    status: str
    mismatch: bool
    warning: str
    restart_required_seed: str | None
    offline_seed_name: str | None


@dataclass(frozen=True)
class SeedObservationResult:
    """Result of observing a room seed identity."""

    seed_name: Any
    restart_required_seed: str | None


class SeedPolicyService:
    """Validate installed seeds and their selected player directories."""

    def __init__(
        self,
        *,
        seed_guard: SeedGuardService,
        mods_dir: Callable[[], Path],
        installed_paks: Callable[[], list[dict[str, Any]]],
        process_running: Callable[[], bool],
        log_info: Callable[..., None],
        log_warning: Callable[..., None],
    ) -> None:
        self.seed_guard = seed_guard
        self.mods_dir = mods_dir
        self.installed_paks = installed_paks
        self.process_running = process_running
        self.log_info = log_info
        self.log_warning = log_warning

    def installed_pak_decision(self) -> InstalledPakDecision:
        expected_seed = self.seed_guard.expected_seed_id()
        if not expected_seed:
            return InstalledPakDecision("-", True)
        if not self.mods_dir().exists():
            return InstalledPakDecision(f"Mods dir missing; expected {expected_seed}", False)

        installed_paks = self.installed_paks()
        if not installed_paks:
            return InstalledPakDecision(f"Missing AP pak for {expected_seed}", False)
        if len(installed_paks) > 1:
            return InstalledPakDecision(
                f"Multiple AP seed paks installed ({len(installed_paks)}); expected {expected_seed}", False,
            )

        pak = installed_paks[0]
        size = self._undersized_pak_size(pak)
        if size is not None:
            return InstalledPakDecision(
                f"Invalid: {pak['name']} is only {size} bytes; minimum is {KH3_MINIMUM_SEED_PAK_SIZE_BYTES} bytes",
                False,
            )
        if pak["seed"] != expected_seed:
            return InstalledPakDecision(f"Mismatch: installed {pak['seed']}, expected {expected_seed}", False)
        return InstalledPakDecision(f"OK {expected_seed}", True)

    def guard_installed_pak_before_connect(
        self,
        installed_paks: list[dict[str, Any]],
    ) -> PakGuardResult:
        message = self.build_installed_seed_pak_guard_message(installed_paks)
        if not message:
            return PakGuardResult(True, "")
        self.log_warning(message)
        return PakGuardResult(False, message)

    def build_installed_seed_pak_guard_message(
        self,
        installed_paks: list[dict[str, Any]],
    ) -> str:
        if len(installed_paks) == 1:
            if self._undersized_pak_size(installed_paks[0]) is None:
                return ""
            return (
                "The seed file had an error in generating. Please regenerate the seed file. "
                "The approximate size should be around 860kb."
            )
        if not installed_paks:
            return self.build_missing_installed_seed_pak_message()
        names = ", ".join(sorted(pak["name"] for pak in installed_paks))
        return (
            f"Multiple KH3 AP seed paks were found in {self.mods_dir()}: {names}. "
            "Remove all but the one generated for the current seed before connecting."
        )

    @classmethod
    def _undersized_pak_size(cls, pak: dict[str, Any]) -> int | None:
        size = cls._installed_pak_size(pak)
        return size if size is not None and size < KH3_MINIMUM_SEED_PAK_SIZE_BYTES else None

    @staticmethod
    def _installed_pak_size(pak: dict[str, Any]) -> int | None:
        raw_size = pak.get("size")
        if isinstance(raw_size, int) and not isinstance(raw_size, bool):
            return max(raw_size, 0)
        try:
            return Path(str(pak["path"])).stat().st_size
        except (KeyError, OSError, TypeError, ValueError):
            return None

    def build_missing_installed_seed_pak_message(self) -> str:
        return (
            f"KH3 AP seed pak is missing from {self.mods_dir()}. "
            "Install the generated KH3 player .pak in Content/Paks/~mods before connecting."
        )

    def warn_if_installed_pak_mismatch(self, last_warning: str) -> str:
        decision = self.installed_pak_decision()
        if decision.compatible or decision.status == last_warning:
            return last_warning
        self.log_warning(
            "KH3 AP pak seed mismatch: %s. Remove stale KH3 AP paks from %s and install the current room pak.",
            decision.status,
            self.mods_dir(),
        )
        return decision.status

    def build_save_seed_decision(
        self,
        *,
        restart_required_seed: str | None,
    ) -> SaveSeedDecision:
        expected_seed = self.seed_guard.expected_seed_id()
        if not expected_seed:
            return SaveSeedDecision(None, "-", False, restart_required_seed)
        if restart_required_seed and self.process_running():
            status = (
                "Mismatch: KH3 is still running after a seed mismatch; close and restart KH3 "
                f"before reporting checks for {expected_seed}"
            )
            return SaveSeedDecision(expected_seed, status, True, restart_required_seed)
        source = self.seed_guard.source
        selected = source.seed_save_dir
        identity = (getattr(source, "slot_data", None) or {}).get("kh3_seed") or {}
        slot = getattr(source, "slot", None) or identity.get("slot")
        if selected is not None and source.seed_save_root is not None:
            try:
                expected = directory(source.seed_save_root, expected_seed, slot)
                if selected == expected and checked_root(selected) == selected:
                    return SaveSeedDecision(expected_seed, f"OK {expected_seed}; player {slot}", False, None)
            except (ValueError, OSError):
                pass
        return SaveSeedDecision(expected_seed, "Mismatch: select the matching KH3 seed and player.", True, None)

    def refresh_save_seed_guard(
        self,
        *,
        restart_required_seed: str | None,
        offline_seed_name: str | None,
        connected_seed_name: str | None,
        last_warning: str,
    ) -> SaveGuardResult:
        decision = self.build_save_seed_decision(
            restart_required_seed=restart_required_seed,
        )
        warning = last_warning
        if decision.mismatch:
            if decision.status != last_warning:
                warning = decision.status
                self.log_warning(
                    "KH3 check reporting is paused until the connected run's saves are activated. "
                    "%s. If KH3 is open, close it and reconnect. "
                    "If the client cannot verify the saves, check the selected run in Save Manager.",
                    decision.status,
                )
            return SaveGuardResult(
                False,
                decision.status,
                True,
                warning,
                decision.restart_required_seed,
                offline_seed_name,
            )

        if decision.expected_seed:
            offline_seed_name = connected_seed_name or offline_seed_name
        return SaveGuardResult(
            True,
            decision.status,
            False,
            warning,
            decision.restart_required_seed,
            offline_seed_name,
        )

    def disconnect_for_seed_guard(
        self,
        reason: str,
        status: str,
        *,
        set_restart_required_seed: Callable[[str | None], None],
        stop_bridge: Callable[[], None],
        clear_locations: Callable[[], None],
        reset_observations: Callable[[str], None],
        write_bridge_files: Callable[[], None],
        schedule_disconnect: Callable[[], bool],
    ) -> None:
        self.log_warning(
            "Disconnecting from Archipelago because KH3 seed guard blocked this connection: %s. %s",
            reason,
            status,
        )
        expected_seed = self.seed_guard.expected_seed_id()
        if expected_seed and self.process_running():
            self.log_warning(
                "KH3 is currently running. Close and restart KH3 before reconnecting to this seed; "
                "the running game can still emit runtime checks from the previous save."
            )
        if expected_seed:
            set_restart_required_seed(expected_seed)
        stop_bridge()
        clear_locations()
        reset_observations(f"seed_guard_blocked:{reason}")
        write_bridge_files()
        if not schedule_disconnect():
            self.log_info("KH3 seed guard could not schedule auto-disconnect because no asyncio loop is running.")

    def observe_room_seed(
        self,
        seed_name: Any,
        restart_required_seed: str | None,
    ) -> SeedObservationResult:
        observed_seed = self.seed_guard.extract_seed_id(seed_name)
        if restart_required_seed and observed_seed and restart_required_seed != observed_seed:
            restart_required_seed = None
        return SeedObservationResult(seed_name, restart_required_seed)
