"""Regression tests for the Command Center lock and post-unlock goals."""
from types import SimpleNamespace
from unittest.mock import Mock

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.event import RAC3EVENT
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.locations.general import RAC3LOCATION
from worlds.rac3.constants.locations.trophies import RAC3TROPHY
from worlds.rac3.constants.options import RAC3OPTION
from worlds.rac3.locations import get_completion_location_names
from worlds.rac3.options.goal_bio_options import GoalBio
from worlds.rac3.options.goal_museum_options import GoalMuseum
from worlds.rac3.options.goal_nef_options import GoalNef
from worlds.rac3.options.goal_tbolts_options import GoalTbolts
from worlds.rac3.options.lock_cc_options import LockCommandCenter
from worlds.rac3.options.ngplus_item_options import NGPlusItems
from worlds.rac3.options.titanium_bolts_options import TitaniumBolts
from worlds.rac3.test.base import RAC3TestBase


class TestCommandCenterGoal(RAC3TestBase):
    options = {
        "goal_bio": GoalBio.option_false,
        "goal_nef": GoalNef.option_true,
        "goal_museum": GoalMuseum.option_true,
        "goal_tbolts": GoalTbolts.range_end,
        "lock_command_center": LockCommandCenter.option_true,
        "ngplus_items": NGPlusItems.option_true,
        "titanium_bolts": TitaniumBolts.option_false,
    }

    def test_lock_is_ignored_when_neither_final_boss_is_required(self) -> None:
        self.options = {**type(self).options, "goal_nef": GoalNef.option_false}
        self.world_setup(seed=42)
        slot_data = self.world.fill_slot_data()
        self.assertEqual(slot_data[RAC3OPTION.LOCK_CC], 0)
        self.assertEqual(slot_data[RAC3OPTION.GOAL_TBOLTS], 40)
        self.assertEqual(slot_data[RAC3OPTION.GOAL_MUSEUM], 1)
        self.assertIsNone(self.world.get_location(RAC3LOCATION.COMMAND_CENTER_INFOBOT).item)

        location_names = {loc.name for loc in self.world.get_locations() if loc.address}
        completion_locations = get_completion_location_names(location_names, False)
        self.assertIn(RAC3TROPHY.COMMAND_LAWRENCE, completion_locations)
        self.assertEqual(slot_data[RAC3OPTION.PRE_END], len(completion_locations))

    def test_only_the_maximum_vanilla_titanium_bolt_goal_is_reduced(self) -> None:
        for randomized, target, expected in ((TitaniumBolts.option_false, 40, 39),
                                             (TitaniumBolts.option_false, 39, 39),
                                             (TitaniumBolts.option_true, 40, 40),):
            with self.subTest(randomized=randomized, target=target):
                self.options = {**type(self).options, "titanium_bolts": randomized, "goal_tbolts": target}
                self.world_setup(seed=42)
                slot_data = self.world.fill_slot_data()
                self.assertEqual(slot_data[RAC3OPTION.LOCK_CC], 1)
                self.assertEqual(slot_data[RAC3OPTION.GOAL_TBOLTS], expected)

    def test_generator_requires_museum_after_unlock_and_all_bolts_for_collector(self) -> None:
        state = self.multiworld.get_all_state()
        infobot = self.world.get_location(RAC3LOCATION.COMMAND_CENTER_INFOBOT)
        museum = self.world.get_location(RAC3EVENT.PHOENIX_MUSEUM[0])
        victory = self.world.get_location(RAC3EVENT.VICTORY[0])
        collector = self.world.get_location(RAC3TROPHY.PHOENIX_TITANIUM_COLLECTOR)
        self.assertTrue(victory.can_reach(state))
        self.assertTrue(collector.can_reach(state))

        if museum.item:
            state.remove(museum.item)
        self.assertFalse(victory.can_reach(state))
        self.assertTrue(infobot.can_reach(state))
        if infobot.item:
            state.remove(infobot.item)
        self.assertFalse(state.has(RAC3ITEM.COMMAND_CENTER, self.player))
        self.assertFalse(collector.can_reach(state))
        self.assertTrue(self.world.get_location(RAC3EVENT.T_BOLT[0]).can_reach(state))

    def test_client_releases_the_infobot_before_museum_completion(self) -> None:
        interface = Rac3Interface()
        interface.options = SimpleNamespace()
        interface.proc_option(self.world.fill_slot_data())
        interface.checked_locations = set()
        interface.collect_locations = Mock()
        interface.titanium_bolt_count = Mock(return_value=39)
        infobot = self.world.get_location(RAC3LOCATION.COMMAND_CENTER_INFOBOT)
        server_locations = {infobot.address}

        self.assertFalse(interface.check_victory(server_locations))
        interface.collect_locations.assert_called_once_with({infobot.name})
        interface.boss_nef = 1
        interface.museum_unlocked = True
        self.assertFalse(interface.check_victory(server_locations))
        interface.museum_visited = True
        self.assertTrue(interface.check_victory(server_locations))
