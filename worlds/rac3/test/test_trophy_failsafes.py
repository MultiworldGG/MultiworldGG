"""Regression tests for trophy awards bypassed by direct collection flag writes."""
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.data.location import RAC3_LOCATION_DATA_TABLE, TITANIUM_BOLT_LOCATIONS
from worlds.rac3.constants.data.position import RAC3POSITIONDATA
from worlds.rac3.constants.game_state import RAC3GAMESTATE
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.locations.general import MISSION_COUNTS, RAC3LOCATION
from worlds.rac3.constants.locations.trophies import RAC3TROPHY
from worlds.rac3.constants.status import RAC3STATUS
from worlds.rac3.constants.version import RAC3VERSION


class TestTrophyFailsafes(TestCase):
    def setUp(self):
        self.game = Rac3Interface()
        self.game.current_game = RAC3VERSION.US_ID
        self.game.game_state_value = RAC3GAMESTATE.UNPAUSED
        self.game.checked_locations = set()
        self.game.pre_end = 100
        self.game.player_pos = RAC3POSITIONDATA(0, 0, 0)
        self.game.options = SimpleNamespace(weapon_level_locations=False, titanium_bolts=True)
        self.game.UnlockItem = {RAC3ITEM.TITANIUM_BOLT: 0}
        self.game.pypine = Mock()
        self.memory = {}
        self.game.pypine.batch_read_int8.side_effect = (
            lambda addresses: [self.memory.get(address, 0) for address in addresses]
        )
        self.bolts = {location.CHECK_ADDRESS[0].ADDRESS for location in TITANIUM_BOLT_LOCATIONS}
        self.assertEqual(len(self.bolts), 40)

    def test_restored_flags_award_both_without_trophy_locations(self):
        self.game.skillpoints = 30
        self.memory.update(dict.fromkeys(self.bolts, 1))
        self.game.get_checked_location_codes([])
        self.assertEqual(self.game.write_batcher, {
            (RAC3STATUS.SKILL_MASTER_TROPHY, self.game.DataType.INT8): 1,
            (RAC3STATUS.TITANIUM_COLLECTOR_TROPHY, self.game.DataType.INT8): 1,
        })
        self.game.pypine.batch_read_int8.assert_called_once()

    def test_items_and_partial_progress_do_not_award_trophies(self):
        self.game.skillpoints = 29
        self.game.UnlockItem[RAC3ITEM.TITANIUM_BOLT] = 40
        self.memory.update(dict.fromkeys(self.bolts, 1))
        del self.memory[self.bolts.pop()]
        self.game.get_checked_location_codes([])
        self.assertFalse(self.game.write_batcher)

    def test_nanofinder_requires_200_nanotech_and_only_awards_once(self):
        self.game.max_health = 199
        self.game.get_checked_location_codes([])
        self.assertFalse(self.game.write_batcher)

        self.game.max_health = 200
        self.game.get_checked_location_codes([])
        self.assertEqual(self.game.write_batcher, {(RAC3STATUS.NANO_FINDER_TROPHY, self.game.DataType.INT8): 1})

        self.game.discard_pending_writes()
        self.memory[RAC3STATUS.NANO_FINDER_TROPHY] = 1
        code = RAC3_LOCATION_DATA_TABLE[RAC3TROPHY.PHOENIX_NANO_FINDER].AP_CODE
        self.assertEqual(self.game.get_checked_location_codes([code]), [code])
        self.assertFalse(self.game.write_batcher)

    def test_replayed_missions_award_both_without_trophy_locations(self):
        # The game checks nonzero win counts, including even counts after a replay.
        self.memory.update(dict.fromkeys(range(0x0014276E, 0x0014278D), 2))
        self.memory.update(dict.fromkeys(range(0x00142738, 0x0014273F), 2))
        self.memory.update(dict.fromkeys(range(0x00142741, 0x0014274E), 2))
        self.memory.update(dict.fromkeys((0x0014274F, 0x00142750, RAC3STATUS.VELDIN_COMPLETE), 1))
        self.game.get_checked_location_codes([])
        self.assertEqual(self.game.write_batcher, {
            (RAC3STATUS.FRIEND_OF_THE_RANGERS_TROPHY, self.game.DataType.INT8): 1,
            (RAC3STATUS.ANNIHILATION_NATION_CHAMPION_TROPHY, self.game.DataType.INT8): 1,
        })
        self.game.pypine.batch_read_int8.assert_called_once()

    def test_ranger_trophy_requires_veldin_and_actual_mission_counts(self):
        self.memory.update(dict.fromkeys(MISSION_COUNTS.values(), 1))
        self.memory[RAC3STATUS.ANNIHILATION_NATION_CHAMPION_TROPHY] = 1
        self.game.get_checked_location_codes([])
        self.assertFalse(self.game.write_batcher)

        self.memory[RAC3STATUS.VELDIN_COMPLETE] = 1
        mission = RAC3LOCATION.BLACKWATER_CITY_RANGERS_3
        self.memory[MISSION_COUNTS[mission]] = 0
        flag = RAC3_LOCATION_DATA_TABLE[mission].CHECK_ADDRESS[0]
        self.memory[flag.ADDRESS] = 1 << flag.VALUE
        self.game.get_checked_location_codes([])
        self.assertFalse(self.game.write_batcher)

    def test_arena_trophy_requires_every_challenge(self):
        self.memory.update(dict.fromkeys(MISSION_COUNTS.values(), 1))
        for challenge in (RAC3LOCATION.NATION_QWARKTASTIC_BATTLE, RAC3LOCATION.NATION_THE_ANNIHILATOR):
            with self.subTest(challenge=challenge):
                self.memory[MISSION_COUNTS[challenge]] = 0
                self.game.get_checked_location_codes([])
                self.assertFalse(self.game.write_batcher)
                self.memory[MISSION_COUNTS[challenge]] = 1

    def test_discarded_award_retries_before_reporting_location(self):
        self.game.skillpoints = 30
        code = RAC3_LOCATION_DATA_TABLE[RAC3TROPHY.PHOENIX_SKILL_MASTER].AP_CODE
        for _ in range(2):
            self.assertEqual(self.game.get_checked_location_codes([code]), [])
            self.assertEqual(self.game.write_batcher, {(RAC3STATUS.SKILL_MASTER_TROPHY, self.game.DataType.INT8): 1})
            self.game.discard_pending_writes()

        self.memory[RAC3STATUS.SKILL_MASTER_TROPHY] = 1
        self.assertEqual(self.game.get_checked_location_codes([code]), [code])
        self.assertFalse(self.game.write_batcher)

    def test_wait_for_stable_gameplay(self):
        self.game.max_health = 200
        self.game.skillpoints = 30
        self.memory.update(dict.fromkeys(self.bolts, 1))
        self.memory.update(dict.fromkeys(MISSION_COUNTS.values(), 1))
        self.memory[RAC3STATUS.VELDIN_COMPLETE] = 1
        self.game.between_planets = True
        self.game.get_checked_location_codes([])
        self.game.between_planets = False
        self.game.is_reloading = 1
        self.game.get_checked_location_codes([])
        self.game.is_reloading = 0
        self.game.game_state_value = RAC3GAMESTATE.PLANET_CHANGE
        self.game.get_checked_location_codes([])
        self.assertFalse(self.game.write_batcher)
