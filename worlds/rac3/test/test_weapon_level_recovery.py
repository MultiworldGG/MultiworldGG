"""Regression tests for invalid weapon levels during item processing and PCSX2 resets."""
import asyncio
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import AsyncMock, Mock, patch

from worlds.rac3.client.callbacks import _handle_game_ready, handle_received_items
from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.data.item import non_prog_weapon_data, RAC3_ITEM_DATA_TABLE
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.status import RAC3STATUS


class TestWeaponLevelRecovery(TestCase):
    def setUp(self):
        self.game = Rac3Interface()
        self.game.options = SimpleNamespace(progressive_weapons=0, weapon_level_locations=False, ngplus_items=False)
        self.game.UnlockItem = dict.fromkeys(non_prog_weapon_data, 0)
        self.game.UnlockItem[RAC3ITEM.SHOCK_BLASTER] = 1
        self.game.UnlockItem[RAC3ITEM.WEAPON_XP] = 0
        self.game.weapon_levels = {RAC3ITEM.SHOCK_BLASTER: 3}
        self.game.pypine = Mock()
        self.game.pypine.read_int8.return_value = 0
        self.game.pypine.read_int32.return_value = 0
        self.weapon = non_prog_weapon_data[RAC3ITEM.SHOCK_BLASTER]

    def test_level_up_item_recovers_and_advances_once(self):
        item = SimpleNamespace(item=RAC3_ITEM_DATA_TABLE[RAC3ITEM.WEAPON_XP].AP_CODE, player=1, location=0)
        ctx = SimpleNamespace(game_interface=self.game, slot_data={}, slot=1, player_names={1: "Tester"},
                              items_received=[item], processed_item_count=0, stored_data={}, send_msgs=AsyncMock())
        asyncio.run(handle_received_items(ctx))
        asyncio.run(handle_received_items(ctx))
        self.assertEqual(ctx.processed_item_count, 1)
        self.game.pypine.batch_write.assert_called_once()
        batch = self.game.pypine.batch_write.call_args.args[0]
        writes = {address: int.from_bytes(value, "little") for _, address, value in batch}
        self.assertEqual(writes[self.weapon.LEVEL_ADDRESS], 0x2A)
        self.assertEqual(writes[RAC3STATUS.WEAPON_LEVEL_PACKS], 1)

    def test_level_changes_between_selection_and_grant(self):
        self.game.pypine.read_int8.return_value = 0x29
        self.assertEqual(self.game.get_valid_weapon_level_ups(), [RAC3ITEM.SHOCK_BLASTER])
        self.game.pypine.read_int8.return_value = 0xFF
        self.game.weapon_level_up(RAC3ITEM.SHOCK_BLASTER)
        self.assertEqual(self.game._read8(self.weapon.LEVEL_ADDRESS), 0x2A)

    def test_wrong_weapon_id_respects_progressive_cap(self):
        self.game.options.progressive_weapons = 1
        self.game.UnlockItem[RAC3ITEM.SHOCK_BLASTER] = 2
        self.game.pypine.read_int8.return_value = non_prog_weapon_data[RAC3ITEM.NITRO_LAUNCHER].ID
        self.game.weapon_exp_cycler()
        self.assertEqual(self.game._read8(self.weapon.LEVEL_ADDRESS), 0x28)
        self.assertEqual(self.game.weapon_levels[RAC3ITEM.SHOCK_BLASTER], 2)

    def test_recovered_v5_cannot_skip_mega_upgrade(self):
        self.game.options.ngplus_items = True
        self.game.weapon_levels[RAC3ITEM.SHOCK_BLASTER] = 5
        self.assertEqual(self.game.get_valid_weapon_level_ups(), [])
        self.game.weapon_level_up(RAC3ITEM.SHOCK_BLASTER)
        self.assertEqual(self.game._read8(self.weapon.LEVEL_ADDRESS), 0x2B)

    def test_reset_skips_item_processing(self):
        self.game.pypine.batch_read_int8.side_effect = lambda addresses: [0] * len(addresses)
        ctx = SimpleNamespace(game_interface=self.game, slot_data={}, slot=1, main_menu=False)
        with patch("worlds.rac3.client.callbacks.update", new_callable=AsyncMock) as update:
            asyncio.run(_handle_game_ready(ctx))
            update.assert_not_awaited()
        self.assertFalse(self.game.write_batcher)
