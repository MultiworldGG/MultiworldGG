"""Regression tests for live /send_location and !collect checks."""
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from CommonClient import process_server_cmd
from worlds.rac3.client.callbacks import handle_checked_locations
from worlds.rac3.client.client import CommonContext, Rac3Context
from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.data.item import gadget_data
from worlds.rac3.constants.data.location import RAC3_LOCATION_DATA_TABLE
from worlds.rac3.constants.data.position import RAC3POSITIONDATA
from worlds.rac3.constants.game_state import RAC3GAMESTATE
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.locations.general import MISSION_COUNTS, RAC3LOCATION
from worlds.rac3.constants.progress_flag import RAC3PROGRESSFLAG
from worlds.rac3.constants.region import RAC3REGION
from worlds.rac3.constants.version import RAC3VERSION


class TestRemoteLocations(IsolatedAsyncioTestCase):
    def setUp(self):
        self.game = Rac3Interface()
        self.game.current_game = RAC3VERSION.US_ID
        self.game.checked_locations = set()
        self.game.pypine = Mock()
        self.game.pypine.read_int8.return_value = 0
        self.ctx = Rac3Context.__new__(Rac3Context)
        self.ctx.game_interface = self.game
        self.ctx.team = 0
        self.ctx.slot = 1
        self.ctx.uuid = "test"
        self.ctx.slot_data = {}
        self.ctx.main_menu = False
        self.ctx.server_locations = set()
        self.ctx.checked_locations = set()
        self.ctx.locations_checked = set()
        self.ctx.missing_locations = set()
        self.ctx.pending_locations = set()
        self.ctx.check_locations = AsyncMock()

    async def room_update(self, *locations: str) -> None:
        codes = [RAC3_LOCATION_DATA_TABLE[name].AP_CODE for name in locations]
        self.ctx.server_locations.update(codes)
        # Skip Universal Tracker's UI update when it is installed.
        with patch.object(CommonContext, "on_package"):
            await process_server_cmd(self.ctx, {"cmd": "RoomUpdate", "checked_locations": codes})

    async def test_collect_does_not_complete_prerequisites(self):
        rewards = {RAC3LOCATION.BLACKWATER_CITY_COMPLETE, RAC3LOCATION.SKIDD_CAPTURED,
                   RAC3LOCATION.PHOENIX_GRAND_PRIZE}
        await self.room_update(*rewards)
        await handle_checked_locations(self.ctx)
        self.assertEqual(self.game.checked_locations, rewards)
        self.game.pypine.batch_write.assert_not_called()
        self.ctx.check_locations.assert_not_awaited()

    async def test_partial_vr_rewards_wait_for_game_completion(self):
        rewards = (RAC3LOCATION.PHOENIX_HACKER, RAC3LOCATION.PHOENIX_HYPERSHOT, RAC3LOCATION.PHOENIX_VR_TRAINING)
        self.ctx.server_locations = {RAC3_LOCATION_DATA_TABLE[name].AP_CODE for name in rewards}
        self.ctx.locations_info = {}
        self.game.pre_end = 100
        self.game.options = SimpleNamespace(weapon_level_locations=False)
        self.game.player_pos = RAC3POSITIONDATA(0, 0, 0)
        self.game.pypine.batch_read_int8.side_effect = lambda addresses: [0] * len(addresses)

        await self.room_update(rewards[0])
        await handle_checked_locations(self.ctx)
        await self.room_update(rewards[1])
        await handle_checked_locations(self.ctx)
        self.assertEqual(self.game.checked_locations, set(rewards[:2]))
        self.game.pypine.batch_write.assert_not_called()
        self.ctx.check_locations.assert_not_awaited()

        # Completing the course normally should still send the remaining reward.
        self.game.pypine.batch_read_int8.side_effect = lambda addresses: [1] * len(addresses)
        remaining = RAC3_LOCATION_DATA_TABLE[rewards[2]].AP_CODE
        self.ctx.check_locations.return_value = {remaining}
        await handle_checked_locations(self.ctx)
        self.ctx.check_locations.assert_awaited_once_with([remaining])

    async def test_restore_shared_flags_across_room_updates(self):
        for group in (
            (RAC3LOCATION.PHOENIX_VR_TRAINING, RAC3LOCATION.PHOENIX_HACKER, RAC3LOCATION.PHOENIX_HYPERSHOT),
            (RAC3LOCATION.NATION_TYHRRA_GUISE, RAC3LOCATION.NATION_GRAND_PRIZE_BOUT),
            (RAC3LOCATION.ZELDRIN_STARPORT_BOX_BREAKER, RAC3LOCATION.ZELDRIN_STARPORT_BOLT_GRABBER),
        ):
            with self.subTest(group=group):
                self.game.pypine.batch_write.reset_mock()
                await self.room_update(*group[:-1])
                await handle_checked_locations(self.ctx)
                self.game.pypine.batch_write.assert_not_called()
                await self.room_update(group[-1])
                await handle_checked_locations(self.ctx)
                self.game.pypine.batch_write.assert_called_once()
                writes = {address: value[0] for _, address, value in self.game.pypine.batch_write.call_args.args[0]}
                flag = RAC3_LOCATION_DATA_TABLE[group[0]].CHECK_ADDRESS[0]
                self.assertEqual(writes, {flag.ADDRESS: 1 << flag.VALUE})

    async def test_partial_grand_prize_on_phoenix_arrival(self):
        self.game.planet = RAC3REGION.STARSHIP_PHOENIX
        self.game.new_planet = True
        self.game.collect_locations({RAC3LOCATION.NATION_GRAND_PRIZE_BOUT})
        self.game.sequence_break()
        flag = MISSION_COUNTS[RAC3LOCATION.NATION_GRAND_PRIZE_BOUT]
        self.assertEqual(self.game._read8(flag), 0)
        self.game.collect_locations({RAC3LOCATION.NATION_TYHRRA_GUISE})
        self.assertEqual(self.game._read8(flag), 1)

    async def test_partial_starport_on_file_load_keeps_pickup_available(self):
        self.game.planet = RAC3REGION.ZELDRIN_STARPORT
        self.game.UnlockItem = dict.fromkeys(gadget_data, 0)
        self.game.UnlockItem[RAC3ITEM.BOLT_GRABBER] = 1
        self.game.collect_locations({RAC3LOCATION.ZELDRIN_STARPORT_BOLT_GRABBER})
        self.assertFalse(self.game.write_batcher)
        self.game.respawn_gadgets()
        for item in (RAC3ITEM.BOLT_GRABBER, RAC3ITEM.BOX_BREAKER):
            self.assertEqual(self.game.write_batcher[gadget_data[item].UNLOCK_ADDRESS, self.game.DataType.INT8], 0)

    async def test_restore_once_after_planet_change_or_reload(self):
        await self.room_update(RAC3LOCATION.AQUATOS_BASE)
        for between_planets, reloading, state in (
            (True, 0, RAC3GAMESTATE.UNPAUSED),
            (False, 0, RAC3GAMESTATE.PLANET_CHANGE),
            (False, 1, RAC3GAMESTATE.UNPAUSED),
        ):
            self.game.between_planets = between_planets
            self.game.is_reloading = reloading
            self.game.game_state_value = state
            await handle_checked_locations(self.ctx)
            self.assertTrue(self.ctx.sync_checked_locations)
            self.assertFalse(self.game.checked_locations)
            self.game.pypine.batch_write.assert_not_called()

        self.game.is_reloading = 0
        self.game.pypine.batch_read_int8.side_effect = lambda addresses: [0] * len(addresses)
        await handle_checked_locations(self.ctx)
        self.assertFalse(self.ctx.sync_checked_locations)
        await self.room_update(RAC3LOCATION.AQUATOS_BASE)
        await handle_checked_locations(self.ctx)
        self.game.pypine.batch_write.assert_called_once()
        writes = {address: value[0] for _, address, value in self.game.pypine.batch_write.call_args.args[0]}
        address, bit = RAC3PROGRESSFLAG.AQUATOS_SEWER_SHORTCUT_BUTTON
        self.assertEqual(writes[address], 1 << bit)
        self.assertEqual(self.game.checked_locations, {RAC3LOCATION.AQUATOS_BASE})
        self.ctx.check_locations.assert_not_awaited()

    async def test_retry_failed_restore(self):
        await self.room_update(RAC3LOCATION.AQUATOS_BASE)
        self.game.pypine.batch_write.side_effect = [TimeoutError, None]
        with self.assertRaises(TimeoutError):
            await handle_checked_locations(self.ctx)
        self.assertFalse(self.game.checked_locations)
        await handle_checked_locations(self.ctx)
        self.assertEqual(self.game.checked_locations, {RAC3LOCATION.AQUATOS_BASE})
        self.assertEqual(self.game.pypine.batch_write.call_count, 2)

    async def test_other_slot_cannot_restore_checks(self):
        self.ctx.save_file_identity = ("seed", 0, 1)
        self.ctx.connected_identity = ("seed", 0, 2)
        await self.room_update(RAC3LOCATION.AQUATOS_BASE)
        await handle_checked_locations(self.ctx)
        self.assertFalse(self.game.checked_locations)
        self.game.pypine.batch_write.assert_not_called()
