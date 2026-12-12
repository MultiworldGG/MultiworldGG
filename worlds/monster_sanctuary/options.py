from dataclasses import dataclass

from Options import Choice, DeathLink, OptionGroup, PerGameCommonOptions, Range, Toggle, OptionSet

class Goal(Choice):
    """
    What will your goal be
    mad lord: defeat the Mad Lord at the top of the Abandoned Tower; the Key of Power is in the item pool
    mad lord and: defeat the Mad Lord; the Key of Power is given to you once you have defeated
        the number of champions set below
    all champions: defeat all 26 champions (the Mad Lord, Eternity's End and the secret
        Dark Catzerker do not count); the Key of Power is in the item pool
    """
    display_name = "Goal"
    option_mad_lord = 0
    option_mad_lord_and = 1
    option_all_champions = 2
    default = 0

class GoalChampionReq(Range):
    "How many Champions you require to beat if you Choose mad lord and"
    display_name = "Champions Required for goal"
    range_start = 1
    range_end = 26
    default = 10

class RandomizeStarter(Toggle):
    "Randomize your Spectral Familiar"
    display_name = "Randomize Familiar"

class RandomizeMonstersType(Choice):
    """
    How your monsters will be randomized per encounter
    off: no monsters are randomized
    dynamic: monsters are randomized apon entering the room and reloading changes it
    vanilla rando: done like how it was done in the vanilla game
    per slot: set per slot in each encounter 
    """
    display_name = "Type of Monster Randomization"
    option_off = 0
    option_dynamic = 1
    option_vanilla_rando = 2
    option_per_slot = 3
    default = 0

class RandomizeMonsterGrouping(Choice):
    """
    How will you randomize your monsters
    Region: randomize monsters from other monsters in the same area
    balanced: later game monsters will stay in the later game
    completely random: do i need to say anything
    Region and spectral: include spectrals in each pool
    balanced and early spectral: adds spectrals to the pool in the early game
    balanced and late spectral: adds spectrals to the pool in the late game
    completely random with spectrals: again need i say anything
    """
    display_name = "Monster Grouping"
    option_region = 0
    option_balanced = 1
    option_completely_random = 2
    option_region_and_spectral = 3
    option_balanced_and_early_spectral = 4
    option_balanced_and_late_spectral = 5
    option_completely_random_with_spectrals = 6
    default = 0

class SkillTreeRando(Toggle):
    "Have your monsters skill trees randomized"
    display_name = "Randomize Skill Trees"

class UnderworldChecks(Toggle):
    """Makes the Underworld's chests locations. When off, they keep their vanilla
    contents; the area can still be explored and its monsters still count."""
    display_name = "Include Underworld"
    default = False

class ForgottenChecks(Toggle):
    """Makes the Forgotten World's chests locations. When off, they keep their
    vanilla contents; the area can still be explored and its monsters still count."""
    display_name = "Include Forgotten World"
    default = False

class LoreRemoval(Toggle):
    """Story events count as already seen, so they no longer block exploration
    (for example the Goblin King before Horizon Beach, or Leonard before the
    Treasure Cave). Logic already assumes these paths are open, so turning this
    on is recommended (default on)."""
    display_name = "Remove Story"
    default = True

class ScoutHints(Toggle):
    "adds hints to the game"
    display_name = "Hints"

class AlwaysDropEgg(Toggle):
    "Makes monsters allways drop their eggs"
    display_name = "Always drops eggs"

#class Openworld(OptionSet):
    "Remove roadblocks from your game"

class AbilityLock(Choice):
    """
    Monsters can't use their explore ability (in the overworld) until an item
    unlocks it. The items are added to the item pool.

    Off: explore abilities are always available.
    Type: 16 items, one per monster type (e.g. Spectral Flame unlocks the
    spectral familiars).
    Ability: one item per explore ability (e.g. "Ability - Flying" unlocks
    flying for every monster that has it).
    Species: one item per species (evolutions that keep the ability share it).
    Progression: abilities are grouped by what they do and unlocked step by
    step (e.g. 1 Progressive Mobility = Flying, 3 = Improved Flying).
    Combo: like Progression with fewer chains; advanced abilities need items
    from several chains.
    """
    display_name = "Ability Lock"
    option_off = 0
    option_type = 1
    option_ability = 2
    option_species = 3
    option_progression = 4
    option_combo = 5
    default = 0


class RandomizeChampions(Choice):
    """
    Changes which monster you fight in each champion fight. The fight keeps its
    room, level, minions and champion passive; beating it counts for that
    room (Keeper rank, champion goals, story events).

    Off: vanilla champions.
    Shuffle: the champions swap rooms with each other.
    Any: any monster can be a champion (no monster twice).
    """
    display_name = "Randomize Champions"
    option_off = 0
    option_shuffle = 1
    option_any = 2
    default = 0


class DisabledPlugins(OptionSet):
    """
    Monster Sanctuary plugins (.mspl files in the msplugins folder next to the
    apworld) that this player does not use. Every installed plugin is on unless
    listed here. The game must have the same plugins installed.
    """
    display_name = "Disabled Plugins"
    valid_keys = frozenset()   # filled in with the installed plugins' ids


@dataclass
class MonsterSanctuaryOptions(PerGameCommonOptions):
    goal: Goal
    champreq: GoalChampionReq
    startran: RandomizeStarter
    monrantyp: RandomizeMonstersType
    monrangrp: RandomizeMonsterGrouping
    underche: UnderworldChecks
    forgeche: ForgottenChecks
    remlore: LoreRemoval
    scouhint: ScoutHints
    skillran: SkillTreeRando
    ability_lock: AbilityLock
    champran: RandomizeChampions
    eggdrop: AlwaysDropEgg
    death_link: DeathLink
    disabled_plugins: DisabledPlugins


option_groups = [
    OptionGroup("Goal",[
        Goal,
        GoalChampionReq,
    ]),
    OptionGroup("Monster Randomization",[
        RandomizeStarter,
        RandomizeMonstersType,
        RandomizeMonsterGrouping,
        SkillTreeRando,
        AbilityLock,
        RandomizeChampions,
    ]),
    OptionGroup("Locations",[
        UnderworldChecks,
        ForgottenChecks,
    ]),
    OptionGroup("QOL",[
        LoreRemoval,
        ScoutHints,
        AlwaysDropEgg,
        #Openworld,
    ])
]