from rule_builder.options import OptionFilter
from rule_builder.rules import Has, HasAll, True_

from ..constants import (
    Rac5CutsceneLocations,
    Rac5Gadgets,
    Rac5Infobots,
    Rac5ModVendorLocations,
    Rac5Planets,
    Rac5ShrinkRayGrindrail,
    Rac5SkillPoints,
    Rac5TBolts,
    Rac5TitanVendorLocations,
    Rac5VendorLocations,
    Rac5Weapons,
)
from ..options import AllCutscenes, AllMissions, ChallengeMode, Goal, Logic, ShrinkRayOptions, SkillPoints
from ..rules._helpers import HasChallengeMode, HasClankPack, OttoGate
from .model import Completion, LocationOptions, Rac5CompletionSources, Rac5Locations

_S = Rac5CompletionSources


_NORMAL = True_(options=[OptionFilter(Logic, (Logic.option_normal, Logic.option_glitched), "in")])

_QUODRONA_RULE = HasAll(Rac5Gadgets.SHRINK_RAY, Rac5Gadgets.HYPERSHOT) & (HasClankPack() | _NORMAL)
# Everything past the clone training room's exit (movie 3), which Lock Otto holds shut.
_AFTER_CLONE_EXIT = _QUODRONA_RULE & OttoGate()
VICTORY_RULE = Has(Rac5Infobots.QUODRONA) & _AFTER_CLONE_EXIT

