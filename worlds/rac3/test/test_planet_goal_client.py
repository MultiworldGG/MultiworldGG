"""Regression tests for the client's Planet Completion goal."""
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.data.region import RAC3_REGION_DATA_TABLE
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.progress_flag import RAC3PROGRESSFLAG
from worlds.rac3.constants.region import RAC3REGION
from worlds.rac3.constants.version import RAC3VERSION
from worlds.rac3.options.arena_options import Arena
from worlds.rac3.options.rangers_options import Rangers


class TestPlanetGoalClient(TestCase):
    def setUp(self):
        """Set up the client for testing"""
        self.memory = {}
        self.interface = Rac3Interface()
        self.interface.current_game = RAC3VERSION.US_ID
        self.interface.checked_locations = set()
        self.interface.UnlockItem = {RAC3ITEM.TITANIUM_BOLT: 0}
        self.interface.pypine = Mock()
        self.interface.pypine.batch_read_int8.side_effect = (
            lambda addresses: [self.memory.get(address, 0) for address in addresses]
        )
        self.interface.options = SimpleNamespace(
            arena=Arena.option_all,
            rangers=Rangers.option_all,
            lock_cc=False,
            titanium_bolts=True,
            goal_planets=2,
            goal_nano=10,
            goal_crystal=0,
            goal_tbolts=0,
            goal_skillpoints=0,
            goal_completion=0,
            goal_qwark=0,
            goal_museum=0,
            goal_boss_qwark=0,
            goal_boss_two=0,
            goal_boss_noid=0,
            goal_boss_warship=0,
            goal_boss_scorpio=0,
            goal_boss_talos=0,
            goal_boss_gears=0,
            goal_boss_klunk=0,
            goal_nef=0,
            goal_bio=0,
        )

    def test_victory_and_status_count_completed_planets(self):
        self.interface.visited_planets = {RAC3REGION.VELDIN, RAC3REGION.QWARK_VID_COMIC_1, RAC3REGION.DAXX}
        self.memory[0x001426E7] = 1  # Florana Qwark defeat
        self.memory[0x0014275B] = 1  # Daxx Warship
        self.memory[RAC3_REGION_DATA_TABLE[RAC3REGION.OBANI_GEMINI].ACCESS_ADDRESS] = 1

        self.assertFalse(self.interface.check_victory(set()))
        with self.assertLogs("Client") as log:
            self.interface.get_goal_status(set())
        self.assertIn("Planets completed (1/2)", log.output[0])

        address, bit = RAC3PROGRESSFLAG.DAXX_INFILTRATE_THE_FACILITY
        self.memory[address] = 1 << bit
        self.assertTrue(self.interface.check_victory(set()))
        with self.assertLogs("Client") as log:
            self.interface.get_goal_status(set())
        self.assertIn("Planet completion requirement completed!", log.output[0])

    def test_only_eligible_planets_count(self):
        self.memory[0x0014276F] = 1  # Grand Prize Bout
        self.memory[RAC3_REGION_DATA_TABLE[RAC3REGION.HOLOSTAR_STUDIOS].ACCESS_ADDRESS] = 1
        self.memory[0x001426EA] = 1  # Meet Al
        self.assertEqual(self.interface.completed_planet_count(), 1)

        self.memory[0x00142771] = 1  # Scorpio fight
        self.assertEqual(self.interface.completed_planet_count(), 2)

        self.interface.options.arena = Arena.option_first_only
        self.interface.options.rangers = Rangers.option_optional_missions
        self.assertEqual(self.interface.completed_planet_count(), 0)

    def test_aridia_counts_mission_five_completion(self):
        self.assertEqual(self.interface.completed_planet_count(), 0)
        address, bit = RAC3PROGRESSFLAG.ARIDIA_5TH_MISSION_COMPLETE
        self.memory[address] = 1 << bit
        self.assertEqual(self.interface.completed_planet_count(), 1)
