"""Regression tests for wrench upgrades, cheats and traps."""
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.instruction import ORIGINAL_INSTRUCTIONS
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.region import RAC3REGION
from worlds.rac3.constants.status import RAC3STATUS
from worlds.rac3.constants.version import RAC3VERSION
from worlds.rac3.constants.wrench import RAC3WRENCH


class TestWrenchClient(TestCase):
    def setUp(self):
        """Set up the client"""
        self.game = Rac3Interface()
        self.game.current_game = RAC3VERSION.US_ID
        self.game.planet = RAC3REGION.STARSHIP_PHOENIX
        self.game.options = SimpleNamespace(progressive_wrench=True)
        self.game.UnlockItem = {RAC3ITEM.PROGRESSIVE_WRENCH: 0}
        self.game.timers = {RAC3ITEM.WRENCH_ONLY_TRAP: float("inf")}
        self.game.enqueue_notification = Mock()
        self.game.write_batcher = {}
        self.game.pypine = Mock()
        self.game.pypine.read_int8.return_value = 0
        self.game.pypine.read_int32.return_value = 0

    def test_monkeying_around_accepts_both_wrenches(self):
        for version, address in (
            (RAC3VERSION.US_ID, 0x003CDB00),
            (RAC3VERSION.US_GH_ID, 0x003CDB00),
            (RAC3VERSION.EU_ID, 0x003CFB30),
            (RAC3VERSION.JP_ID, 0x003D8108),
        ):
            with self.subTest(version=version):
                self.game.current_game = version
                self.game.write_batcher.clear()
                original = ORIGINAL_INSTRUCTIONS[address]
                self.game.pypine.read_bytes.return_value = original
                self.game.patch_cycler()
                key = (address, self.game.DataType.BYTES)
                patched = self.game.write_batcher.pop(key)
                self.assertEqual(len(patched), len(original))
                self.assertEqual(patched[8:12], bytes.fromhex("47 00 02 24"))
                self.assertEqual(patched[16:20], bytes.fromhex("82 1B 02 24"))

                self.game.pypine.read_bytes.return_value = patched
                self.assertIn(address, self.game.get_active_patches())
                self.game.patch_cycler()
                self.assertNotIn(key, self.game.write_batcher)

                self.game.pypine.read_bytes.return_value = original[:-4] + bytes(4)
                self.assertIn(address, self.game.get_failed_patches())
                self.game.patch_cycler()
                self.assertNotIn(key, self.game.write_batcher)

    def test_no_wrench_suppresses_equip_until_first_upgrade(self):
        self.game._write32(0x004FD310, RAC3WRENCH.ORIGINAL_INSTRUCTION_VALUE)
        self.game._write32(0x004D5FA4, RAC3WRENCH.ORIGINAL_EQUIP_VALUE)
        self.game._write32(0x004EED50, RAC3WRENCH.ORIGINAL_SWING_VALUE)
        self.game._write8(RAC3STATUS.HELD_ITEM, 9)
        self.game.wrench_cycler()
        self.assertEqual(self.game._read32(0x004D5FA4), 0x24020001)
        self.assertEqual(self.game._read8(RAC3STATUS.PENDING_ITEM), 1)

        self.game._write8(RAC3STATUS.PENDING_ITEM, 0x27)
        self.game.wrench_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.PENDING_ITEM), 0x27)

        self.game.UnlockItem[RAC3ITEM.PROGRESSIVE_WRENCH] = 1
        self.game.wrench_cycler()
        self.assertEqual(self.game._read32(0x004D5FA4), RAC3WRENCH.ORIGINAL_EQUIP_VALUE)
        self.assertEqual(self.game._read32(0x004EED50), RAC3WRENCH.ORIGINAL_SWING_VALUE)

    def test_first_wrench_during_trap(self):
        self.game.timer_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.DISARM), 1)
        self.assertEqual(self.game._read8(RAC3STATUS.WRENCH_ONLY), 0)
        self.game.UnlockItem[RAC3ITEM.PROGRESSIVE_WRENCH] = 1
        self.game.timer_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.DISARM), 0)
        self.assertEqual(self.game._read8(RAC3STATUS.WRENCH_ONLY), 2)
        self.game.timers[RAC3ITEM.WRENCH_ONLY_TRAP] = 0
        self.game.timer_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.WRENCH_ONLY), 0)

    def test_disarm_skips_vehicle_and_clears_on_expiry(self):
        self.game.vehicle = 1
        self.game.timer_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.DISARM), 0)
        self.game.vehicle = 0
        self.game.timer_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.DISARM), 1)
        self.game.timers[RAC3ITEM.WRENCH_ONLY_TRAP] = 0
        self.game.timer_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.DISARM), 0)

    def test_preserve_game_restrictions(self):
        self.game._write8(RAC3STATUS.DISARM, 1)
        self.game.timer_cycler()
        self.game.timers.clear()
        self.game.timer_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.DISARM), 1)

    def test_vanilla_wrench_and_water_state(self):
        self.game.options.progressive_wrench = False
        self.game.timer_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.WRENCH_ONLY), 2)
        self.game._write8(RAC3STATUS.WRENCH_ONLY, 1)
        self.game.timers[RAC3ITEM.WRENCH_ONLY_TRAP] = 0
        self.game.timer_cycler()
        self.assertEqual(self.game._read8(RAC3STATUS.WRENCH_ONLY), 1)
