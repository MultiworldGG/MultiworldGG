"""Regression tests for the vehicle HUD percentage."""
from struct import pack, unpack
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.data.item import RAC3_ITEM_DATA_TABLE
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.player_type import RAC3PLAYERTYPE


class TestVehicleHealth(TestCase):
    def setUp(self):
        """Set up the client"""
        self.game = Rac3Interface()
        self.game.write_batcher = {}
        self.game.vehicle = 0x01A00000
        self.game.player_type = RAC3PLAYERTYPE.RATCHET
        self.game.options = SimpleNamespace(one_hp_challenge={RAC3PLAYERTYPE.VEHICLE: True})
        self.game.UnlockItem = {RAC3ITEM.OHKO_TRAP: 0}
        self.game.pypine = Mock()
        pvars = 0x01B00000
        self.health_addr = pvars + 0x50  # Deliberately different from the usual +0x30.
        self.game.pypine.read_int32.side_effect = {self.game.vehicle + 0x68: pvars, pvars: self.health_addr}.__getitem__
        self.game.pypine.read_int16.return_value = 720
        self.game.pypine.read_bytes.return_value = pack("<f", 720)
        self.health_key = (self.health_addr, self.game.DataType.FLOAT)

    def test_challenge_displays_one_percent(self):
        for maximum in (400, 600, 720, 800, 1200, 1350, 1500, 1600, 4500):
            with self.subTest(maximum=maximum):
                self.game.pypine.read_int16.return_value = maximum
                self.game.pypine.read_bytes.return_value = pack("<f", maximum)
                self.game.health_cycler()
                self.game.pypine.read_int16.assert_called_with(self.health_addr + 4)
                stored = pack("<f", self.game.write_batcher.pop(self.health_key))
                health = unpack("<f", stored)[0]
                self.assertEqual(int(health * 100 / maximum), 1)
                self.game.pypine.read_bytes.return_value = stored
                self.game.health_cycler()
                self.assertNotIn(self.health_key, self.game.write_batcher)

    def test_one_hp_challenge_preserves_pending_deathlink(self):
        self.game.can_be_killed = Mock(return_value=True)
        self.game.options.deathlink_behavior = 0
        self.game.pypine.read_int16.side_effect = [0x1AD5, 720]
        self.assertTrue(self.game.kill_player())
        self.game.health_cycler()
        self.assertEqual(self.game.write_batcher[self.health_key], 0.0)
        self.game.pypine.read_bytes.assert_not_called()

        self.game.discard_pending_writes()
        self.assertEqual(self.game._read_float(self.health_addr), 720.0)

    def test_trap_without_challenge(self):
        self.game.options.one_hp_challenge.clear()
        self.game.item_received(RAC3_ITEM_DATA_TABLE[RAC3ITEM.OHKO_TRAP].AP_CODE, None, None, 0)
        health = self.game.write_batcher[self.health_key]
        self.assertEqual(int(health * 100 / 720), 1)

    def test_no_healing_or_invalid_maximum(self):
        for current, maximum in ((0, 720), (1, 720), (720, 0), (720, 0xFFFF)):
            with self.subTest(current=current, maximum=maximum):
                self.game.pypine.read_int16.return_value = maximum
                self.game.pypine.read_bytes.return_value = pack("<f", current)
                self.game.health_cycler()
                self.assertNotIn(self.health_key, self.game.write_batcher)
