from Options import (
    DeathLink,
    StartInventoryPool,
    PerGameCommonOptions,
    Choice,
    DefaultOnToggle,
    Toggle,
    Range,
    OptionSet,
    ItemSet,
    OptionGroup,
)
from dataclasses import dataclass


class StartingWeapons(Choice):
    """Randomize what two weapons you start the game with.
    Vanilla: Start with the Lancer and Gravity Bomb.
    Balanced: Start with two random weapons that are relatively balanced.
    Non-Broken: Start with two random weapons besides RYNO II and Zodiac.
    Unrestricted: Start with any two non-upgraded weapons.
    """
    display_name = "Starting Weapons"
    option_vanilla = 0
    option_balanced = 1
    option_non_broken = 2
    option_unrestricted = 3
    default = 0


class RandomizeGadgetronVendor(Toggle):
    """Randomize what items appear at the Gadgetron vendor on Barlow."""
    display_name = "Randomize Gadgetron Vendor"


class RandomizeMegacorpVendor(Toggle):
    """ Randomize what items appear at the Megacorp vendor. New items will get added as you visit more planets.
    When enabled, you can switch between buying items and buying ammo by pressing up/down when in the vendor."""
    display_name = "Randomize Megacorp Vendor"


class ExcludeVeryExpensiveItems(DefaultOnToggle):
    """Exclude RYNO II and Zodiac from the randomization leaving them at their vanilla locations.
    This will only take effect if the corresponding vendors are randomized"""
    display_name = "Exclude Very Expensive Items"


class SkipWupashNebula(DefaultOnToggle):
    """Skips the Wupash Nebula ship section that appears when first traveling to Maktar Nebula."""
    display_name = "Skip Wupash Nebula"


class EnableBoltMultiplier(Toggle):
    """Enables the bolt multiplier feature without being in New Game+."""
    display_name = "Enable Bolt Multiplier"


class NoRevisitRewardChange(Toggle):
    """In the vanilla game, rewards given when killing enemies change when you come back to a previously visited planet
    (bolts & experience). Enabling this option removes this behavior, making the experience and bolts obtained more
    stable throughout the seed.
    """
    display_name = "Remove Revisit Rewards Change"


class NoKillRewardDegradation(Toggle):
    """In the vanilla game, rewards given by a specific enemy decrease each time you kill it (bolts & experience).
    Enabling this option removes this behavior, making the experience and bolts obtained more stable throughout
    the seed.
    """
    display_name = "Remove Kill Rewards Degradation"


class FreeChallengeSelection(Toggle):
    """Makes all hoverbike and spaceship challenges selectable right away, which means you don't have to win a
    challenge to access the next one."""
    display_name = "Free Challenge Selection"


class NanotechExperienceMultiplier(Range):
    """A multiplier applied to experience gained for Nanotech levels, in percent."""
    display_name = "Nanotech XP Multiplier"
    range_start = 20
    range_end = 600
    default = 100


class WeaponExperienceMultiplier(Range):
    """A multiplier applied to experience gained for weapon levels, in percent."""
    display_name = "Weapon XP Multiplier"
    range_start = 30
    range_end = 600
    default = 100


class ExtraSpaceshipChallengeLocations(Toggle):
    """In the vanilla game, only the first challenge and the race challenge completed perfectly give an item as a
    reward. If enabled, this option makes all spaceship challenges reward an item on first completion."""
    display_name = "Extra Spaceship Challenge Locations"


class ExtraArenaChallengeLocations(Toggle):
    """In the vanilla game, only the first challenge gives an item as a reward.
    If enabled, this option makes all arena challenges reward an item on first completion."""
    display_name = "Extra Arena Challenge Locations"


class ExtraHoverbikeRaceLocations(Toggle):
    """In the vanilla game, only the first race gives an item as a
    reward. If enabled, this option makes all hoverbike races reward an item on first completion."""
    display_name = "Extra Hoverbike Race Locations"


class ExtendWeaponProgression(Toggle):
    """If enabled, make all weapon tiers obtainable through weapon experience. This means LV2 (orange) weapons can
    upgrade into LV3 (yellow) weapons, which can then upgrade into LV4 (blue) weapons.
    This effectively makes all weapons that are usually restricted to NG+ available with enough grinding."""
    display_name = "Extended Weapon Progression"


