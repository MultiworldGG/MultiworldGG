"""Game configuration and seed-specific saves."""

from __future__ import annotations

from pathlib import Path

from ...platform_support import seed_saves
from ..seed_paks import KH3_AP_SEED_PAK_PATTERN
from ..client_paths import ClientPaths


class ClientPathsMixin:
    """Game configuration and seed-specific saves."""

    seed_save_root: Path | None = None
    seed_save_dir: Path | None = None

    def _refresh_seed_save_storage(self) -> int:
        """Select only an unambiguous installed pak, including nested mods like the runtime."""
        self.seed_save_root = seed_saves.storage_root(self.kh3_dir)
        matches = [
            match for path in self.kh3_mods_dir.rglob("*")
            if (match := KH3_AP_SEED_PAK_PATTERN.fullmatch(path.name)) and path.is_file()
        ]
        if len(matches) == 1:
            self._select_seed_saves(matches[0]["seed"], int(matches[0]["player"]))
        else:
            self._set_installed_save_dir(None)
        return len(matches)

    def _set_installed_save_dir(self, selected: Path | None) -> None:
        if self.seed_save_dir == selected:
            return
        self.seed_save_dir = selected
        if self.integrated_bridge_save_dir is not None and self.integrated_bridge_save_dir != selected:
            self.stop_integrated_bridge()

    def _select_seed_saves(self, seed: str, player: int) -> None:
        if self.seed_save_root is not None:
            self._set_installed_save_dir(seed_saves.directory(self.seed_save_root, seed, player))

    # Engine.ini lives under the storefront account even when SaveGames is redirected.
    config_save_dir: Path

    def _apply_initial_paths(self, paths: ClientPaths) -> None:
        self.kh3_dir = paths.kh3_dir
        self.config_save_dir = paths.config_save_dir
        self.bridge_ue4ss_log = paths.ue4ss_log
        self.probe_config_path = paths.probe_config
        self.kh3_mods_dir = paths.mods_dir
        self.ue4ss_log_override = paths.ue4ss_log_override
        self.probe_config_override = paths.probe_config_override
        self.kh3_mods_dir_override = paths.mods_dir_override
        self._refresh_seed_save_storage()

    def set_kh3_dir(self, kh3_dir: str | Path, *, persist: bool = False) -> None:
        paths = self._client_api.resolve_game_root_paths(
            kh3_dir,
            ue4ss_log=getattr(self, "bridge_ue4ss_log", None),
            probe_config=getattr(self, "probe_config_path", None),
            mods_dir=getattr(self, "kh3_mods_dir", None),
            ue4ss_log_override=self.ue4ss_log_override,
            probe_config_override=self.probe_config_override,
            mods_dir_override=self.kh3_mods_dir_override,
        )
        new_root = paths.root
        old_root = getattr(self, "kh3_dir", None)
        if new_root != old_root:
            if old_root is not None and self.bridge_dir is not None:
                if getattr(self, "server", None) is not None and self._is_ap_connected():
                    raise ValueError("Disconnect from Archipelago before changing the KH3 installation.")
                self.stop_integrated_bridge()
                self._clear_active_kh3_run()
            self.kh3_active_connection_profile_run_id = None
            self.kh3_run_connection_slot_name = ""
            presenter = self.__dict__.get("client_status_presenter")
            if presenter is not None:
                presenter.invalidate_runtime_status_cache()
                presenter.invalidate_goa_status_cache()
        self.kh3_dir = new_root
        self.bridge_ue4ss_log = paths.ue4ss_log
        self.probe_config_path = paths.probe_config
        self.kh3_mods_dir = paths.mods_dir
        previous = self.seed_save_dir
        self._refresh_seed_save_storage()
        self.config_save_dir = self._client_api.resolve_kh3_save_dir_for_root(new_root)
        if persist:
            self._client_api.Utils.persistent_store("kh3_client", "kh3_dir", str(new_root))
        self._client_api.logger.info("KH3 directory set to: %s", new_root)
        if self.bridge_dir is None:
            self.try_initialize_offline_bridge_from_installed_pak()
        elif previous != self.seed_save_dir and self.seed_save_dir is not None:
            if self.refresh_save_seed_guard():
                self._schedule_integrated_bridge_restart_for_save_directory_change()

    def _schedule_integrated_bridge_restart_for_save_directory_change(self) -> None:
        def start_with_selected_saves() -> None:
            if not self.kh3_run_action_running:
                self.start_integrated_bridge()

        self._get_lifecycle_service().request_save_directory_restart(
            self._client_api.SaveDirectoryRestartCallbacks(
                enabled=lambda: self.integrated_bridge_enabled,
                bridge=lambda: self.bridge_dir,
                game_running=lambda: self._client_api.is_process_running(self._client_api.KH3_PROCESS_NAME),
                wait_shutdown=self.wait_for_integrated_bridge_shutdown,
                start_bridge=start_with_selected_saves,
                save_dir=lambda: self.seed_save_dir,
                schedule=lambda coro: self._client_api.Utils.async_start(coro, name="KH3SaveDirectoryBridgeRestart"),
            )
        )

    def uninstall_kh3_ap_files(self) -> None:
        self._apply_runtime_artifact_plan(self._get_runtime_artifact_service().plan_runtime_uninstall())

    def disconnect_from_ap_server_after_uninstall(self) -> None:
        if not self._is_ap_connected():
            return
        self._client_api.logger.info("Disconnecting from Archipelago after uninstalling the KH3 mod.")
        try:
            self._client_api.asyncio.get_running_loop()
        except RuntimeError:
            self._client_api.logger.info(
                "Could not schedule AP disconnect after uninstalling the KH3 mod because no asyncio loop is running."
            )
            return
        self._client_api.Utils.async_start(self.disconnect(), name="KH3UninstallDisconnect")
