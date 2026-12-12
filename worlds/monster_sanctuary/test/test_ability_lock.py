"""Ability Lock option: unlock items in the pool, logic needs them, slot data."""
from collections import Counter

from test.bases import WorldTestBase

from .. import ability_locks


class AbilityLockBase(WorldTestBase):
    game = "Monster Sanctuary"
    mode = 0

    def pool(self):
        return Counter(item.name for item in self.multiworld.itempool if item.player == 1)

    def check_pool(self):
        pool = self.pool()
        for name, count in ability_locks.pool_items(self.mode).items():
            self.assertEqual(count, pool[name], name)
        others = ability_locks.ITEM_NAMES - set(ability_locks.pool_items(self.mode))
        self.assertFalse([name for name in others if pool[name]], "only this mode's unlock items")

    def check_slot_data(self):
        data = self.multiworld.worlds[1].fill_slot_data()
        self.assertEqual(self.mode, data["ability_lock"])
        if self.mode:
            self.assertEqual(len(ability_locks.MONSTERS), len(data["ability_requirements"]))
            pool = self.pool()
            for monster, needs in data["ability_requirements"].items():
                for item, n in needs:
                    self.assertGreaterEqual(pool[item], n, f"{monster} needs {n} {item}")
        else:
            self.assertEqual({}, data["ability_requirements"])


class TestAbilityLockOff(AbilityLockBase):
    def test_pool_and_slot_data(self):
        self.check_pool()
        self.check_slot_data()


class TestAbilityLockType(AbilityLockBase):
    options = {"ability_lock": 1}
    mode = 1

    def test_pool_and_slot_data(self):
        self.check_pool()
        self.check_slot_data()
        self.assertEqual(16, len(ability_locks.pool_items(1)))


class TestAbilityLockAbility(AbilityLockBase):
    options = {"ability_lock": 2}
    mode = 2

    def test_pool_and_slot_data(self):
        self.check_pool()
        self.check_slot_data()

    def test_breakable_wall_needs_unlock(self):
        # Claws/Slash/... clear breakable walls: without any wall unlock item the
        # chest behind the Mountain Path breakable wall is out of logic even with
        # every monster event collected.
        location = "(MP) Tutorial Chest Behind Breakable Wall"
        wall_items = {"Ability - Claws", "Ability - Tackle", "Ability - Slash", "Ability - Heavy Punch",
                      "Ability - Toxic Slam", "Ability - Crush", "Ability - Light Crush",
                      "Ability - Corrosive Jabs", "Ability - Charging Mount"}
        everything_else = [item for item in self.multiworld.itempool
                           if item.player == 1 and item.advancement and item.name not in wall_items]
        self.collect(everything_else)
        self.assertFalse(self.can_reach_location(location))
        self.collect_by_name("Ability - Claws")
        self.assertTrue(self.can_reach_location(location))


class TestAbilityLockSpecies(AbilityLockBase):
    options = {"ability_lock": 3}
    mode = 3

    def test_pool_and_slot_data(self):
        self.check_pool()
        self.check_slot_data()


class TestAbilityLockProgression(AbilityLockBase):
    options = {"ability_lock": 4}
    mode = 4

    def test_pool_and_slot_data(self):
        self.check_pool()
        self.check_slot_data()


class TestAbilityLockCombo(AbilityLockBase):
    options = {"ability_lock": 5}
    mode = 5

    def test_pool_and_slot_data(self):
        self.check_pool()
        self.check_slot_data()


class TestUnlockItemIds(WorldTestBase):
    game = "Monster Sanctuary"

    def test_ids_fixed_and_unique(self):
        from .. import MonsterSanctuaryWorld
        ids = [item.id for item in ability_locks.ITEM_DEFS]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(69200, min(ids))
        for item in ability_locks.ITEM_DEFS:
            self.assertEqual(item.id, MonsterSanctuaryWorld.item_name_to_id[item.name])
