"""Pure planning for KH3 installed runtime artifacts and probe configuration."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Mapping


class RuntimeArtifactActionKind(Enum):
    """Ordered effects applied by the runtime-artifact executor."""

    LOG_INFO = "log_info"
    LOG_WARNING = "log_warning"
    WRITE_PROBE_CONFIG = "write_probe_config"
    UNINSTALL_RUNTIME_ARTIFACTS = "uninstall_runtime_artifacts"
    DISCONNECT_AFTER_UNINSTALL = "disconnect_after_uninstall"
    ENSURE_GOA_MOD = "ensure_goa_mod"
    INSTALL_RUNTIME_FILES = "install_runtime_files"


@dataclass(frozen=True, slots=True)
class RuntimeArtifactAction:
    """One explicitly ordered facade effect."""

    kind: RuntimeArtifactActionKind
    path: Path | None = None
    bridge_dir: Path | None = None
    text: str = ""
    log_args: tuple[Any, ...] = ()


@dataclass(frozen=True, slots=True)
class RuntimeArtifactPlan:
    """An immutable sequence of runtime-artifact effects."""

    actions: tuple[RuntimeArtifactAction, ...] = ()


@dataclass(frozen=True, slots=True)
class ProbeConfigPathInput:
    """Inputs preserving explicit-path precedence across KH3 root changes."""

    explicit_path: str | Path | None
    discovered_path: Path | None
    override_active: bool = False
    current_path: Path | None = None


@dataclass(frozen=True, slots=True)
class ProbeConfigurationInput:
    """Facts needed to decide whether the active bridge can configure the probe."""

    bridge_dir: Path | None
    kh3_root: Path
    win64_exists: bool
    config_path: Path | None


@dataclass(frozen=True, slots=True)
class UninstallResult:
    """Normalized result of the existing runtime uninstall executor."""

    removed_files: int
    removed_paks: int
    removed_dirs: int
    updated_mods_txt: int
    errors: tuple[str, ...]


class RuntimeArtifactService:
    """Plan and normalize runtime artifact, uninstall, and probe operations."""

    @staticmethod
    def select_probe_config_path(source: ProbeConfigPathInput) -> Path | None:
        if source.override_active:
            return source.current_path
        if source.explicit_path:
            return Path(source.explicit_path).expanduser().resolve()
        return source.discovered_path

    @staticmethod
    def plan_probe_configuration(source: ProbeConfigurationInput) -> RuntimeArtifactPlan:
        if source.bridge_dir is None:
            return RuntimeArtifactPlan()
        if not source.win64_exists:
            return RuntimeArtifactPlan(
                (
                    RuntimeArtifactAction(
                        RuntimeArtifactActionKind.LOG_INFO,
                        text=(
                            "KH3 install directory was not found at %s. Set KH3 Dir in the KH3 Config tab "
                            "if runtime chest events do not reach the client."
                        ),
                        log_args=(source.kh3_root,),
                    ),
                )
            )
        if source.config_path is None:
            return RuntimeArtifactPlan(
                (
                    RuntimeArtifactAction(
                        RuntimeArtifactActionKind.LOG_INFO,
                        text=(
                            "KH3APProbeCpp config path was not found. Set KH3_AP_PROBE_CONFIG or --probe-config "
                            "if runtime chest events do not reach the client."
                        ),
                    ),
                )
            )
        return RuntimeArtifactPlan(
            (
                RuntimeArtifactAction(
                    RuntimeArtifactActionKind.WRITE_PROBE_CONFIG,
                    path=source.config_path,
                    bridge_dir=source.bridge_dir,
                ),
            )
        )

    @staticmethod
    def plan_runtime_install() -> RuntimeArtifactPlan:
        return RuntimeArtifactPlan(
            tuple(
                RuntimeArtifactAction(kind)
                for kind in (
                    RuntimeArtifactActionKind.ENSURE_GOA_MOD,
                    RuntimeArtifactActionKind.INSTALL_RUNTIME_FILES,
                )
            )
        )

    @staticmethod
    def plan_runtime_uninstall() -> RuntimeArtifactPlan:
        return RuntimeArtifactPlan((
            RuntimeArtifactAction(RuntimeArtifactActionKind.UNINSTALL_RUNTIME_ARTIFACTS),
            RuntimeArtifactAction(RuntimeArtifactActionKind.DISCONNECT_AFTER_UNINSTALL),
        ))

    @staticmethod
    def normalize_uninstall_result(result: Mapping[str, Any]) -> UninstallResult:
        errors = result.get("errors") if isinstance(result.get("errors"), list) else []
        return UninstallResult(
            int(result.get("removed_files", 0)),
            int(result.get("removed_paks", 0)),
            int(result.get("removed_dirs", 0)),
            int(result.get("updated_mods_txt", 0)),
            tuple(str(error) for error in errors),
        )

    @staticmethod
    def plan_uninstall_report(result: UninstallResult) -> RuntimeArtifactPlan:
        if result.errors:
            actions = [
                RuntimeArtifactAction(
                    RuntimeArtifactActionKind.LOG_WARNING,
                    text=(
                        "Uninstalled KH3 AP files partially: removed %s file(s), %s pak(s), %s folder(s), "
                        "updated %s mods.txt file(s), with %s error(s)."
                    ),
                    log_args=(
                        result.removed_files,
                        result.removed_paks,
                        result.removed_dirs,
                        result.updated_mods_txt,
                        len(result.errors),
                    ),
                )
            ]
            actions.extend(
                RuntimeArtifactAction(
                    RuntimeArtifactActionKind.LOG_WARNING,
                    text="KH3 AP uninstall error: %s",
                    log_args=(error,),
                )
                for error in result.errors[:5]
            )
            return RuntimeArtifactPlan(tuple(actions))
        return RuntimeArtifactPlan(
            (
                RuntimeArtifactAction(
                    RuntimeArtifactActionKind.LOG_INFO,
                    text=(
                        "Uninstalled KH3 AP files: removed %s file(s), %s pak(s), %s folder(s), "
                        "updated %s mods.txt file(s)."
                    ),
                    log_args=(result.removed_files, result.removed_paks, result.removed_dirs, result.updated_mods_txt),
                ),
            )
        )


__all__ = [
    "ProbeConfigPathInput",
    "ProbeConfigurationInput",
    "RuntimeArtifactAction",
    "RuntimeArtifactActionKind",
    "RuntimeArtifactPlan",
    "RuntimeArtifactService",
    "UninstallResult",
]
