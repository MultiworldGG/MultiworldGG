"""One-way shortcuts and the lowered lava (shortcuts.py)."""
from test.bases import WorldTestBase

from ..shortcuts import SHORTCUT_EVENTS, SHORTCUT_LINKS


class TestShortcuts(WorldTestBase):
    game = "Monster Sanctuary"
    options = {"forgeche": True, "underche": True}

    def state_without(self, *names):
        state = self.multiworld.get_all_state(False)
        for item in list(state.prog_items[1]):
            if item in names:
                del state.prog_items[1][item]
        # Events are collected by sweeping; drop them so they are re-earned.
        events = {item for item, _count, _where in SHORTCUT_EVENTS.values()}
        for item in events:
            state.prog_items[1].pop(item, None)
        state.sweep_for_advancements()
        return state

    def test_lava_needs_the_runestone_shard(self):
        lava = "Magma Chamber Lowered Lava (MagmaChamber_Runestone)"
        pit = self.multiworld.get_entrance("MagmaChamber_Center2_Middle -> MagmaChamber_Center2_Lower", 1)
        without = self.state_without("Runestone Shard")
        self.assertTrue(self.multiworld.get_region("MagmaChamber_Runestone", 1).can_reach(without))
        self.assertFalse(self.multiworld.get_location(lava, 1).can_reach(without))
        self.assertFalse(pit.can_reach(without))
        self.assertTrue(pit.can_reach(self.multiworld.get_all_state(False)))

    def test_no_way_back_up_from_the_forgotten_world(self):
        # Dropping into the Forgotten World is one way.
        fall = self.multiworld.get_region("ForgottenWorld_Fall1", 1)
        self.assertNotIn("HorizonBeach_FWEntrance4", [e.connected_region.name for e in fall.exits])

    def test_forgotten_world_exit_opens_from_inside(self):
        # The door from Horizon Beach into the exit room only opens from the
        # Forgotten World side, after the boulder there is moved.
        exit_door = self.multiworld.get_entrance("HorizonBeach_Center5 -> HorizonBeach_FWExit", 1)
        self.assertIn("FWHB", exit_door.ms_logic[0])
        state = self.multiworld.get_all_state(False)
        self.assertTrue(exit_door.can_reach(state))

    def test_horizon_beach_is_reached_without_the_forgotten_world(self):
        self.assertTrue(any(a == "HorizonBeach_West2_Entrance" and b == "HorizonBeach_West2"
                            for a, b, _logic in SHORTCUT_LINKS))
        state = self.state_without("Forgotten World to Horizon Beach Shortcut")
        self.assertTrue(self.multiworld.get_region("HorizonBeach_West2", 1).can_reach(state))

    def test_abandoned_tower_needs_all_workshop_keys(self):
        # The wall to the tower moves when the lever in the Mad Eye room is
        # pulled, and that room is behind all three Mystical Workshop Keys.
        from BaseClasses import CollectionState
        pool = [item for item in self.multiworld.itempool if item.player == 1 and item.advancement]
        keys = [item for item in pool if item.name == "Mystical Workshop Key"]
        self.assertEqual(3, len(keys))
        tower = self.multiworld.get_region("AbandonedTower_Entrance", 1)
        for held in (2, 3):
            state = CollectionState(self.multiworld)
            for item in [item for item in pool if item not in keys] + keys[:held]:
                state.collect(item, True)
            state.sweep_for_advancements()
            self.assertEqual(held == 3, tower.can_reach(state), f"{held} keys")