LOCATIONS = (
    Rac5Locations(
        Rac5TBolts.QUODRONA_DUMMIES,
        Rac5Planets.QUODRONA,
        _QUODRONA_RULE,
        Completion(_S.BOLT_BITS, None, 68719476736),
        categories=frozenset(("titanium_bolt",)),
        native_planets=(10,),
        definition_order=19,
    ),
    Rac5Locations(
        Rac5CutsceneLocations.QUODRONA_GOAL,
        Rac5Planets.QUODRONA,
        _AFTER_CLONE_EXIT,
        Completion(_S.MISSIONS, 32814038, 320, 10),
        # Beating Otto ends this goal, so there it is only the victory event.
        options=LocationOptions(requirements=(OptionFilter(Goal, Goal.option_defeat_otto, "ne"),)),
        categories=frozenset(("boss",)),
        check_order=16,
        definition_order=41,
    ),
    Rac5Locations(
        Rac5SkillPoints.QUODRONA_ELITE,
        Rac5Planets.QUODRONA,
        _QUODRONA_RULE,
        Completion(_S.SKILL_BITS, None, 68719476736),
        options=LocationOptions(requirements=(OptionFilter(SkillPoints, (2,), "in"),)),
        categories=frozenset(("skill_point", "hard_skill_point")),
        native_planets=(10,),
        definition_order=64,
    ),
    Rac5Locations(
        Rac5SkillPoints.QUODRONA_STORM,
        Rac5Planets.QUODRONA,
        _QUODRONA_RULE,
        Completion(_S.SKILL_BITS, None, 137438953472),
        options=LocationOptions(requirements=(OptionFilter(SkillPoints, (2,), "in"),)),
        categories=frozenset(("skill_point", "hard_skill_point")),
        native_planets=(10,),
        definition_order=65,
    ),
    Rac5Locations(
        Rac5CutsceneLocations.QUODRONA_FIND,
        Rac5Planets.QUODRONA,
        _QUODRONA_RULE,
        Completion(_S.MISSIONS, 32814038, 4, 10),
        options=LocationOptions(requirements=(OptionFilter(AllMissions, (1,), "in"),)),
        categories=frozenset(("story_mission", "mission")),
        check_order=15,
        definition_order=80,
    ),
    Rac5Locations(
        Rac5CutsceneLocations.QUODRONA_CLONE,
        Rac5Planets.QUODRONA,
        _AFTER_CLONE_EXIT,
        Completion(_S.MISSIONS, 32814038, 8, 10),
        options=LocationOptions(requirements=(OptionFilter(AllCutscenes, (1,), "in"),)),
        categories=frozenset(("cutscene", "mission")),
        check_order=32,
        definition_order=91,
    ),
    Rac5Locations(
        Rac5CutsceneLocations.QUODRONA_CHASE,
        Rac5Planets.QUODRONA,
        _AFTER_CLONE_EXIT,
        Completion(_S.MISSIONS, 32814038, 16, 10),
        options=LocationOptions(requirements=(OptionFilter(AllCutscenes, (1,), "in"),)),
        categories=frozenset(("cutscene", "mission")),
        check_order=33,
        definition_order=92,
    ),
    Rac5Locations(
        Rac5CutsceneLocations.QUODRONA_MECHA,
        Rac5Planets.QUODRONA,
        _AFTER_CLONE_EXIT,
        Completion(_S.MISSIONS, 32814038, 32, 10),
        options=LocationOptions(requirements=(OptionFilter(AllCutscenes, (1,), "in"),)),
        categories=frozenset(("cutscene", "mission")),
        check_order=34,
        definition_order=93,
    ),
    Rac5Locations(
        Rac5CutsceneLocations.QUODRONA_ENTER,
        Rac5Planets.QUODRONA,
        True_(),
        Completion(_S.MISSIONS, 32814038, 1, 10),
        options=LocationOptions(requirements=(OptionFilter(AllCutscenes, (1,), "in"),)),
        categories=frozenset(("cutscene", "mission")),
        check_order=25,
        definition_order=102,
    ),
    Rac5Locations(
        Rac5VendorLocations.QUODRONA_LASER,
        Rac5Planets.QUODRONA,
        True_(),
        Completion(_S.EVENTS, Rac5VendorLocations.QUODRONA_LASER),
        options=LocationOptions(weapon=Rac5Weapons.LASER_TRACER),
        categories=frozenset(("weapon_vendor",)),
        weapon=Rac5Weapons.LASER_TRACER,
        definition_order=114,
    ),
    Rac5Locations(
        Rac5ModVendorLocations.QUODRONA_AGENTS_LAUNCHER,
        Rac5Planets.QUODRONA,
        True_(),
        Completion(_S.EVENTS, Rac5ModVendorLocations.QUODRONA_AGENTS_LAUNCHER),
        options=LocationOptions(weapon=Rac5Weapons.AGENTS_OF_DOOM),
        categories=frozenset(("weapon_mod_vendor",)),
        weapon=Rac5Weapons.AGENTS_OF_DOOM,
        mod_slot="mod_slot_two",
        definition_order=129,
    ),
    Rac5Locations(
        Rac5ModVendorLocations.QUODRONA_SCORCHER_SPITFIRE,
        Rac5Planets.QUODRONA,
        True_(),
        Completion(_S.EVENTS, Rac5ModVendorLocations.QUODRONA_SCORCHER_SPITFIRE),
        options=LocationOptions(weapon=Rac5Weapons.SCORCHER),
        categories=frozenset(("weapon_mod_vendor",)),
        weapon=Rac5Weapons.SCORCHER,
        mod_slot="mod_slot_two",
        definition_order=130,
    ),
    Rac5Locations(
        Rac5ModVendorLocations.QUODRONA_SNIPER_SPLIT,
        Rac5Planets.QUODRONA,
        True_(),
        Completion(_S.EVENTS, Rac5ModVendorLocations.QUODRONA_SNIPER_SPLIT),
        options=LocationOptions(weapon=Rac5Weapons.SNIPER_MINE),
        categories=frozenset(("weapon_mod_vendor",)),
        weapon=Rac5Weapons.SNIPER_MINE,
        mod_slot="mod_slot_one",
        definition_order=131,
    ),
    Rac5Locations(
        Rac5ModVendorLocations.QUODRONA_SHOCK_LOCK,
        Rac5Planets.QUODRONA,
        True_(),
        Completion(_S.EVENTS, Rac5ModVendorLocations.QUODRONA_SHOCK_LOCK),
        options=LocationOptions(weapon=Rac5Weapons.SHOCK_ROCKET),
        categories=frozenset(("weapon_mod_vendor",)),
        weapon=Rac5Weapons.SHOCK_ROCKET,
        mod_slot="mod_slot_three",
        definition_order=132,
    ),
    Rac5Locations(
        Rac5ModVendorLocations.QUODRONA_SHOCK_AFTER,
        Rac5Planets.QUODRONA,
        True_(),
        Completion(_S.EVENTS, Rac5ModVendorLocations.QUODRONA_SHOCK_AFTER),
        options=LocationOptions(weapon=Rac5Weapons.SHOCK_ROCKET),
        categories=frozenset(("weapon_mod_vendor",)),
        weapon=Rac5Weapons.SHOCK_ROCKET,
        mod_slot="mod_slot_one",
        definition_order=133,
    ),
    Rac5Locations(
        Rac5ModVendorLocations.QUODRONA_STATIC_MIRAGE,
        Rac5Planets.QUODRONA,
        HasChallengeMode(1),
        Completion(_S.EVENTS, Rac5ModVendorLocations.QUODRONA_STATIC_MIRAGE),
        options=LocationOptions(
            requirements=(OptionFilter(ChallengeMode, (1, 2), "in"),), weapon=Rac5Weapons.STATIC_BARRIER
        ),
        categories=frozenset(("weapon_mod_vendor", "challenge_mode_mod")),
        weapon=Rac5Weapons.STATIC_BARRIER,
        mod_slot="mod_slot_two",
        definition_order=141,
    ),
    Rac5Locations(
        Rac5ModVendorLocations.QUODRONA_LASER_RICOCHET,
        Rac5Planets.QUODRONA,
        HasChallengeMode(1),
        Completion(_S.EVENTS, Rac5ModVendorLocations.QUODRONA_LASER_RICOCHET),
        options=LocationOptions(
            requirements=(OptionFilter(ChallengeMode, (1, 2), "in"),), weapon=Rac5Weapons.LASER_TRACER
        ),
        categories=frozenset(("weapon_mod_vendor", "challenge_mode_mod")),
        weapon=Rac5Weapons.LASER_TRACER,
        mod_slot="mod_slot_two",
        definition_order=143,
    ),
    Rac5Locations(
        Rac5TitanVendorLocations.QUODRONA_LASER_TITAN,
        Rac5Planets.QUODRONA,
        HasChallengeMode(1),
        Completion(_S.EVENTS, Rac5TitanVendorLocations.QUODRONA_LASER_TITAN),
        options=LocationOptions(
            requirements=(OptionFilter(ChallengeMode, (1, 2), "in"),), weapon=Rac5Weapons.LASER_TRACER
        ),
        categories=frozenset(("weapon_titan_vendor",)),
        weapon=Rac5Weapons.LASER_TRACER,
        definition_order=155,
    ),
    Rac5Locations(
        Rac5ShrinkRayGrindrail.QUODRONA_ENTRANCE,
        Rac5Planets.QUODRONA,
        Has(Rac5Gadgets.SHRINK_RAY),
        Completion(_S.EVENTS, Rac5ShrinkRayGrindrail.QUODRONA_ENTRANCE),
        options=LocationOptions(requirements=(OptionFilter(ShrinkRayOptions, (1,), "in"),)),
        categories=frozenset(("shrink_ray_skip",)),
        definition_order=369,
    ),
    Rac5Locations(
        Rac5ShrinkRayGrindrail.QUODRONA_CLONE_TRAINING_ROOM,
        Rac5Planets.QUODRONA,
        _QUODRONA_RULE,
        Completion(_S.EVENTS, Rac5ShrinkRayGrindrail.QUODRONA_CLONE_TRAINING_ROOM),
        options=LocationOptions(requirements=(OptionFilter(ShrinkRayOptions, (1,), "in"),)),
        categories=frozenset(("shrink_ray_skip",)),
        definition_order=370,
    ),
)
