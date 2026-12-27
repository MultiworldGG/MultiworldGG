"""Regression tests for the Planet Completion goal."""
from worlds.rac3.constants.event import RAC3EVENT
from worlds.rac3.options.arena_options import Arena
from worlds.rac3.options.goal_planets_options import GoalPlanets
from worlds.rac3.options.rangers_options import Rangers
from worlds.rac3.test.base import RAC3TestBase


class TestPlanetGoal(RAC3TestBase):
    options = {
        "goal_planets": GoalPlanets.range_end,
        "arena": Arena.option_first_only,
        "rangers": Rangers.option_none,
    }

    def test_goal_caps_at_eligible_planets(self):
        self.assertEqual(self.world.options.goal_planets.value, 12)

        state = self.multiworld.get_all_state()
        planet_goal = self.world.get_location(RAC3EVENT.PLANETS[0])
        self.assertTrue(planet_goal.can_reach(state))

        # A partial Arena setting does not let Nation substitute for an eligible planet.
        self.assertTrue(state.has(RAC3EVENT.AN_COMPLETE[1], self.player))
        loc = self.world.get_location(RAC3EVENT.KOROS_COMPLETE[0])
        if loc.item:
            state.remove(loc.item)
        self.assertFalse(planet_goal.can_reach(state))

    def test_low_goal_is_preserved(self):
        self.world.options.arena.value = Arena.option_none
        self.world.options.goal_planets.value = 1
        self.world.sanitize_options()
        self.assertEqual(self.world.options.goal_planets.value, 1)
