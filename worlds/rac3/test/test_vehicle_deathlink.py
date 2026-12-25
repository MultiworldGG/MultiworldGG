"""Regression tests for DeathLink while driving or operating a turret."""
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.player_type import RAC3PLAYERTYPE
from worlds.rac3.constants.region import RAC3REGION


class TestVehicleDeathLink(TestCase):
    def setUp(self):
        """Set up the client"""
        self.game = Rac3Interface()
        self.game.write_batcher = {}
        self.game.can_be_killed = Mock(return_value=True)
        self.game.options = SimpleNamespace(deathlink_behavior=0)
        self.game.player_type = RAC3PLAYERTYPE.RATCHET
        self.game.vehicle = 0x01A00000
        self.pvars = 0x01B00000
        self.health = self.pvars + 0x30
        self.game.pypine = Mock()
        pointers = {self.game.vehicle + 0x68: self.pvars, self.pvars: self.health}
        self.game.pypine.read_int32.side_effect = pointers.__getitem__
        self.game.pypine.read_int16.return_value = 0x1AD5

    def test_turret_destruction(self):
        for planet in (RAC3REGION.MARCADIA, RAC3REGION.METROPOLIS_RANGERS):
            with self.subTest(planet=planet):
                self.game.planet = planet
                writes = self.game.write_batcher
                writes.clear()
                types = self.game.DataType
                self.assertTrue(self.game.kill_player())
                self.game.pypine.read_int16.assert_called_with(self.game.vehicle + 0xAA)
                self.assertEqual(writes[self.health, types.FLOAT], 0.0)
                self.assertEqual(writes[self.pvars + 0x90, types.INT32], 1)
                self.assertEqual(writes[self.pvars + 0x98, types.INT32], 1)
                self.assertEqual(writes[self.game.vehicle + 0x20, types.INT8], 5)
                self.assertNotIn((self.game.vehicle + 0xCB, types.INT8), writes)
                self.assertNotIn((self.game.vehicle + 0xBC, types.INT8), writes)

    def test_other_vehicles_still_explode(self):
        for vehicle_class in (0x107E, 0x1A17):
            with self.subTest(vehicle_class=vehicle_class):
                self.game.write_batcher.clear()
                self.game.pypine.read_int16.return_value = vehicle_class
                self.assertTrue(self.game.kill_player())
                writes = self.game.write_batcher
                self.assertEqual(writes[self.game.vehicle + 0xBC, self.game.DataType.INT8], 9)
                self.assertNotIn((self.game.vehicle + 0x20, self.game.DataType.INT8), writes)

    def test_missing_vehicle_data_defers_death(self):
        for pointers in ([0], [self.pvars, 0]):
            self.game.pypine.read_int32.side_effect = pointers
            self.assertFalse(self.game.kill_player())
            self.assertFalse(self.game.write_batcher)
