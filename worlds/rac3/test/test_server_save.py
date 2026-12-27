"""Regression tests for server side saves."""
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.check_type import CHECKTYPE
from worlds.rac3.constants.data.item import non_prog_weapon_data
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.status import RAC3STATUS
from worlds.rac3.constants.vendors.type import RAC3VENDORTYPE


class TestServerSave(TestCase):
    def setUp(self):
        """Set up the client for testing"""
        self.game = Rac3Interface()
        self.game.write_batcher = {}
        self.game.pypine = Mock()
        self.game.pypine.read_int32.return_value = 0
        self.game.pypine.batch_read_int32.return_value = []
        self.memory = {weapon.LEVEL_ADDRESS: weapon.ID for weapon in non_prog_weapon_data.values()}
        self.memory[RAC3STATUS.MAX_HEALTH] = 50
        self.memory[RAC3STATUS.HEALTH] = 30
        self.game.pypine.read_int8.side_effect = lambda address: self.memory.get(address, 0)
        self.game.pypine.batch_read_int8.side_effect = lambda addresses: [self.memory.get(a, 0) for a in addresses]
        self.level = non_prog_weapon_data[RAC3ITEM.SHOCK_BLASTER].LEVEL_ADDRESS

    def test_deathlink_does_not_save_pending_death(self):
        self.game.options = SimpleNamespace(deathlink_behavior=0)
        self.game.can_be_killed = Mock(return_value=True)
        previous = self.game.update_save()
        self.assertTrue(self.game.kill_player())
        self.assertEqual(self.game._read8(RAC3STATUS.HEALTH), 0)
        save = self.game.update_save(previous)
        if previous and save:
            self.assertEqual(save[RAC3STATUS.HEALTH], (CHECKTYPE.BYTE, 30))
            self.game.write_batcher.clear()
            self.game.load_save(save)
            self.assertEqual(self.game._read8(RAC3STATUS.HEALTH), 30)

    def test_zero_health_without_valid_previous_health_uses_maximum(self):
        self.memory[RAC3STATUS.HEALTH] = 0
        for previous in (None, {}, {self.level: (CHECKTYPE.BYTE, 0x27)},
                         {RAC3STATUS.HEALTH: (CHECKTYPE.BYTE, 0)},
                         {RAC3STATUS.HEALTH: (CHECKTYPE.BYTE, 51)},
                         {RAC3STATUS.HEALTH: (CHECKTYPE.INT, 30)}):
            with self.subTest(previous=previous):
                save = self.game.update_save(previous)
                self.assertIsNotNone(save)
                self.assertEqual(save[RAC3STATUS.HEALTH], (CHECKTYPE.BYTE, 50))

    def test_load_restores_default_health_after_death(self):
        self.memory[RAC3STATUS.MAX_HEALTH] = 10
        self.memory[RAC3STATUS.HEALTH] = 0
        save = self.game.update_save()
        self.assertEqual(save[RAC3STATUS.HEALTH], (CHECKTYPE.BYTE, 10))
        self.game.load_save(save)
        self.assertEqual(self.game._read8(RAC3STATUS.HEALTH), 10)

    def test_invalid_level_preserves_previous_variant(self):
        previous = {self.level: (CHECKTYPE.BYTE, 0x2B)}
        for invalid in (0, 0xFF, 0x77):
            self.memory[self.level] = invalid
            save = self.game.update_save(previous)
            self.assertIsNotNone(save)
            self.assertEqual(save[self.level], previous[self.level])
            for fallback in (None, {}, {RAC3STATUS.HEALTH: (CHECKTYPE.BYTE, 30)},
                             {self.level: (CHECKTYPE.BYTE, 0x77)}, {self.level: (CHECKTYPE.INT, 0x2B)}):
                with self.subTest(invalid=invalid, previous=fallback):
                    save = self.game.update_save(fallback)
                    self.assertIsNotNone(save)
                    self.assertEqual(save[self.level], (CHECKTYPE.BYTE, 0x27))
        self.memory[self.level] = 0x2C
        save = self.game.update_save(previous)
        self.assertIsNotNone(save)
        self.assertEqual(save[self.level], (CHECKTYPE.BYTE, 0x2C))

    def test_bad_save_entries_do_not_overwrite_live_values(self):
        self.game.load_save({
            RAC3STATUS.HEALTH: (CHECKTYPE.BYTE, 0),
            RAC3STATUS.MAX_HEALTH: (CHECKTYPE.BYTE, 0),
            self.level: (CHECKTYPE.BYTE, 0x77),
            RAC3STATUS.BOLTS: (CHECKTYPE.INT, 1234),
        })
        self.assertEqual(self.game.write_batcher, {(RAC3STATUS.BOLTS, self.game.DataType.INT32): 1234})

    def test_reset_skips_entire_save(self):
        self.memory[RAC3STATUS.MAX_HEALTH] = 0
        self.assertIsNone(self.game.update_save({}))
        self.memory.clear()
        self.memory[RAC3STATUS.MAX_HEALTH] = 50
        self.assertIsNone(self.game.update_save({}))

    def test_queued_level_does_not_hide_reset(self):
        previous = self.game.update_save()
        for weapon in non_prog_weapon_data.values():
            self.memory[weapon.LEVEL_ADDRESS] = 0
        self.game._write8(self.level, 0x27)
        self.assertIsNone(self.game.update_save(previous))
        self.assertFalse(self.game.write_batcher)

    def test_vendor_preview_preserves_weapon_level_on_reconnect(self):
        weapon = RAC3ITEM.SHOCK_BLASTER
        self.game.UnlockItem = dict.fromkeys(non_prog_weapon_data, 0)
        self.game.vendor_type = RAC3VENDORTYPE.WEAPON
        slot = SimpleNamespace(item_id=SimpleNamespace(value=0x27), ammo_text=SimpleNamespace(value=0),
                               mega=SimpleNamespace(value=0))
        self.game.read_weapon_vendor_slot_data = Mock(return_value=slot)
        for mode in (0, 1, 2):
            with self.subTest(progressive_weapons=mode):
                self.game.options = SimpleNamespace(progressive_weapons=mode, weapon_level_locations=False,
                                                    ngplus_items=False)
                self.game.UnlockItem[weapon] = 4 if mode else 1
                self.game.weapon_levels = {weapon: 1}
                self.game.last_hovered_weapon = ""
                self.game.write_batcher.clear()
                self.memory[self.level] = 0x2A  # V4
                self.game.weapon_exp_cycler()
                self.assertEqual(self.game._read8(self.level), 0x27)  # Vendor displays V1
                save = self.game.update_save()
                self.assertEqual(save[self.level], (CHECKTYPE.BYTE, 0x2A))

                self.memory[self.level] = 0x27
                self.game.write_batcher.clear()
                self.game.weapon_exp_cycler()
                self.assertEqual(self.game.update_save(save)[self.level], (CHECKTYPE.BYTE, 0x2A))
                self.game.write_batcher.clear()
                self.game.load_save(save)
                self.assertEqual(self.game._read8(self.level), 0x2A)

    def test_cycler_preserves_tracked_level_in_save(self):
        self.game.options = SimpleNamespace(progressive_weapons=0, weapon_level_locations=False, ngplus_items=False)
        self.game.UnlockItem = dict.fromkeys(non_prog_weapon_data, 0)
        self.game.UnlockItem[RAC3ITEM.SHOCK_BLASTER] = 1
        self.game.weapon_levels = {RAC3ITEM.SHOCK_BLASTER: 4}
        self.memory[self.level] = 0x2A
        previous = self.game.update_save()
        self.memory[self.level] = 0
        self.game.weapon_exp_cycler()
        self.assertEqual(self.game._read8(self.level), 0x2A)
        self.assertEqual(self.game.update_save(previous)[self.level], (CHECKTYPE.BYTE, 0x2A))
