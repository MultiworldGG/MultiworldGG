"""Regression tests for open Ranger mission selection."""

from struct import unpack_from
from unittest import TestCase
from unittest.mock import call, Mock

from BaseClasses import CollectionState
from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.game_state import RAC3GAMESTATE
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.locations.general import RAC3LOCATION
from worlds.rac3.constants.locations.trophies import RAC3TROPHY
from worlds.rac3.constants.ranger_missions import (RANGER_AVAILABILITY_BRANCH, RANGER_AVAILABILITY_BRANCH_OFFSET,
                                                   RANGER_AVAILABILITY_DELAY_SLOT, RANGER_MISSION_PATCHES)
from worlds.rac3.constants.region import RAC3REGION
from worlds.rac3.constants.version import RAC3VERSION
from worlds.rac3.options.prog_wrench_options import ProgressiveWrench
from worlds.rac3.options.rangers_options import Rangers
from worlds.rac3.options.trophies_options import Trophies
from worlds.rac3.test.base import RAC3TestBase


class TestRangerMissionRules(RAC3TestBase):
    options = {
        "progressive_wrench": ProgressiveWrench.option_true,
        "rangers": Rangers.option_all,
        "trophies": Trophies.option_all,
    }

    def test_marcadia_facility_before_hit_n_run(self):
        state = CollectionState(self.multiworld)
        state.prog_items[self.player].clear()
        for item in (RAC3ITEM.FLORANA, RAC3ITEM.STARSHIP_PHOENIX, RAC3ITEM.MARCADIA):
            state.collect(self.world.create_item(item), prevent_sweep=True)

        self.assertTrue(self.world.get_location(RAC3LOCATION.MARCADIA_REFRACTOR).can_reach(state))
        meet_al = self.world.get_location(RAC3LOCATION.MARCADIA_MEET_AL)
        self.assertFalse(meet_al.can_reach(state))
        state.collect(self.world.create_item(RAC3ITEM.REFRACTOR), prevent_sweep=True)
        self.assertTrue(meet_al.can_reach(state))
        self.assertFalse(self.world.get_location(RAC3LOCATION.MARCADIA_RANGERS_5).can_reach(state))

    def test_finales_are_in_logic_with_their_own_requirements(self):
        state = CollectionState(self.multiworld)
        state.prog_items[self.player].clear()
        for item in (RAC3ITEM.FLORANA, RAC3ITEM.STARSHIP_PHOENIX, RAC3ITEM.MARCADIA, RAC3ITEM.BLACKWATER_CITY,
                     RAC3ITEM.ARIDIA, RAC3ITEM.METROPOLIS, RAC3ITEM.TYHRRANOSIS):
            state.collect(self.world.create_item(item), prevent_sweep=True)

        for location in (RAC3LOCATION.ARIDIA_RANGERS_5,
                         RAC3LOCATION.BLACKWATER_CITY_RANGERS_3,
                         RAC3LOCATION.TYHRRANOSIS_RANGERS_4):
            with self.subTest(location=location):
                self.assertTrue(self.world.get_location(location).can_reach(state))

        marcadia = self.world.get_location(RAC3LOCATION.MARCADIA_RANGERS_5)
        aridia_third = self.world.get_location(RAC3LOCATION.ARIDIA_RANGERS_3)
        metropolis = self.world.get_location(RAC3LOCATION.METROPOLIS_RANGERS_5)
        trophy = self.world.get_location(RAC3TROPHY.PHOENIX_FRIEND_OF_THE_RANGERS)
        self.assertFalse(marcadia.can_reach(state))
        self.assertFalse(aridia_third.can_reach(state))
        self.assertFalse(metropolis.can_reach(state))
        self.assertFalse(trophy.can_reach(state))

        state.collect(self.world.create_item(RAC3ITEM.PROGRESSIVE_WRENCH), prevent_sweep=True)
        self.assertTrue(marcadia.can_reach(state))
        self.assertFalse(aridia_third.can_reach(state))
        self.assertFalse(trophy.can_reach(state))

        state.collect(self.world.create_item(RAC3ITEM.GRAV_BOOTS), prevent_sweep=True)
        state.collect(self.world.create_item(RAC3ITEM.REFRACTOR), prevent_sweep=True)
        self.assertTrue(aridia_third.can_reach(state))
        self.assertTrue(metropolis.can_reach(state))
        self.assertTrue(trophy.can_reach(state))


