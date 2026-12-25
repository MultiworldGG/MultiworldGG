"""Galactic Map counts with and without Universal Tracker."""
from unittest import TestCase

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.data.location import RAC3_LOCATION_DATA_TABLE
from worlds.rac3.constants.locations.general import RAC3LOCATION
from worlds.rac3.constants.locations.vendors import RAC3VENDORLOCATION
from worlds.rac3.constants.region import RAC3REGION


class TestGalacticMap(TestCase):
    def setUp(self) -> None:
        self.game = Rac3Interface()
        self.game.checked_locations = set()
        self.first = RAC3LOCATION.BLACKWATER_CITY_RANGERS_1
        self.second = RAC3LOCATION.BLACKWATER_CITY_RANGERS_2
        self.third = RAC3LOCATION.BLACKWATER_CITY_RANGERS_3
        self.mega = RAC3VENDORLOCATION.NGPLUS_MEGA_SHOCK_CANNON
        self.server = {RAC3_LOCATION_DATA_TABLE[name].AP_CODE for name in (
            self.first, self.second, self.third, self.mega
        )}

    def test_tracker_unavailable_and_empty(self) -> None:
        text, _ = self.game.format_galactic_map_counts(RAC3REGION.BLACKWATER_CITY, self.server, set())
        self.assertNotIn("In Logic", text)
        self.game.update_in_logic_locations([])
        text, _ = self.game.format_galactic_map_counts(RAC3REGION.BLACKWATER_CITY, self.server, set())
        self.assertIn("\x08In Logic: \x0c0", text)

    def test_only_remaining_checks_on_selected_planet(self) -> None:
        self.game.update_in_logic_locations([
            self.first, self.second, self.third, self.third, RAC3LOCATION.BLACKWATER_CITY_COMPLETE, self.mega
        ])
        self.game.checked_locations.add(self.first)
        checked = {RAC3_LOCATION_DATA_TABLE[self.second].AP_CODE}
        text, _ = self.game.format_galactic_map_counts(RAC3REGION.BLACKWATER_CITY, self.server, checked)
        self.assertTrue(text.startswith("\x08Total: \x0c2/3 \x08In Logic: \x0a1"))
        text, _ = self.game.format_galactic_map_counts(RAC3REGION.STARSHIP_PHOENIX, self.server, checked)
        self.assertIn("\x08In Logic: \x0a1", text)
        self.game.update_in_logic_locations([self.third])
        text, _ = self.game.format_galactic_map_counts(RAC3REGION.STARSHIP_PHOENIX, self.server, checked)
        self.assertIn("\x08In Logic: \x0c0", text)