class GlitchLogicDifficulty(Choice):
    """Determines the kind of logic that should taken into account when evaluating which locations are reachable.
    Various difficulty levels can be picked:
    - Beginner: Intended way of doing things, or things you can deduce from a casual playthrough
    - Medium: Obscure knowledge, out-of-the-box thinking, unintuitive usage of game mechanics but no glitch involved (e.g. tight heli-pack glide, tight hyperstrike wrench jumps, simple macaroni & sideflip movement tech etc...)
    - Hard: Simple to intermediate glitches allowed (e.g. most decoy glove clip-outs, most charge boots tech, most decoy proxies, pack switch, etc...)
    - Expert: All known glitches allowed (e.g. hardest clip-outs, complex movement chains where keeping momentum is required, etc...)"""
    display_name = "Glitch Logic Difficulty"
    option_beginner = 0
    option_medium = 1
    option_hard = 2
    option_expert = 3
    default = 0


class VictoryConditions(OptionSet):
    """Determines the objectives of the run.
    The list of objectives is as follows:
    - Defeat the Mutated Protopet
    - Get all Platinum Bolts
    - Get all Weapons
    - Get all Gadgets
    Note: if the list is empty, the objective will default to "Defeat the Mutated Protopet"."""
    display_name = "Victory Conditions"
    defeat_protopet = "Defeat the Mutated Protopet"
    get_all_platinum_bolts = "Get all Platinum Bolts"
    get_all_weapons = "Get all Weapons"
    get_all_gadgets = "Get all Gadgets"
    valid_keys = {
        defeat_protopet,
        get_all_platinum_bolts,
        get_all_weapons,
        get_all_gadgets,
    }
    default = { defeat_protopet }


class StartableCoords(ItemSet):
    """List of coordinates you can start with.
    You will get 3 out of those.
    Note: if the combination of this list and your starting inventory leads to fewer than 3 coordinates, the list will default to Oozla, Maktar Nebula, Endako, Feltzin System, Notak and Todano."""
    display_name = "Starting Coordinates Pool"
    valid_keys = {
        "Oozla Coordinates",
        "Maktar Nebula Coordinates",
        "Endako Coordinates",
        "Barlow Coordinates",
        "Feltzin System Coordinates",
        "Notak Coordinates",
        "Siberius Coordinates",
        "Tabora Coordinates",
        "Dobbo Coordinates",
        "Hrugis Cloud Coordinates",
        "Joba Coordinates",
        "Todano Coordinates",
        "Boldan Coordinates",
        "Aranos Prison Coordinates",
        "Gorn Coordinates",
        "Snivelak Coordinates",
        "Smolg Coordinates",
        "Damosel Coordinates",
        "Grelbin Coordinates",
    }
    default = { "Oozla Coordinates", "Maktar Nebula Coordinates", "Endako Coordinates", "Feltzin System Coordinates", "Notak Coordinates", "Todano Coordinates" }


@dataclass
class Rac2Options(PerGameCommonOptions):
    start_inventory_from_pool: StartInventoryPool
    death_link: DeathLink
    starting_weapons: StartingWeapons
    randomize_megacorp_vendor: RandomizeMegacorpVendor
    randomize_gadgetron_vendor: RandomizeGadgetronVendor
    exclude_very_expensive_items: ExcludeVeryExpensiveItems
    skip_wupash_nebula: SkipWupashNebula
    enable_bolt_multiplier: EnableBoltMultiplier
    no_revisit_reward_change: NoRevisitRewardChange
    no_kill_reward_degradation: NoKillRewardDegradation
    free_challenge_selection: FreeChallengeSelection
    nanotech_xp_multiplier: NanotechExperienceMultiplier
    weapon_xp_multiplier: WeaponExperienceMultiplier
    extra_spaceship_challenge_locations: ExtraSpaceshipChallengeLocations
    extra_arena_challenge_locations: ExtraArenaChallengeLocations
    extra_hoverbike_race_locations: ExtraHoverbikeRaceLocations
    extend_weapon_progression: ExtendWeaponProgression
    glitch_logic_difficulty: GlitchLogicDifficulty
    victory_conditions: VictoryConditions
    startable_coords: StartableCoords

rac2_option_groups = [
    OptionGroup("RAC2 Game Options",[
        StartableCoords,
        VictoryConditions,
        GlitchLogicDifficulty,
        FreeChallengeSelection,
        SkipWupashNebula
    ]),
    OptionGroup("RAC2 Item Options", [
        StartingWeapons,
        ExtendWeaponProgression
    ]),
    OptionGroup("RAC2 Location Options", [
        ExtraSpaceshipChallengeLocations,
        ExtraArenaChallengeLocations,
        ExtraHoverbikeRaceLocations
    ]),
    OptionGroup("RAC2 Vendor Options", [
        RandomizeMegacorpVendor,
        RandomizeGadgetronVendor,
        ExcludeVeryExpensiveItems
    ]),
    OptionGroup("RAC2 Helper Options",[
        EnableBoltMultiplier,
        NanotechExperienceMultiplier,
        WeaponExperienceMultiplier,
        NoRevisitRewardChange,
        NoKillRewardDegradation
    ])
]