import asyncio
import time
from traceback import format_exc

from CommonClient import logger

from ..core import TextColour, address_maps, colored_text, reconcile_traps
from ..core.address_maps import SUPPORTED_GAMES
from ..core.save_data import highest_weapon_levels
from ..core.traps import traps_ready
from ..universal_tracker import PLANET_ID_TO_REGION
from .constants import GAME_NAME, POLL_INTERVAL
from .other_ratchet_games import GAME_ID_TO_OTHER_RATCHET

_WEAPON_STATE_PUSH_INTERVAL: float = 5.0


class PineMixin:
    """Mirrors the RaC3 client's GameInterface and pcsx2_sync_task. Runs in the worker process."""

    current_game: str = "None"
    game_id_error: str | None = None
    is_connecting: bool = False
    emulator_connected: bool = False
    is_connected_to_game: bool = False
    game_initialized: bool = False
    last_pine_message: str | None = None
    last_server_message: str | None = None

    def _in_level(self) -> bool:
        """Synced with PCSX2, a save loaded and the planet ready: queued link events may land."""
        wiring = self._wiring
        return (self.is_connected_to_game and self.game_initialized and not wiring.at_main_menu
                and wiring.planet.is_ready and not wiring.native.waiting and traps_ready(self.pine))

    def _deliver_link_events(self) -> None:
        """Called under the PINE lock each poll; DeathLink, RingLink and TrapLink queue until here."""
        if not self._in_level() or self._deliver_death_link():
            return
        self._deliver_ring_link()
        self._deliver_trap_link()

    def _select_game_region(self, game_id: str) -> None:
        if self._wiring.select_game(game_id):
            self._weapon_state_restored = False
            self._ap_loadout_restored = False
            self._connection_sync_pending = True
            self._pending_item_apply = True
            self.current_planet = "Galaxy"
            self._log(f"[RAC] Selected {SUPPORTED_GAMES[game_id]} addresses [{game_id}].")

    def connect_to_game(self) -> None:
        """Initializes the connection to PCSX2 and verifies it is connected to the right game"""
        self.is_connecting = True
        logger.debug("Begin attempting emulator connection...")
        try:
            self.pine.connect()
        except self.pine.ConnectionError:
            self.is_connecting = False
            self.emulator_connected = False
            logger.debug("No Connection to PCSX2 Emulator")
            return
        except self.pine.DuplicateConnectionError:
            self.is_connecting = False
            self.emulator_connected = False
            logger.warning("Duplicate connection to PCSX2 Emulator detected")
            return
        self.is_connecting = False
        if not self.pine.is_connected():
            self.emulator_connected = False
            logger.debug("No Connection to PCSX2 Emulator")
            return
        logger.info("Connected to PCSX2 Emulator")
        self.emulator_connected = True
        self.current_game = "None"
        try:
            self.verify_game_version()
        except RuntimeError:
            logger.warning("PCSX2 Emulator is unreachable")
            self.emulator_connected = False
        except ConnectionError as error:
            logger.warning(f"Connection to PCSX2 Emulator lost: {error}")
            self.emulator_connected = False

    def disconnect_from_game(self, cleanup: bool = False) -> None:
        """Disconnect from PCSX2. Patches are only undone while still connected: pypine reopens the socket on demand,
        so cleanup after a loss could write into a new boot."""
        self._release_game(cleanup)
        self.pine.disconnect()
        self.current_game = "None"
        logger.info("Disconnected from PCSX2 Emulator")
        self.emulator_connected = False

    def _release_game(self, cleanup: bool) -> None:
        """The emulator can travel/reset while disconnected. Retain AP ownership,
        but never reuse a previous overlay's patches, inventory, or XP baseline."""
        self.is_connected_to_game = False
        self.game_initialized = False
        self._ring_link_remainder = 0
        self._applied_ammo_link = {}
        if cleanup:
            try:
                self._wiring.native.close()
            except Exception:
                logger.debug("[RAC] Could not release native loader gate during disconnect", exc_info=True)
        if address_maps.GAME_ID in SUPPORTED_GAMES:
            self._wiring.select_game(address_maps.GAME_ID, reset_connection=True)
        self._weapon_state_restored = False
        self._ap_loadout_restored = False
        self._connection_sync_pending = True
        self._pending_item_apply = True

    def verify_game_version(self) -> bool:
        """Verify that the current game loaded in the PCSX connection has a valid game ID for Size Matters"""
        try:
            game_id = self.pine.get_game_id()
        except ConnectionError as error:
            logger.debug(f"Game Verify Connection Error: {error}")
            return False
        # The first read of the address will be null if the client is faster than the emulator
        if game_id is None:
            logger.info("No Game Loaded")
            return False
        if game_id != self.current_game:
            logger.info("Detecting new game version...")
            match game_id:
                case "SCUS-97615":
                    self.current_game = game_id
                    logger.info("Version Detected: US release")
                case "SCES-55019":
                    self.current_game = game_id
                    logger.info("Version Detected: EU release")
                case "SCPS-15120":
                    self.current_game = game_id
                    logger.info("Version Detected: Japanese release")
                case _:
                    self.current_game = "None"
                    other_ratchet_game = GAME_ID_TO_OTHER_RATCHET.get(game_id)
                    if other_ratchet_game is not None:
                        logger.warning(f"Connected to {other_ratchet_game} instead of {GAME_NAME}!\n"
                                       f"This client is for {GAME_NAME} only, please load the correct Ratchet "
                                       "game to play.")
                    else:
                        logger.info("Unknown game version detected")
            if self.current_game != "None":
                self._select_game_region(self.current_game)
        if self.current_game == "None":
            if self.game_id_error != game_id and game_id != "\x00\x00\x00\x00\x00\x00":
                logger.warning(f"Connected to the wrong game ({game_id})")
                self.game_id_error = game_id
            return False
        return True

    def get_connection_state(self) -> bool:
        """Safe connection test"""
        try:
            if not self.pine.is_connected():
                return False
            return self.verify_game_version()
        except RuntimeError:
            return False

    async def game_watcher(self) -> None:
        """Connects to PCSX2 and loops through update functions until the connection is closed."""
        logger.info(f"Starting {GAME_NAME} Connector")
        connection_retry_attempts: int = 0
        try:
            while not self.exit_event.is_set():
                try:
                    connected_to_server = self.ap_connected and self.slot is not None
                    connected_to_game = self.get_connection_state()
                    if connected_to_game and not self.is_connected_to_game:
                        logger.info(f"Connected to {GAME_NAME}")
                        self.last_pine_message = None
                        self.is_connected_to_game = connected_to_game
                        if not connected_to_server:
                            logger.info("Waiting for server connection...")

                    if not connected_to_game and not self.is_connecting:
                        if self.is_connected_to_game:
                            self.disconnect_from_game()
                            logger.info("Connection to game lost")
                        elif self.last_pine_message is None:
                            message = "Not connected to the PCSX2 instance"
                            self.emulator_connected = False
                            logger.info(message)
                            self.last_pine_message = message
                        self.connect_to_game()
                        if not self.get_connection_state():
                            if connection_retry_attempts < 3:
                                connection_retry_attempts += 1

                            retry_wait = connection_retry_attempts * 10
                            if self.emulator_connected:
                                connection_retry_attempts = 0
                                retry_wait = 10
                                logger.warning(
                                    f"Could not connect to {GAME_NAME}! Will retry connection in {retry_wait} "
                                    f"seconds...\nEmulator already connected. Please launch {GAME_NAME}.")
                            else:
                                logger.warning(
                                    f"Could not connect to {GAME_NAME}! Will retry connection in {retry_wait} "
                                    "seconds...\nPlease check your PINE settings both global and game specific, "
                                    "and restart PCSX2 if you changed them.")
                            try:
                                await asyncio.wait_for(self.exit_event.wait(), retry_wait)
                            except TimeoutError:
                                pass
                        else:
                            connection_retry_attempts = 0

                    if not connected_to_server:
                        if self.ap_connected:
                            self.last_server_message = None
                        elif self.last_server_message is None:
                            message = "Waiting for player to connect to server"
                            logger.info(message)
                            self.last_server_message = message

                    if connected_to_game and connected_to_server:
                        if not self.game_initialized:
                            await self._init_game()
                            self.game_initialized = True
                        await self._poll_game()

                except ConnectionError:
                    logger.info("ConnectionError")
                    self.disconnect_from_game()
                except Exception as e:
                    logger.info("ExceptionError")
                    if isinstance(e, RuntimeError):
                        logger.error(str(e))
                    else:
                        logger.error(format_exc())

                await asyncio.sleep(POLL_INTERVAL)
            logger.info(f"{GAME_NAME} Client Shutdown")
        finally:
            if self.is_connected_to_game:
                try:
                    self._wiring.native.close()
                except Exception:
                    logger.debug("[RAC] Could not release native loader gate on shutdown", exc_info=True)

    async def _init_game(self) -> None:
        async with self._pine_lock:
            self._wiring.sync_from_ap(self._checked_location_names())
            self._wiring.skin.setup()
            self._wiring.challenge_mode.setup()
            self._connection_sync_pending = True
            self._wiring._ap_inventory_ready = False
            self._read_initial_state_sync()
            if not self._wiring.at_main_menu:
                reconcile_traps(self.pine)
            self._write_notification_text(colored_text(
                "Connected to ", TextColour.YELLOW, "PCSX2", TextColour.WHITE,
            ))
        self._notification_item_index = len(self.items_received)
        self._weapon_state_restored = False
        await self.force_sync()
        await self._send_map_page(self.current_planet)

    def _read_initial_state_sync(self) -> None:
        if self._items_received_ready and self._save_data_received:
            self._wiring.tick()
        planet_id = self._wiring.planet.planet_id
        self.current_planet = PLANET_ID_TO_REGION.get(planet_id, "Galaxy")

    async def _poll_game(self) -> None:
        if self._connection_sync_pending:
            await self.force_sync()
        prev_planet = self.current_planet
        async with self._pine_lock:
            self._wiring.native.ap_connected = self.slot is not None and self.ap_connected
            if self._items_received_ready and self._save_data_received:
                self._try_restore_weapon_state()
                self._wiring.tick()
            else:
                self._wiring.native.tick()
        self.current_planet = PLANET_ID_TO_REGION.get(self._wiring.planet.planet_id, "Galaxy")
        if self.current_planet != prev_planet:
            await self._send_map_page(self.current_planet)

        await self._apply_received_items()
        self._maybe_persist_weapon_state()
        self._maybe_sync_ammo_link()
        async with self._pine_lock:
            self._maybe_sync_ring_link()
            self._deliver_link_events()
        self._maybe_sync_ghost_link()

    def _maybe_persist_weapon_state(self, *, force: bool = False) -> None:
        """Cache live levels and publish changes, never temporary vendor values."""
        if (self.slot is None or not self.is_connected_to_game or not self._weapon_state_restored
                or not self._save_data_received or not self._items_received_ready
                or not self._wiring.planet.weapons_available or self._wiring.at_main_menu
                or self._wiring.vendor_active or self._wiring.native.waiting):
            return
        weapons = self._wiring.planet.weapons
        live = weapons.level_snapshot()
        snapshot = weapons.within_level_ceilings(highest_weapon_levels(self._local_weapon_state, live))
        dropped = {name: (live.get(name), level) for name, level in snapshot.items() if live.get(name) != level}
        if dropped:
            logger.warning(f"[RAC] Weapon levels dropped unexpectedly, keeping known levels: {dropped}")
            weapons.restore_levels(snapshot)
        self._local_weapon_state = snapshot
        now = time.monotonic()
        if not force and now - self._last_weapon_state_push < _WEAPON_STATE_PUSH_INTERVAL:
            return
        if snapshot == self._pushed_weapon_state:
            return
        self._last_weapon_state_push = now
        self._pushed_weapon_state = snapshot
        asyncio.create_task(self._persist_weapon_state(snapshot))

    async def _send_map_page(self, planet: str) -> None:
        if self.slot is None:
            return
        team = getattr(self, "team", 0)
        await self.send_msgs([{
            "cmd": "Set",
            "key": f"rsm_current_planet_{self.slot}_{team}",
            "default": "Galaxy",
            "want_reply": False,
            "operations": [{"operation": "replace", "value": planet}],
        }])

    def _append_location_by_name(self, name: str) -> None:
        """No-op for unknown, already checked or out-of-pool locations."""
        loc_id = self._location_name_to_id.get(name)
        if loc_id is None:
            return
        if loc_id in self._locally_checked_locations or loc_id in self.checked_locations:
            return
        server_locations = getattr(self, "server_locations", None)
        if server_locations is not None and loc_id not in server_locations:
            return
        self._locally_checked_locations.add(loc_id)
        self._log(f"[RAC] Location checked: {name}")
        self._wiring.planet.weapons.sync_from_ap(self._checked_location_names())
        asyncio.create_task(self.check_locations({loc_id}))
