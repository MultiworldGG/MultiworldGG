"""Regression tests for the separate Annihilation Nation Infobots."""

from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from BaseClasses import CollectionState
from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.data.item import RAC3_ITEM_DATA_TABLE
from worlds.rac3.constants.data.ship_slot import RAC3_SHIP_DATA_TABLE
from worlds.rac3.constants.instruction import RAC3INSTRUCTION
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.locations.general import RAC3LOCATION
from worlds.rac3.constants.locations.vendors import RAC3VENDORLOCATION
from worlds.rac3.constants.nation import NATION_2_CHALLENGE_MASK, NATION_MENU_PATCHES
from worlds.rac3.constants.region import RAC3REGION
from worlds.rac3.constants.ship_slot import RAC3SHIPSLOT, SHIP_SLOTS
from worlds.rac3.constants.version import RAC3VERSION
from worlds.rac3.options.arena_options import Arena
from worlds.rac3.options.weapon_vendors_options import WeaponVendors
from worlds.rac3.rules import has_infobots
from worlds.rac3.test.base import RAC3TestBase


class TestNationRules(RAC3TestBase):
    options = {
        "arena": Arena.option_all,
        "weapon_vendors": WeaponVendors.option_true,
    }

    def test_challenges_follow_their_infobot(self):
        first = self.world.create_item(RAC3ITEM.ANNIHILATION_NATION_1)
        second = self.world.create_item(RAC3ITEM.ANNIHILATION_NATION_2)
        state = CollectionState(self.multiworld)
        for item in (first, second):
            while state.has(item.name, self.player):
                state.remove(item)
        for name in (RAC3ITEM.FLORANA, RAC3ITEM.STARSHIP_PHOENIX):
            state.collect(self.world.create_item(name), prevent_sweep=True)

        an1 = self.world.get_location(RAC3LOCATION.NATION_CHAMPIONSHIP_BOUT)
        an2 = self.world.get_location(RAC3LOCATION.NATION_CHAMPIONSHIP_BOUT_II)
        scorpio_reward = self.world.get_location(RAC3LOCATION.NATION_INFOBOT_HOLOSTAR)
        agents = self.world.get_location(RAC3VENDORLOCATION.NATION_AGENTS)
        self.assertFalse(agents.can_reach(state))

        state.collect(second, prevent_sweep=True)
        self.assertTrue(agents.can_reach(state))
        self.assertFalse(an1.can_reach(state))
        self.assertTrue(an2.can_reach(state))
        self.assertTrue(scorpio_reward.can_reach(state))

        state.remove(second)
        state.collect(first, prevent_sweep=True)
        self.assertTrue(agents.can_reach(state))
        self.assertTrue(an1.can_reach(state))
        self.assertFalse(an2.can_reach(state))
        self.assertFalse(scorpio_reward.can_reach(state))

    def test_both_infobots_count_as_one_destination(self):
        state = CollectionState(self.multiworld)
        state.prog_items[self.player].clear()
        state.collect(self.world.create_item(RAC3ITEM.ANNIHILATION_NATION_1), prevent_sweep=True)
        state.collect(self.world.create_item(RAC3ITEM.ANNIHILATION_NATION_2), prevent_sweep=True)
        self.assertTrue(has_infobots(1).resolve(self.world)(state))
        self.assertFalse(has_infobots(2).resolve(self.world)(state))
        state.collect(self.world.create_item(RAC3ITEM.FLORANA), prevent_sweep=True)
        self.assertTrue(has_infobots(2).resolve(self.world)(state))


class TestNationClient(TestCase):
    def test_both_receipt_orders_share_a_slot_and_unlock_agents(self):
        an1 = RAC3ITEM.ANNIHILATION_NATION_1
        an2 = RAC3ITEM.ANNIHILATION_NATION_2
        for first, second in ((an1, an2), (an2, an1)):
            with self.subTest(first=first):
                interface = Rac3Interface()
                interface.options = SimpleNamespace(weapon_vendors=True, vendor_access=False, ngplus_vendors=False)
                interface.UnlockItem = dict.fromkeys(RAC3_ITEM_DATA_TABLE, 0)
                interface.UnlockItem[RAC3SHIPSLOT.SLOT_0] = 0
                interface.checked_locations = set()
                interface._write8 = Mock()

                interface.determine_weapon_vendor_items()
                self.assertNotIn(RAC3ITEM.AGENTS_OF_DOOM, interface.weapon_vendor_items)
                interface.item_received(RAC3_ITEM_DATA_TABLE[RAC3ITEM.FLORANA].AP_CODE, None, None, 0)
                interface.item_received(RAC3_ITEM_DATA_TABLE[first].AP_CODE, None, None, 0)
                interface.determine_weapon_vendor_items()
                self.assertIn(RAC3ITEM.AGENTS_OF_DOOM, interface.weapon_vendor_items)
                interface.item_received(RAC3_ITEM_DATA_TABLE[second].AP_CODE, None, None, 0)
                interface.item_received(RAC3_ITEM_DATA_TABLE[RAC3ITEM.DAXX].AP_CODE, None, None, 0)

                interface.planet_cycler()
                self.assertEqual(interface.get_planet_ship_slot(RAC3REGION.ANNIHILATION_NATION), 2)
                self.assertEqual(interface.get_planet_ship_slot(RAC3REGION.DAXX), 3)
                nation_slots = [entry.args[0] for entry in interface._write8.call_args_list if entry.args[1] == 0x07]
                self.assertEqual(nation_slots, [RAC3_SHIP_DATA_TABLE[SHIP_SLOTS[1]].SLOT_ADDRESS])

    def test_patch_publishes_entry_points_after_the_payload(self):
        interface = Rac3Interface()
        interface.planet = RAC3REGION.ANNIHILATION_NATION
        interface.current_game = RAC3VERSION.JP_ID
        interface.UnlockItem = {RAC3ITEM.ANNIHILATION_NATION_1: 0, RAC3ITEM.ANNIHILATION_NATION_2: 1}
        patch = NATION_MENU_PATCHES[interface.current_game]
        mask_address = RAC3INSTRUCTION.NATION_ALLOWED_CHALLENGES
        code_address = RAC3INSTRUCTION.NATION_BUILD_CHALLENGES
        patches = patch.instruction_patches()
        words = {address: original for address, (original, _) in patches.items()}
        interface._read32_batch = Mock(side_effect=lambda addresses, **_: [words.get(a, 0) for a in addresses])
        interface._read_bytes = Mock(return_value=b"")
        interface._write32 = Mock()
        interface._write_bytes = Mock()

        interface.nation_challenge_cycler()
        interface._write_bytes.assert_called_once_with(code_address, patch.code_cave(), should_convert=False)
        interface._write32.assert_called_once_with(mask_address, NATION_2_CHALLENGE_MASK, should_convert=False)

        words[mask_address] = NATION_2_CHALLENGE_MASK
        interface._read_bytes.return_value = patch.code_cave()
        interface._write32.reset_mock()
        interface.nation_challenge_cycler()
        self.assertEqual([entry.args for entry in interface._write32.call_args_list],
                         [(address, patched) for address, (_, patched) in patches.items()])