class TestRangerMissionClient(TestCase):
    def test_dropship_mission_hooks_allow_missions_without_story_flags(self):
        for planet in (RAC3REGION.METROPOLIS, RAC3REGION.TYHRRANOSIS):
            with self.subTest(planet=planet):
                patch = RANGER_MISSION_PATCHES[planet]
                availability = patch.availability_addresses[RAC3VERSION.US_ID]

                code = patch.code_cave(availability)

                self.assertEqual(unpack_from("<2I", code, 40), (0x03E00008, 0x24020001))
                self.assertEqual(len(code), (16 + 13) * 4)

    def test_setup_stages_all_hooks_before_visiting_a_ranger_planet(self):
        interface = Rac3Interface()
        interface.planet = RAC3REGION.STARSHIP_PHOENIX
        interface.current_game = RAC3VERSION.US_GH_ID
        memory = {}
        interface._write_bytes = Mock(side_effect=lambda address, data, **_: memory.update({address: data}))
        interface._read_bytes = Mock(side_effect=lambda address, size, **_: memory[address][:size])
        interface._read32_batch = Mock()
        interface._write32 = Mock()

        interface.setup_ranger_mission_hooks()
        self.assertEqual(len(memory), len(RANGER_MISSION_PATCHES))
        interface._write32.assert_not_called()

        interface.game_state_value = RAC3GAMESTATE.UNPAUSED
        for planet in (RAC3REGION.ARIDIA, RAC3REGION.TYHRRANOSIS, RAC3REGION.METROPOLIS):
            with self.subTest(planet=planet):
                interface.planet = planet
                interface._write32.reset_mock()
                patch = RANGER_MISSION_PATCHES[planet]
                availability = patch.availability_addresses[RAC3VERSION.US_ID]
                address = availability + RANGER_AVAILABILITY_BRANCH_OFFSET
                interface._read32_batch.return_value = [
                    RANGER_AVAILABILITY_BRANCH, RANGER_AVAILABILITY_DELAY_SLOT,
                    0x0C000000 | ((availability + 0xE8) >> 2), 0x8E110068,
                ]
                self.assertTrue(interface.ranger_mission_cycler())
                self.assertEqual(interface._write_bytes.call_count, len(RANGER_MISSION_PATCHES))
                self.assertEqual(interface._write32.call_args_list, [
                    call(address, 0x08000000 | (patch.code_address >> 2), should_convert=False),
                    call(availability + 0x44C, 0x0C000000 | ((patch.code_address + 0x40) >> 2), should_convert=False),
                ])

    def test_hook_waits_for_payload_and_for_menu_to_close(self):
        interface = Rac3Interface()
        interface.planet = RAC3REGION.ARIDIA
        interface.current_game = RAC3VERSION.JP_ID
        interface.game_state_value = RAC3GAMESTATE.UNPAUSED
        patch = RANGER_MISSION_PATCHES[interface.planet]
        availability = patch.availability_addresses[interface.current_game]
        address = availability + RANGER_AVAILABILITY_BRANCH_OFFSET
        code = patch.code_cave(availability)
        replay = availability + 0x44C
        interface._read32_batch = Mock(return_value=[
            RANGER_AVAILABILITY_BRANCH, RANGER_AVAILABILITY_DELAY_SLOT,
            0x0C000000 | ((availability + 0xE8) >> 2), 0x8E110068,
        ])
        interface._read_bytes = Mock(return_value=b"")
        interface._write_bytes = Mock()
        interface._write32 = Mock()

        self.assertTrue(interface.ranger_mission_cycler())
        interface._read32_batch.assert_called_once_with([address, address + 4, replay, replay + 4],
                                                        should_convert=False)
        interface._write_bytes.assert_called_once_with(patch.code_address, code, should_convert=False)
        interface._write32.assert_not_called()

        interface._read_bytes.return_value = code
        interface.game_state_value = RAC3GAMESTATE.PAUSED
        self.assertFalse(interface.ranger_mission_cycler())
        interface._write32.assert_not_called()

        interface.game_state_value = RAC3GAMESTATE.UNPAUSED
        self.assertTrue(interface.ranger_mission_cycler())
        show_hook = 0x08000000 | (patch.code_address >> 2)
        replay_hook = 0x0C000000 | ((patch.code_address + 0x40) >> 2)
        self.assertEqual(interface._write32.call_args_list, [
            call(address, show_hook, should_convert=False), call(replay, replay_hook, should_convert=False),
        ])

        interface._write32.reset_mock()
        interface._read32_batch.return_value[0] = show_hook
        self.assertTrue(interface.ranger_mission_cycler())
        interface._write32.assert_called_once_with(replay, replay_hook, should_convert=False)
        interface._read32_batch.return_value[2] = replay_hook
        self.assertFalse(interface.ranger_mission_cycler())
