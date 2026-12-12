"""Randomize Champions: the champion map, its effect on logic and slot data."""
from test.bases import WorldTestBase

from ..champions import CHAMPIONS
from ..monster_logic import UNCATCHABLE, monster_rooms


class ChampionsBase(WorldTestBase):
    game = "Monster Sanctuary"
    mode = 0

    def check(self):
        world = self.multiworld.worlds[1]
        vanilla = dict(CHAMPIONS)
        fought = {room: world.champion_map.get(room, champ) for room, champ in vanilla.items()}
        self.assertEqual(len(set(fought.values())), len(fought), "no monster is champion twice")
        self.assertFalse(set(fought.values()) & UNCATCHABLE)
        data = world.fill_slot_data()
        self.assertEqual(len(world.champion_map), len(data["champion_map"]))
        for room, entry in data["champion_map"].items():
            self.assertEqual(vanilla[room], entry["from"])
            self.assertNotEqual(entry["from"], entry["to"])
            # Logic counts the new champion as met in that room, the old one not.
            rooms = monster_rooms(world.monster_map, world.champion_map)
            self.assertIn(room, rooms[entry["to"]])
            self.assertNotIn(room, rooms.get(entry["from"], []))
            self.assertIn(room, data["monster_locations"][entry["to"]]["champion"])
        return world


class TestChampionsOff(ChampionsBase):
    def test_vanilla(self):
        self.assertEqual({}, self.check().champion_map)


class TestChampionsShuffle(ChampionsBase):
    options = {"champran": 1}

    def test_shuffled(self):
        world = self.check()
        self.assertTrue(world.champion_map)
        self.assertTrue(set(world.champion_map.values()) <= {champ for _, champ in CHAMPIONS})


class TestChampionsRandom(ChampionsBase):
    options = {"champran": 2, "monrantyp": 1, "monrangrp": 2}

    def test_random(self):
        self.assertTrue(self.check().champion_map)
