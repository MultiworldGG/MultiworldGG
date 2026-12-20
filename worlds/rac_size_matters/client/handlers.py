import asyncio

from CommonClient import logger
from NetUtils import ClientStatus

from ..core import ARMOUR_SET_CHECKS, address_maps
from ..core.player_bolts import MAX_PLAYER_BOLTS


class CutsceneHandlerMixin:
    async def _send_goal_status(self) -> None:
        if not self.finished_game:
            await self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
            self.finished_game = True



class EventsHandlerMixin:
    async def _send_playing_status(self) -> None:
        """Tell the server we're in-game once a save has loaded."""
        await self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_PLAYING}])

    def _on_planet_ready(self) -> None:
        """Reapply AP inventory and saved levels after the planet array is reset."""
        if self._save_data_received and not self._ap_loadout_restored:
            saved = self._stored_save_data()
            if saved.quick_select:
                self._wiring.quick_select.load(saved.quick_select)
                self._wiring.quick_select.restore()
            if saved.armour_slots:
                self._wiring.armour.sync_equipped(saved.armour_slots)
            self._ap_loadout_restored = True
        if self._ammo_link_enabled:
            self._apply_ammo_link_update()
        asyncio.create_task(self._apply_received_items())
        asyncio.create_task(self._grant_starting_items())
        self._try_restore_weapon_state(force=True)

    def _on_weapon_level_up(self) -> None:
        """Persist an organic level-up immediately."""
        self._maybe_persist_weapon_state(force=True)

    async def _grant_starting_items(self) -> None:
        if self._starting_items_sent or not self.is_connected_to_game:
            return
        self._starting_items_sent = True
        starting_bolts = int(self.slot_data.get("starting_bolts", 0))
        if starting_bolts <= 0:
            asyncio.create_task(self._persist_starting_items_sent())
            return
        async with self._pine_lock:
            try:
                current = self.pine.read_int32(address_maps.PLAYER_BOLT_COUNT)
                granted = min(current + starting_bolts, MAX_PLAYER_BOLTS)
                self.pine.write_int32(address_maps.PLAYER_BOLT_COUNT, granted)
                self._wiring.player_bolts.rebaseline(granted)
            except Exception as exc:
                logger.warning(f"[RAC] Could not grant starting bolts: {exc}")
                self._starting_items_sent = False
                self.disconnect_from_game()
                return
        asyncio.create_task(self._persist_starting_items_sent())

    def _on_vendor_close(self) -> None:
        """Apply deliveries deferred while browsing; weapon views keep real inventory."""
        self._on_menu_close_for_armour_sets()
        asyncio.create_task(self._apply_received_items())

    def _on_equipped_armour_saved(self, data: dict) -> None:
        """Equipped armour can only change in the pause menu, so save it when that closes."""
        self._on_menu_close_for_armour_sets()
        asyncio.create_task(self._persist_armour_slots(data))

    def _on_menu_close_for_armour_sets(self) -> None:
        if not self._armour_set_checks_enabled:
            return
        equipped = self._wiring.armour.read()
        for name, check in ARMOUR_SET_CHECKS.items():
            if check.matches(equipped):
                self._append_location_by_name(name)
