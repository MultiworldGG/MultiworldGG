import json

from . import MonsterSanctuaryTestBase
from .. import ability_data
from ..monster_logic import (ENCOUNTERS, covers_every_obstacle, monster_item_name,
                             monster_rooms, native_monsters)
from ..rules import RuleFactory


class TestDefault(MonsterSanctuaryTestBase):
    """WorldTestBase also runs: all locations reachable with all items, something
    reachable with nothing, and a full fill."""

    def test_goal_needs_key_of_power(self) -> None:
        from BaseClasses import CollectionState
        pool = [item for item in self.multiworld.itempool if item.player == self.player]
        state = CollectionState(self.multiworld)
        self.assertFalse(self.multiworld.can_beat_game(state))
        for item in pool:
            if item.name != "Key of Power":
                state.collect(item, True)
        self.assertFalse(self.multiworld.can_beat_game(state), "beatable without the Key of Power")
        state.collect(next(item for item in pool if item.name == "Key of Power"), True)
        self.assertTrue(self.multiworld.can_beat_game(state))

    def test_every_obstacle_is_clearable_with_everything(self) -> None:
        self.collect_all_but([])
        for token, obstacle in RuleFactory.obstacle_table.items():
            rule = RuleFactory.build_rule(token, self.player)
            self.assertTrue(rule(self.multiworld.state), f"{token} ({obstacle}) can never be cleared")

    def test_remove_story_on_by_default(self) -> None:
        # Logic treats story-blocked paths as open, so the game must skip them too.
        self.assertEqual(1, self.world.fill_slot_data()["remlore"])

    def test_slot_data_is_json(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertEqual(json.loads(json.dumps(slot_data)), slot_data)
        self.assertEqual(slot_data["monster_map"], {})
        self.assertEqual(slot_data["starters"], [])


class TestData(MonsterSanctuaryTestBase):
    run_default_tests = False

    def test_encounter_monsters_are_known(self) -> None:
        for scene, room in ENCOUNTERS.items():
            for name in room["wild"] + room["champion"]:
                self.assertIn(name, ability_data.monsterlist, f"{name} in {scene}")

    def test_vanilla_placement_covers_every_obstacle(self) -> None:
        self.assertTrue(covers_every_obstacle({}))

    def test_monster_events_in_a_fixed_order(self) -> None:
        # Events are created in monster_rooms order; set order changes between
        # runs (string hashing), which made generation non-deterministic.
        menu = [loc.name for loc in self.multiworld.get_region("Menu", self.player).locations
                if loc.name.startswith("Meet ")]
        self.assertEqual(sorted(menu), menu)
        self.assertEqual(sorted(monster_rooms({})), list(monster_rooms({})))


class _Randomized(MonsterSanctuaryTestBase):
    run_default_tests = False
    grouping = 0

    @property
    def options(self):
        return {"monrantyp": "per_slot", "monrangrp": self.grouping, "startran": True, "skillran": True}

    def test_reachable_and_slot_data(self) -> None:
        if type(self) is _Randomized:
            return
        self.collect_all_but([])
        unreachable = [loc.name for loc in self.multiworld.get_locations(self.player)
                       if not loc.can_reach(self.multiworld.state)]
        self.assertEqual(unreachable, [])
        slot_data = self.world.fill_slot_data()
        self.assertTrue(slot_data["monster_map"], "monsters were not shuffled")
        self.assertEqual(len(slot_data["starters"]), 4)
        for area, changes in slot_data["monster_map"].items():
            for src, dst in changes.items():
                self.assertIn(src, ability_data.monsterlist)
                self.assertIn(dst, ability_data.monsterlist)
        # every shuffled-in monster is something logic knows how to collect
        self.assertTrue(all(monster_item_name(m) for m in slot_data["starters"]))


class TestRegion(_Randomized):
    grouping = 0


class TestBalanced(_Randomized):
    grouping = 1


class TestCompletelyRandom(_Randomized):
    grouping = 2


class TestRegionSpectral(_Randomized):
    grouping = 3


class TestBalancedEarlySpectral(_Randomized):
    grouping = 4


class TestBalancedLateSpectral(_Randomized):
    grouping = 5


class TestRandomSpectral(_Randomized):
    grouping = 6


class TestMadLordAndChampions(MonsterSanctuaryTestBase):
    options = {"goal": "mad_lord_and", "champreq": 12}

    def test_key_of_power_comes_from_champions(self) -> None:
        self.assertNotIn("Key of Power", [i.name for i in self.multiworld.itempool if i.player == self.player])
        event = self.multiworld.get_location("Defeat 12 Champions", self.player)
        self.assertEqual(event.item.name, "Key of Power")
        self.assertEqual(self.world.fill_slot_data()["champreq"], 12)
        self.assertEqual(len(self.world.fill_slot_data()["champions"]), 26)


class TestAllChampions(MonsterSanctuaryTestBase):
    options = {"goal": "all_champions"}

    def test_goal_needs_every_champion(self) -> None:
        from BaseClasses import CollectionState
        from ..champions import CHAMPIONS, CHAMPION_EVENT
        state = CollectionState(self.multiworld)
        for item in self.multiworld.itempool:
            if item.player == self.player:
                state.collect(item, True)
        state.sweep_for_advancements()
        self.assertEqual(state.count(CHAMPION_EVENT, self.player), len(CHAMPIONS))
        self.assertTrue(self.multiworld.can_beat_game(state))
        state.remove(next(loc.item for loc in self.multiworld.get_locations(self.player) if loc.name == "Defeat Draconoir"))
        self.assertFalse(self.multiworld.can_beat_game(state))


class TestBlobBurgNeedsMonuments(MonsterSanctuaryTestBase):
    run_default_tests = False

    def test_entry(self) -> None:
        entry = self.multiworld.get_entrance("MagmaChamber_West7 -> BlobBurg_East1", self.player)
        self.collect_all_but(["Blob Key"])
        self.assertFalse(entry.can_reach(self.multiworld.state))
        self.collect_by_name("Blob Key")
        self.assertTrue(entry.can_reach(self.multiworld.state))



class TestKeyDoors(MonsterSanctuaryTestBase):
    """Opening a locked door uses up a key, and any key of the area fits any of
    its doors, so every locked door needs all of that area's keys."""
    run_default_tests = False
    options = {"underche": True}

    # Entrance through a locked door -> (key item, keys in the area).
    DOORS = {
        "MountainPath_Center3 -> MountainPath_Center7": ("Mountain Path Key", 1),
        "BlueCave_North1 -> BlueCave_Switches": ("Blue Caves Key", 3),
        "BlueCave_CentralPart -> BlueCave_South1_Upper": ("Blue Caves Key", 3),
        "BlueCave_CentralPart -> BlueCave_ChampionRoom": ("Blue Caves Key", 3),
        "StrongholdDungeon_South3 -> StrongholdDungeon_South4": ("Stronghold Dungeon Key", 2),
        "StrongholdDungeon_East1_NW -> StrongholdDungeon_East1_NE": ("Stronghold Dungeon Key", 2),
        "AncientWoods_Center2 -> AncientWoods_Center5": ("Ancient Woods Key", 3),
        "AncientWoods_North2 -> AncientWoods_North3": ("Ancient Woods Key", 3),
        "MagmaChamber_Center9_Middle -> MagmaChamber_PuppyRoom": ("Magma Chamber Key", 2),
        "MagmaChamber_AlchemistLab_West -> MagmaChamber_AlchemistLab_East": ("Magma Chamber Key", 2),
        "MysticalWorkshop_North6 -> MysticalWorkshop_North4_Lower": ("Mystical Workshop Key", 3),
        "Underworld_EastCatacomb3 -> Underworld_EastCatacomb4": ("Underworld Key", 1),
    }

    def test_every_door_needs_all_area_keys(self) -> None:
        from BaseClasses import CollectionState
        pool = [item for item in self.multiworld.itempool if item.player == self.player]
        for entrance_name, (key, count) in self.DOORS.items():
            with self.subTest(entrance_name):
                self.assertEqual(count, sum(1 for item in pool if item.name == key))
                entrance = self.multiworld.get_entrance(entrance_name, self.player)
                state = CollectionState(self.multiworld)
                for item in pool:
                    if item.name != key:
                        state.collect(item, True)
                for location in self.multiworld.get_locations(self.player):
                    if location.address is None and location.item and location.item.name != key:
                        state.collect(location.item, True)   # monster and other events
                keys = [item for item in pool if item.name == key]
                for held in range(count):
                    self.assertFalse(entrance.access_rule(state), f"opens with {held} of {count} keys")
                    state.collect(keys[held], True)
                self.assertTrue(entrance.access_rule(state))

    def test_switch_room_platforms(self) -> None:
        exit_ = self.multiworld.get_entrance("BlueCave_Platforms -> BlueCave_NorthFork_Lower", self.player)
        self.assertFalse(exit_.access_rule(self.multiworld.state))
        self.collect_by_name("Double Jump Boots")
        self.assertTrue(exit_.access_rule(self.multiworld.state))

def _location_areas(test) -> set:
    return {loc.parent_region.name.split("_", 1)[0]
            for loc in test.multiworld.get_locations(test.player) if loc.address is not None}


class TestAreasOffByDefault(MonsterSanctuaryTestBase):
    def test_underworld_and_forgotten_world_excluded(self) -> None:
        areas = _location_areas(self)
        self.assertNotIn("Underworld", areas)
        self.assertNotIn("ForgottenWorld", areas)
        # The Underworld Key stays: its door guards rooms whose monsters still count.
        self.assertIn("Underworld Key", [i.name for i in self.multiworld.itempool])
        real = [loc for loc in self.multiworld.get_locations(self.player) if loc.address is not None]
        self.assertEqual(len(real), len([i for i in self.multiworld.itempool if i.player == self.player]))


class TestAreasOn(MonsterSanctuaryTestBase):
    options = {"underche": True, "forgeche": True}

    def test_all_locations_present(self) -> None:
        from ..locations import location_table
        from ..gifts import GIFTS
        real = [loc for loc in self.multiworld.get_locations(self.player) if loc.address is not None]
        # Installed plugins add and remove locations (see test_plugins.py).
        added = sum(len(p.locations) for p in self.world.active_plugins)
        removed = len({name for p in self.world.active_plugins for name in p.removed_locations})
        self.assertEqual(len(real), len(location_table) + len(GIFTS) + added - removed)
        self.assertIn("Underworld", _location_areas(self))
        self.assertIn("ForgottenWorld", _location_areas(self))
        self.assertIn("Underworld Key", [i.name for i in self.multiworld.itempool])


class TestOnlyUnderworld(MonsterSanctuaryTestBase):
    options = {"underche": True}

    def test_only_underworld_present(self) -> None:
        areas = _location_areas(self)
        self.assertIn("Underworld", areas)
        self.assertNotIn("ForgottenWorld", areas)


class TestGifts(MonsterSanctuaryTestBase):
    run_default_tests = False

    def test_gift_rules(self) -> None:
        from ..gifts import GIFTS
        names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        # default options leave the Underworld and Forgotten World out
        present = [g for g in GIFTS if g[2].split("_")[0] not in ("Underworld", "ForgottenWorld")]
        self.assertTrue(all(g[1] in names for g in present))
        self.assertEqual(len({g[0] for g in GIFTS}), len(GIFTS))
        fisher = self.multiworld.get_location("(HB) Fisherman", self.player)
        self.collect_all_but(["Rare Seashell"])
        self.assertFalse(fisher.can_reach(self.multiworld.state))
        self.collect_by_name("Rare Seashell")
        self.assertTrue(fisher.can_reach(self.multiworld.state))

    def test_names_unique_against_chests(self) -> None:
        from ..gifts import GIFTS
        from ..locations import location_table
        chest_names = {loc.name for loc in location_table}
        self.assertFalse([g[1] for g in GIFTS if g[1] in chest_names])
