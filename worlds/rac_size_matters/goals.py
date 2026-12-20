"""Goal selection shared by generation, Universal Tracker and the client."""

import logging

from rule_builder.rules import And, CanReachRegion, Rule

from Options import OptionError

from .constants import Rac5CutsceneLocations, Rac5Locations, Rac5Planets
from .data.models import RACItem, RACLocation
from .locations import ALL_LOCATIONS, MENU_REGION
from .locations.quodrona import VICTORY_RULE
from .locations.shared import required_clank_challenges, required_skill_points
from .options import ClankChallenges, Goal, LockOtto, PickAndMixGoals, SkillPoints
from .rules._helpers import CanReachAllClankChallenges, CanReachAllSkillPoints, CanReachAllTitaniumBolts

GOAL_EVENTS: dict[int, str] = {
    Goal.option_defeat_otto: "Quodrona Completed",
    Goal.option_all_skill_points: "All Skill Points Completed",
    Goal.option_all_clank_challenges: "All Clank Challenges Completed",
    Goal.option_pick_and_mix: "Pick and Mix Completed",
    Goal.option_all_titanium_bolts: "All Titanium Bolts Completed",
    Goal.option_defeat_all_bosses: "All Bosses Completed",
}

GOAL_NAMES = {
    Goal.option_defeat_otto: "Defeat Otto Destruct",
    Goal.option_all_skill_points: "All Skill Points",
    Goal.option_all_clank_challenges: "All Clank Challenges",
    Goal.option_all_titanium_bolts: "All Titanium Bolts",
    Goal.option_defeat_all_bosses: "Defeat All Bosses",
}

# Every boss but Otto. Mungo and the Dropship have no defeat flag, so the armour each drops stands in.
OTHER_BOSSES = (
    Rac5Locations.KALIDON_CHESTPLATE,
    Rac5Locations.CHALLAX_HELMET,
    Rac5CutsceneLocations.DAYNI_MOON_LUNA,
)


def selected_goals(goal: int, pick_and_mix_goals) -> tuple[int, ...]:
    """Every goal condition that must be completed: the chosen goal, or each Pick and Mix selection."""
    if goal != Goal.option_pick_and_mix:
        return (goal,)
    return tuple(sorted(PickAndMixGoals.goal_values[name] for name in pick_and_mix_goals))


def otto_lock_goals(goals, lock_otto) -> tuple[int, ...]:
    """The goals Otto waits on: with Lock Otto, every other selected goal; otherwise none.
    Defeat All Bosses stays in the result, standing for its bosses other than Otto."""
    if not lock_otto or not {Goal.option_defeat_otto, Goal.option_defeat_all_bosses} & set(goals):
        return ()
    return tuple(goal for goal in goals if goal != Goal.option_defeat_otto)


def otto_gated(options) -> tuple[int, ...]:
    return otto_lock_goals(
        selected_goals(options.goal.value, options.pick_and_mix_goals.value), options.lock_otto.value
    )


def validate_goals(world) -> None:
    options = world.options
    player_name = world.multiworld.get_player_name(world.player)
    if options.goal.value == Goal.option_pick_and_mix and not options.pick_and_mix_goals.value:
        options.pick_and_mix_goals.value = {"Defeat Otto"}
        logging.warning(
            f"{player_name}'s RAC Size Matters: {Goal.display_name} Pick and Mix has no "
            f"{PickAndMixGoals.display_name} selected; using Defeat Otto."
        )
    goals = selected_goals(options.goal.value, options.pick_and_mix_goals.value)
    if options.lock_otto.value and not otto_lock_goals(goals, True):
        options.lock_otto.value = False
        if options.goal.value != Goal.option_pick_and_mix:
            reason = (
                f"only applies when {Goal.display_name} is Defeat All Bosses or Pick and Mix; generating with "
                f"{Goal.display_name} {options.goal.current_option_name} and Otto unlocked."
            )
        else:
            reason = (
                f"needs Defeat All Bosses, or Defeat Otto and another goal, in {PickAndMixGoals.display_name}; "
                "generating with Otto unlocked."
            )
        logging.warning(f"{player_name}'s RAC Size Matters: {LockOtto.display_name} {reason}")
    if Goal.option_all_skill_points in goals and options.skill_points.value == SkillPoints.option_off:
        options.skill_points.value = SkillPoints.option_easy
        logging.warning(
            f"{player_name}'s RAC Size Matters: the All Skill Points goal needs {SkillPoints.display_name}; "
            "setting it to Easy."
        )
    if Goal.option_all_skill_points in goals and not required_skill_points(options):
        raise OptionError(
            f"{player_name}'s RAC Size Matters: the All Skill Points goal requires {SkillPoints.display_name} "
            "to be Easy or Hard."
        )
    if Goal.option_all_clank_challenges in goals and not required_clank_challenges(options):
        raise OptionError(
            f"{player_name}'s RAC Size Matters: the All Clank Challenges goal requires {ClankChallenges.display_name} "
            "to be on with at least one Clank Challenge Group selected."
        )


def other_bosses_rule() -> Rule:
    """Each boss but Otto, by its planet and its own rule: Luna's location is only in the seed with All Missions."""
    return And(*(CanReachRegion(ALL_LOCATIONS[name].region) & ALL_LOCATIONS[name].rule for name in OTHER_BOSSES))


def goal_condition(goal: int) -> tuple[str, Rule]:
    """(region, rule) for a single goal."""
    if goal == Goal.option_defeat_otto:
        return Rac5Planets.QUODRONA, VICTORY_RULE
    if goal == Goal.option_defeat_all_bosses:
        return Rac5Planets.QUODRONA, VICTORY_RULE & other_bosses_rule()
    if goal == Goal.option_all_skill_points:
        return MENU_REGION, CanReachAllSkillPoints()
    if goal == Goal.option_all_titanium_bolts:
        return MENU_REGION, CanReachAllTitaniumBolts()
    return MENU_REGION, CanReachAllClankChallenges()


def lock_condition(goal: int) -> Rule:
    """What a goal Otto waits on needs before the clone room's exit opens."""
    if goal == Goal.option_defeat_all_bosses:
        return other_bosses_rule()
    return goal_condition(goal)[1]


def create_victory(world, regions) -> None:
    goal = world.options.goal.value
    if goal == Goal.option_pick_and_mix:
        goals = selected_goals(goal, world.options.pick_and_mix_goals.value)
        conditions = [goal_condition(selected) for selected in goals]
        region = MENU_REGION
        rule = And(*(CanReachRegion(parent) & condition for parent, condition in conditions))
    else:
        region, rule = goal_condition(goal)
    regions[region].add_event(GOAL_EVENTS[goal], "Victory", rule, location_type=RACLocation, item_type=RACItem)
