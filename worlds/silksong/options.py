from __future__ import annotations

from dataclasses import dataclass

from Options import (
    ItemsAccessibility as SilksongAccessibility,
    Choice,
    FreeText,
    OptionGroup,
    OptionDict,
    PerGameCommonOptions,
    ProgressionBalancing,
    Range,
    StartInventoryPool,
    Toggle,
    Visibility,
)

from .minor_families import (
    MINOR_FAMILY_KEYS,
    MINOR_FAMILY_OPTION_BY_KEY,
)


class GameMode(Choice):
    """
    Choose Classic or Steel Soul. Steel Soul changes some checks and ends the save on death.
    """

    display_name = "Game Mode"
    option_classic = 0
    option_steel_soul = 1
    default = option_classic


class GlobalRandomization(Choice, Toggle):
    """
    Keep a category vanilla or mix it into the global pool.
    """

    alias_vanilla = 0
    alias_off = 0
    alias_anywhere = 1
    default = Toggle.option_true


class SkillRandomization(GlobalRandomization):
    """
    Randomizes the 8 traversal skills in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Skill Randomization"


class ToolRandomization(GlobalRandomization):
    """
    Randomizes tools other than Compass in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Tool Randomization"


class QuillRandomization(GlobalRandomization):
    """
    Keep Quill at Shakra's shop or mix it into the global item pool.

    Independent of Skill Randomization. Start Fully Mapped removes the need for Quill.
    """

    display_name = "Quill Randomization"


class CompassRandomization(GlobalRandomization):
    """
    Keep Compass at Shakra's shop or mix it into the global item pool.

    Independent of Tool Randomization. Automatic Compass supplies the position marker without the tool.
    """

    display_name = "Compass Randomization"


class SilkSkillRandomization(GlobalRandomization):
    """
    Randomizes the 6 Silk Skills in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Silk Skill Randomization"


class SilkSoarBegone(Toggle):
    """
    Removes Silk Soar from runs without Act 3 areas. When Act 3 areas are included,
    Silk Soar stays at its vanilla shrine, even with skill randomization enabled.
    """

    display_name = "Silk Soar Begone"


class CrestRandomization(GlobalRandomization):
    """
    Randomizes the eight Crests, including Seafarer.
    Seafarer replaces one filler item, or two if it is your starting Crest so its upgrade is also included.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Crest Randomization"


class EvaRandomization(GlobalRandomization):
    """
    Randomizes Eva's two Hunter evolutions, two Vesticrests and Sylphsong.

    false: Eva gives her normal rewards
    true: mixes her rewards into the global item pool
    """

    display_name = "Eva Reward Randomization"
    default = GlobalRandomization.option_false


class SoulRandomization(GlobalRandomization):
    """
    Randomizes Maiden Soul, Hermit Soul and Seeker Soul for Act 2, Cursed and Act 3 goals.
    """

    display_name = "Act 2 Soul Randomization"
    default = GlobalRandomization.option_false


class OldHeartRandomization(GlobalRandomization):
    """
    Randomizes Pollen Heart, Hunter's Heart, Encrusted Heart and Conjoined Heart for the Act 3 goal.
    """

    display_name = "Old Heart Randomization"
    default = GlobalRandomization.option_false


class MementoRandomization(GlobalRandomization):
    """
    Randomizes Mementos available for your goal. 
    Hunter's Memento stays vanilla. Hearts follow Old Heart Randomization.
    """

    display_name = "Memento Randomization"
    default = GlobalRandomization.option_false


class MateriumRandomization(GlobalRandomization):
    """Randomizes Materium, Flintstone, Magnetite and Voltridian."""

    display_name = "Materium Randomization"
    default = GlobalRandomization.option_false


class QuestCollectibleRandomization(GlobalRandomization):
    """Randomizes Grass Doll, Horn Fragment, Crown Fragment and Broodmother's Eye."""

    display_name = "Quest Collectible Randomization"
    default = GlobalRandomization.option_false


class CogheartPieceRandomization(GlobalRandomization):
    """Randomizes the three Cogheart Pieces needed to activate Second Sentinel."""

    display_name = "Cogheart Pieces Randomization"
    default = GlobalRandomization.option_false


class BellhomeRandomization(GlobalRandomization):
    """Randomizes Desk, Gleamlights, Bell Lacquer, Personal Spa, Gramophone and Crawbell."""

    display_name = "Bellhome Item Randomization"
    default = GlobalRandomization.option_false


class FarsightRandomization(GlobalRandomization):
    """Randomizes Farsight for Act 3 goals."""

    display_name = "Farsight Randomization"
    default = GlobalRandomization.option_false


class EverbloomRandomization(GlobalRandomization):
    """
    Randomizes Everbloom for Act 3 goals. 
    The final Abyss route still requires the three-heart ritual and Red Memory to be completed.
    """

    display_name = "Everbloom Randomization"
    default = GlobalRandomization.option_false


class TwistedBudRandomization(GlobalRandomization):
    """
    Randomizes Twisted Bud.
    """

    display_name = "Twisted Bud Randomization"
    default = GlobalRandomization.option_false


class FleaRandomization(GlobalRandomization):
    """
    Randomizes the 30 Fleas in the game, including Kratt, Vog and the Huge Flea.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Flea Randomization"


class CrestSlotRandomization(GlobalRandomization):
    """
    Randomizes the 20 Crest Slots in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool

    If needed, filler rewards become extra Memory Lockets so every randomized
    slot has enough Lockets available. Native pickups stay unchanged.
    """

    display_name = "Crest Slot Randomization"


class MaskShardRandomization(GlobalRandomization):
    """
    Randomizes the 20 Mask Shards in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Mask Shard Randomization"


class SpoolFragmentRandomization(GlobalRandomization):
    """
    Randomizes the 18 Spool Fragments in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Spool Fragment Randomization"


class SilkHeartRandomization(GlobalRandomization):
    """
    Randomizes the 3 Silk Hearts in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Silk Heart Randomization"


class SilkHeartLogic(Toggle):
    """
    Places logical routes for abilities that require silk behind the
    acquisition of at least one Silk Heart or an equippable Weavelight.
    These include Needolin, Clawline and Silk Soar.

    Weavenest doors are exempt when Entrance Randomization and Enemy Souls
    are off. Murglin keeps its own silk requirements.

    Turning this option off may cause more frequent soft locks as you
    may get stuck in a location where you can't get more silk.
    """

    display_name = "Silk Heart Logic"
    default = 1


class BellwayRandomization(GlobalRandomization):
    """
    Randomizes the 10 Bellways in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Bellway Randomization"


class VentricaRandomization(GlobalRandomization):
    """
    Randomizes the 6 Ventricas in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Ventrica Randomization"


class MapRandomization(GlobalRandomization):
    """
    Randomizes the 28 Maps in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Map Randomization"


class MelodyRandomization(GlobalRandomization):
    """
    Randomizes the 5 Melodies in the game: 
    the three required to finish Act 2, 
    Beastling Call and Elegy of the Deep.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Melody Randomization"


class PinRandomization(GlobalRandomization):
    """
    Randomizes the 4 map-pin types in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Pin Randomization"


class RelicRandomization(GlobalRandomization):
    """
    Randomizes the 21 Relics in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Relic Randomization"


class CraftingKitRandomization(GlobalRandomization):
    """
    Randomizes the 4 Crafting Kits in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Crafting Kit Randomization"


class ToolPouchRandomization(GlobalRandomization):
    """
    Randomizes the 4 Tool Pouch upgrades in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Tool Pouch Randomization"


class LoreTabletRandomization(GlobalRandomization):
    """
    Randomizes the 42 Lore Tablets in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Lore Tablet Randomization"
    default = GlobalRandomization.option_false


class RepeatedCollectibleRandomization(GlobalRandomization):
    """
    Randomize a repeated consumable family globally or leave it vanilla.
    """

    default = GlobalRandomization.option_false


class MemoryLocketRandomization(RepeatedCollectibleRandomization):
    """
    Randomizes the 20 Memory Lockets in the game.

    If Crest Slots are randomized, using a Memory Locket will not unlock the
    slot for use, but whatever took its place in that slot remains its AP check.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Memory Locket Randomization"


class CraftmetalRandomization(RepeatedCollectibleRandomization):
    """
    Randomizes the 8 Craftmetals in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Craftmetal Randomization"


class MossberryRandomization(RepeatedCollectibleRandomization):
    """
    Randomizes the 7 Mossberries in the game. 

    Three are required for the Moss Druid's quest, 
    while giving her the remaining four earns another check.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Mossberry Randomization"


class PollipHeartRandomization(RepeatedCollectibleRandomization):
    """
    Randomizes the 6 finite Pollip Hearts in the game. 

    They are required for Greyroot's quest in Shellwood.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Pollip Heart Randomization"
    default = GlobalRandomization.option_false


class SilkeaterRandomization(RepeatedCollectibleRandomization):
    """
    Randomizes the 9 Silkeaters in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Silkeater Randomization"


class MajorKeyRandomization(GlobalRandomization):
    """
    Randomizes Key of Indolent, Key of Heretic, Key of Apostate, White Key,
    Surgeon's Key, Architect's Key and Craw Summons.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Major Key Randomization"
    default = GlobalRandomization.option_false


class DivingBellKeyRandomization(Toggle):
    """
    Adds a Diving Bell Key to the item pool. Repairing the Diving Bell requires
    this key as well as accepting the shaman's The Dark Below quest.
    """

    display_name = "Diving Bell Key Randomization"


class MinorFamilyRandomization(RepeatedCollectibleRandomization):
    """
    Choose how this minor pickup family participates in the seed.
    """


class MinorCacheRandomization(GlobalRandomization):
    """
    Choose how a cache family with varied amounts joins the seed.
    """

    default = GlobalRandomization.option_false


class FrayedRosaryStringRandomization(MinorFamilyRandomization):
    """
    Randomizes the 19 Frayed Rosary Strings in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Frayed Rosary String Randomization"


class RosaryStringRandomization(MinorFamilyRandomization):
    """
    Randomizes the 3 Rosary Strings in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Rosary String Randomization"


class RosaryNecklaceRandomization(MinorFamilyRandomization):
    """
    Randomizes Rosary Necklaces, including wish rewards.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Rosary Necklace Randomization"


class HeavyRosaryNecklaceRandomization(MinorFamilyRandomization):
    """
    Randomizes Heavy Rosary Necklaces, including wish rewards and Loddie's second pin challenge.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Heavy Rosary Necklace Randomization"


class PaleRosaryNecklaceRandomization(MinorFamilyRandomization):
    """
    Randomizes the 2 Pale Rosary Necklaces in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Pale Rosary Necklace Randomization"


class ShardBundleRandomization(MinorFamilyRandomization):
    """
    Randomizes the 12 Shard Bundles in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Shard Bundle Randomization"


class BeastShardRandomization(MinorFamilyRandomization):
    """
    Randomizes the 7 Beast Shard upgrades in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Beast Shard Randomization"


class PristineCoreRandomization(MinorFamilyRandomization):
    """
    Randomizes the 2 Pristine Cores in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Pristine Core Randomization"


class RosaryCacheRandomization(MinorCacheRandomization):
    """
    Randomizes the 206 Rosary Caches in the game.

    Includes hanging Rosaries, grave markers and other one-time Rosary stashes.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Rosary Cache Randomization"


class ShellShardCacheRandomization(MinorCacheRandomization):
    """
    Randomizes the 154 Shell Shard Caches in the game.

    These are the Shards found in fossils that must be hit several times.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Shell Shard Cache Randomization"


class JournalRandomization(GlobalRandomization):
    """
    Randomizes the Hunter's Journal and adds checks for the selected kills.
    These checks add filler to the item pool. Journal entries and notes are
    earned by fighting enemies yourself.

    false: keeps the usual journal
    true: adds journal checks to the multiworld
    """

    display_name = "Journal Randomization"
    default = GlobalRandomization.option_false


class FishSanity(Toggle):
    """Adds a check for the first catch of each fish. You keep the fish.

    Not available until fishing routes have been mapped.
    """

    display_name = "Fish-sanity"
    visibility = Visibility.none
    default = 0


class JournalScope(Choice):
    """Which creatures to include when Journal Randomization is enabled."""

    display_name = "Journal Scope"
    option_bosses = 0
    option_enemies = 1
    option_both = 2
    default = 0


class JournalChecks(Choice):
    """
    First kills adds a check for defeating a creature for the first time.
    Completions adds a check for reaching its full journal kill count.
    Both adds separate checks for these milestones.

    Creatures that need only one kill have one check in every mode.
    """

    display_name = "Journal Checks"
    option_first_kills = 0
    option_completions = 1
    option_both = 2
    default = 2


class BossSanity(GlobalRandomization):
    """
    Adds boss checks and replaces their filler with boss credit items.
    Receiving a credit grants that boss's story unlocks.
    Items dropped by bosses follow their own randomization settings.

    Fight difficulty and arena exits stay with the boss you face.
    Act transitions still require their original fights.

    false: keeps the usual boss progression without extra checks
    true: boss credits can appear anywhere in the multiworld
    """

    display_name = "Boss Credit Randomization"
    default = GlobalRandomization.option_false


class BossSouls(Toggle):
    """
    Randomize Boss Souls into the item pool.
    Bosses do not spawn and their respective arenas are not available until their "soul" has been collected. Bosses that have a gauntlet attached to them are the sole requirement for the gauntlet's spawn.
    Example: Groal's Soul makes his boss fight available and the Bilehaven gauntlet available as well.
    """

    display_name = "Boss Souls (Beta)"
    visibility = Visibility.none
    default = 0


class EnemySouls(Toggle):
    """
    Randomize Enemy Souls into the item pool.
    Enemies do not spawn and their respective gauntlets are not available until their "soul" has been collected. Bosses and boss gauntlets are affected by the boss souls option. Souls replace filler items. Enable Journal Randomization to add more filler slots.
    """
    display_name = "Enemy Souls (Beta)"
    visibility = Visibility.none
    default = 0


class NpcSouls(Toggle):
    """
    Randomize NPC Souls into the item pool.
    NPCs do not spawn until their respective soul has been collected.
    """

    display_name = "NPC Souls (Beta)"
    visibility = Visibility.none
    default = 0


class BellShrineSanity(GlobalRandomization):
    """
    Randomizes the 5 Judge Bell Shrines.
    """

    display_name = "Bell Shrine Randomization"
    default = GlobalRandomization.option_false


class QuestSanity(GlobalRandomization):
    """
    Adds completion checks for wishes without a separately randomized item reward.
    Items earned from bosses and wishes follow their own randomization settings.
    
    false: no additional wish completion checks
    true: fills wish completion checks from the global item pool
    """

    display_name = "Wish Completion Checks"
    default = GlobalRandomization.option_false


class ShuffleWishOffers(Toggle):
    """
    EXPERIMENTAL FEATURE, should be fine but please don't bring to syncs

    Shuffles supported wishes between boards and NPCs independently of Wish Completion Checks.
    Each wish keeps its tasks and story effects. Linked NPC follow-ups stay with
    their original NPCs.
    """

    display_name = "Shuffle Wish Offers"


class WishPlando(OptionDict):
    """
    Fix which wish an offer gives. Requires Shuffle Wish Offers.
    Use wish names, with the original offer on the left and the wanted wish on the right.
    Example: {"Wish: Berry Picking": "Wish: Final Audience"}
    The remaining offers are shuffled. Assignments that block progression are rejected.
    """

    display_name = "Wish Offer Plando"
    visibility = Visibility.none
    default = {}


CATEGORY_OPTION_BY_LOCATION_CATEGORY: dict[str, str] = {
    "Skill": "skill_randomization",
    "Quill": "quill_randomization",
    "Compass": "compass_randomization",
    "Tool": "tool_randomization",
    "Spell": "silk_skill_randomization",
    "Crest": "crest_randomization",
    "Eva": "eva_randomization",
    "Soul": "soul_randomization",
    "OldHeart": "old_heart_randomization",
    "Everbloom": "everbloom_randomization",
    "Memento": "memento_randomization",
    "Materium": "materium_randomization",
    "Farsight": "farsight_randomization",
    "Bellhome": "bellhome_randomization",
    "Cogheart": "cogheart_piece_randomization",
    "QuestCollectible": "quest_collectible_randomization",
    "TwistedBud": "twisted_bud_randomization",
    "Flea": "flea_randomization",
    "CrestSlot": "crest_slot_randomization",
    "MaskShard": "mask_shard_randomization",
    "SpoolFragment": "spool_fragment_randomization",
    "SilkHeart": "silk_heart_randomization",
    "Bellway": "bellway_randomization",
    "Ventrica": "ventrica_randomization",
    "Map": "map_randomization",
    "NeedleUpgrade": "needle_upgrade_randomization",
    "PaleOil": "pale_oil_randomization",
    "Melody": "melody_randomization",
    "Pin": "pin_randomization",
    "Relic": "relic_randomization",
    "Upgrade": "crafting_kit_randomization",
    "MemoryLocket": "memory_locket_randomization",
    "Craftmetal": "craftmetal_randomization",
    "Mossberry": "mossberry_randomization",
    "PollipHeart": "pollip_heart_randomization",
    "Silkeater": "silkeater_randomization",
    "MajorKey": "major_key_randomization",
    "ToolPouch": "tool_pouch_randomization",
    "LoreTablet": "lore_tablet_randomization",
    "Boss": "boss_sanity",
    "Journal": "journal_randomization",
    "BellShrine": "bell_shrine_sanity",
    "Quest": "wish_sanity",
}

CATEGORY_MODE_KEY_BY_VALUE: dict[int, str] = {
    GlobalRandomization.option_false: "vanilla",
    GlobalRandomization.option_true: "anywhere",
}


def get_category_mode_value(options, category: str) -> int:
    if category == "Key":
        return GlobalRandomization.option_true
    option_name = CATEGORY_OPTION_BY_LOCATION_CATEGORY[category]
    option = getattr(options, option_name)
    value = int(option.value)
    return value


def get_category_mode_key(options, category: str) -> str:
    value = get_category_mode_value(options, category)
    try:
        return CATEGORY_MODE_KEY_BY_VALUE[value]
    except KeyError as exc:
        raise ValueError(
            f"Unknown {category} randomization mode value: {value!r}"
        ) from exc


def get_minor_family_mode_key(options, family_key: str) -> str:
    try:
        option_name = MINOR_FAMILY_OPTION_BY_KEY[family_key]
    except KeyError as exc:
        raise ValueError(
            f"Unknown minor pickup family: {family_key!r}"
        ) from exc

    option = getattr(options, option_name)
    key = CATEGORY_MODE_KEY_BY_VALUE.get(int(option.value))
    if key not in {"vanilla", "anywhere"}:
        raise ValueError(
            f"Unknown {option_name} mode: {key!r}"
        )
    return key


def get_minor_family_modes(options) -> dict[str, str]:
    return {
        family_key: get_minor_family_mode_key(options, family_key)
        for family_key in MINOR_FAMILY_KEYS
    }


def get_aggregate_minor_mode_key(options) -> str:
    modes = tuple(get_minor_family_modes(options).values())
    return "anywhere" if "anywhere" in modes else "vanilla"


class Goal(Choice):
    """
    Act 1-3 require beating the chosen act, Cursed Ending is self
    explanatory, Flea Hunt is getting the set amount of fleas and Spelling Bee
    is getting every unique letter in the chosen phrase with Alphabet Rando on.
    """

    display_name = "Goal"
    option_act_1 = 3
    option_act_2 = 0
    option_act_3 = 1
    option_flea_hunt = 2
    option_cursed_ending = 4
    option_spelling_bee = 5
    default = option_act_3


class SpellingBeePhrase(FreeText):
    """
    The word or phrase used by the Spelling Bee goal.

    A-Z letters, spaces, apostrophes, commas, periods, question marks and exclamation marks
    are supported. At least one letter is required. Other characters change the goal to
    Act 2 and do not automatically enable Alphabet Mode.
    """

    display_name = "Spelling Bee Phrase"
    default = "Hornet"


class FleaHuntCount(Range):
    """
    Number of distinct AP Fleas received for Flea Hunt victory.
    """

    display_name = "Flea Hunt Count"
    range_start = 1
    range_end = 30
    default = 30


class StartingLocation(Choice):
    """
    Choose your starting location and F4 destination. Alternate starts have a checkpoint immediately.
    Bone Bottom's F4 warp unlocks after visiting.

    Songclave requires an Act 2 or later goal and is excluded from Random for Act 1.
    Randomized Ledge Grab replaces Vanilla with Bone Bottom.
    """

    display_name = "Starting Location"
    option_vanilla = 0
    option_bone_bottom = 1
    option_bellhart = 2
    option_songclave = 4
    option_wormways = 6
    option_pilgrims_rest = 7
    option_deep_docks = 8
    option_shellwood = 9
    option_blasted_steps = 10
    default = option_vanilla
    was_random = False

    @classmethod
    def from_text(cls, text: str):
        option = super().from_text(text)
        option.was_random = text.lower() == "random"
        return option


class StartingCrest(Choice):
    """
    Choose Hornet's starting Crest when Crests are randomized.

    random selects one of the eight Crests, including Seafarer.
    Starting with Seafarer also adds its upgrade to the item pool.
    """

    display_name = "Starting Crest"
    option_hunter = 0
    option_wanderer = 1
    option_reaper = 2
    option_beast = 3
    option_architect = 4
    option_witch = 5
    option_shaman = 6
    option_seafarer = 7
    default = "random"


class ForceNaked(Toggle):
    """
    Start cloakless without a Crest until you find one. Overrides Starting Crest.
    Experimental. Requires Crest Randomization set to anywhere.
    """

    display_name = "Force Naked"
    visibility = Visibility.none
    default = 0


class EarlySprint(Toggle):
    """
    Place sprint early when Skills are randomized.
    With Split Dash And Sprint enabled, only the first Progressive Swift Step is placed early.
    Otherwise, the early Swift Step also grants dash.
    """

    display_name = "Early Sprint"
    default = 1


class SplitDashAndSprint(Toggle):
    """
    With Skills set to anywhere, the first Progressive Swift Step grants sprint
    and the second grants dash. With Directional Swift Step enabled, three
    Progressive Swift Steps grant sprint, one dash direction chosen by the seed
    then the other dash direction.
    """

    display_name = "Split Dash And Sprint"
    default = 0


class LedgegrabAbilityRando(Toggle):
    """
    Randomizes Hornet's ability to grab ledges.
    """

    display_name = "Ledge Grab Rando"
    default = 0


class SwimAbilityRando(Toggle):
    """
    Randomizes Hornet's ability to swim.
    """

    display_name = "Swim Rando"
    default = 0


class BindRandomization(Choice):
    """Randomizes Bind for healing, heal stalls and interactions that require it.
    Shared adds one Bind item for every crest. Per Crest adds a Bind item for each crest.
    """

    display_name = "Bind Randomization"
    option_vanilla = 0
    option_shared = 1
    option_per_crest = 2
    default = 0


class DirectionalLedgeGrab(Toggle):
    """Split Ledge Grab into Left and Right items. Automatically enables Ledge Grab Rando."""
    display_name = "Directional Ledge Grab Rando"
    default = 0


class DirectionalClingGrip(Toggle):
    """Split Cling Grip into Left and Right wall-clinging items with Skills set to anywhere."""
    display_name = "Directional Cling Grip"
    default = 0


class DirectionalSwiftStep(Toggle):
    """
    Split Swift Step into Left and Right items with Skills set to anywhere.
    Each item grants dash and sprint only in its direction. With Split Dash And Sprint enabled,
    three Progressive Swift Steps grant sprint in both directions first,
    then one dash direction chosen by the seed, then the other direction.
    """
    display_name = "Directional Swift Step"
    default = 0


class DirectionalClawline(Toggle):
    """
    Split Clawline into Left and Right items with Skills set to anywhere.
    """
    display_name = "Directional Clawline"
    default = 0


class NeedleUpgradeRandomization(GlobalRandomization):
    """
    Randomizes Plinney's four Needle upgrades.

    false: leaves them at Plinney
    true: mixes them into the global item pool
    """

    display_name = "Needle Upgrade Randomization"
    default = GlobalRandomization.option_false


class PaleOilRandomization(GlobalRandomization):
    """
    Randomizes the three Pale Oils in the game.

    false: leaves them where they normally are
    true: mixes them into the global item pool
    """

    display_name = "Pale Oil Randomization"
    default = GlobalRandomization.option_false


class AlphabetMode(Toggle):
    """
    Add Letter A through Letter Z to the item pool and hide unowned letters in game text.

    Text filtering only runs while the game language is English.
    This needs at least 26 randomized filler rewards.
    """

    display_name = "Alphabet Mode"
    default = 0


class TrailsEndRequirement(Choice):
    """
    Choose whether Trail's End uses 14 Shakra map-stock purchases or received maps.
    """

    display_name = "Trail's End Requirement"
    option_shakra_stock = 0
    option_owned_maps = 1
    default = option_shakra_stock


class IndividualRelicTurnIns(Toggle):
    """
    Make Scrounge's 15 relic and Cardinius's 6 cylinder deposits 
    individual AP checks instead of paying Rosaries.
    """

    display_name = "Individual Relic Turn-ins"
    default = 0


class ProficientCombat(Choice):
    """
    Choose the preferred combat requirements settings.

    Off: use the normal combat requirements.
    Goated: lower Needle, DPS and Crafting Kit requirements by one tier and Mask Shard requirements by four fragments.
    Hell: bypass combat requirements including combat movement.
    """

    display_name = "Proficient Combat"
    option_off = 0
    option_goated = 1
    option_hell = 2
    default = option_off


class PlatformingCapability(Choice):
    """
    Normal uses ordinary platforming routes. Proficient Movement allows
    precise inputs and advanced uses of movement abilities.
    Elite Ball Knowledge also includes routes marked for that setting.
    """

    display_name = "Platforming Capability"
    option_normal = 0
    option_proficient_movement = 1
    option_elite_ball_knowledge = 2
    default = option_normal


class FleaBrewJumpLogic(Toggle):
    """
    Use Flea Brew's movement speed boost to make longer jumps.

    Its speed boost for the Weavenest Cindril secret room remains in logic
    with this option disabled.

    Requires Flea Brew and a crest with a usable red tool slot.
    """

    display_name = "Flea Brew Jump Logic"
    default = 0


class TechniqueDifficulty(Choice):
    option_none = 0
    option_easy = 1
    option_moderate = 2
    option_difficult = 3
    option_cbt = 4
    default = option_none

    @classmethod
    def get_option_name(cls, value):
        return 'CBT' if value == cls.option_cbt else super().get_option_name(value)


class SmartToolUsageLogic(TechniqueDifficulty):
    """
    Use tools to hit enemies, switches and other objects from tricky positions.
    Requires the tool and a crest with room to equip it.

    None disables these routes. Higher settings also allow easier uses.
    """

    display_name = "Smart Tool Usage Logic"


class SmartSkillUsageLogic(TechniqueDifficulty):
    """
    Use Silk Skills to hit enemies, switches and other objects from tricky positions.
    Requires the skill and a crest that can equip it.

    None disables these routes. Higher settings also allow easier uses.
    """

    display_name = "Smart Skill Usage Logic"


class SilkSkillStallLogic(TechniqueDifficulty):
    """
    Use Silkspear, Thread Storm, Cross Stitch, Rune Rage or Pale Nails
    to stall in midair. Requires an equippable skill and enough silk.

    None disables these techniques. Higher settings also allow easier stalls.
    """

    display_name = "Silk Skill Stall Logic"


class SilkSoarCancelLogic(TechniqueDifficulty):
    """
    Cancel Silk Soar early to adjust your movement.

    None disables these routes. Higher settings also allow easier cancels.
    """

    display_name = "Silk Soar Cancel Logic"


class ShamanScuttleSlideLogic(TechniqueDifficulty):
    """
    Use Shaman Scuttle Slides to cross gaps.
    Requires Shaman, Scuttlebrace, Yellow Vesticrest and full Swift Step.

    None disables this technique. Higher settings also allow easier slides.
    """

    display_name = "Shaman Scuttle Slide Logic"


class VoltvesselWaterPogo(TechniqueDifficulty):
    """
    Pogo on water electrified by Voltvessels to gain height or cross gaps.
    Requires Voltvessels and the crest specified by the route.

    None disables these routes. Higher settings also allow easier pogos.
    """

    display_name = "Voltvessel Water Pogo"


class DamageBoostLogic(TechniqueDifficulty):
    """
    Take a hit to cross an obstacle using knockback or invulnerability.
    None disables these routes. Higher settings also allow easier boosts.
    """
    display_name = "Damage Boost Logic"


class SharpdartLogic(Toggle):
    """
    Use Sharpdart to cross gaps and extend jumps.

    When disabled, traversal never requires Sharpdart.
    """

    display_name = "Sharpdart Logic"
    default = 0


class ScuttlebraceLogic(TechniqueDifficulty):
    """
    Use Scuttlebrace dodges to extend jumps and reach ledges.

    None disables this technique. Higher settings also allow easier uses.
    """

    display_name = "Scuttlebrace Logic"


class HealStallLogic(TechniqueDifficulty):
    """
    Start binding in midair to briefly delay your fall and extend a jump.

    None disables this technique. Higher settings also allow easier uses.
    """

    display_name = "Heal Stall Logic"


class HazardRespawnLogic(TechniqueDifficulty):
    """
    Deliberately touch a hazard to return to a useful respawn point,
    allowing shortcuts across gaps or obstacles.

    None disables this technique. Higher settings also allow easier uses.
    """

    display_name = "Hazard Respawn Logic"


class RedToolStallLogic(TechniqueDifficulty):
    """
    Use Flea Brew, Flintslate, Plasmium Phial, Voltvessels, Delver's Drill
    or Silkshot (Original) in midair to delay your fall and extend a jump.

    None disables these techniques. Higher settings also allow easier uses.
    """

    display_name = "Red Tool Stall Logic"


class DrillCrystalPogoLogic(TechniqueDifficulty):
    """
    Take damage to create a Memory Crystal, then use Delver's Drill
    to gain height from it. Both tools must fit on the same owned crest.

    None disables this technique. Higher settings also allow easier uses.
    """

    display_name = "Drill Crystal Pogo Logic"


class CrestPogoLogic(TechniqueDifficulty):
    """
    Use crest-specific pogo techniques to gain height or extend jumps.

    None disables these techniques. Higher settings also allow easier uses.
    """

    display_name = "Crest Pogo Skip Logic"


class NakedPogoLogic(TechniqueDifficulty):
    """
    Use the cloakless needle's pogo angle to gain height or clear gaps.
    May require downgrading cloak in inventory.

    None disables these techniques. Higher settings also allow easier uses.
    """

    display_name = "Naked Pogo Logic"


class NeedleStrikeLogic(TechniqueDifficulty):
    """
    Use Needle Strike stalls and crest-specific charged attacks
    to delay your fall, extend jumps or gain height.

    None disables these techniques. 

    Higher settings also allow easier uses.
    """

    display_name = "Needle Strike Logic"


class EnemyPogoLogic(TechniqueDifficulty):
    """
    Use enemy pogo tricks to gain height or cross gaps beyond ordinary traversal.

    Normal enemy pogos remain available with this option set to None.

    Higher settings also allow easier tricks.
    """

    display_name = "Enemy Pogo Skip Logic"


class StartWithMaps(Toggle):
    """
    Start with every eligible map.
    """

    display_name = "Start With Maps"
    default = 1


class StartFullyMapped(Toggle):
    """
    Start with the full world map drawn, regardless of map ownership.
    This does not grant map items. Use Start With Maps to receive them.
    """

    display_name = "Start Fully Mapped"
    default = 1


class AutomaticCompass(Toggle):
    """
    Always show Hornet on maps without granting or equipping Compass.
    """

    display_name = "Automatic Compass"
    default = 1


class RandomizedBellMarkers(Toggle):
    """
    Show map markers for your Grand Gate Bells where the randomizer placed them in your world.
    """

    display_name = "Randomized Bell Markers"
    default = 1


class RandomizedMelodyMarkers(Toggle):
    """
    Show map markers for your Threefold Melody pieces where the randomizer placed them in your world.
    """

    display_name = "Randomized Melody Markers"
    default = 1


class VogAreaHints(Range):
    """
    Number of area reports Vog can sell. Reports count remaining progression
    items for any player without revealing their names and update as you complete checks.
    """

    display_name = "Vog Area Hints"
    range_start = 0
    range_end = 30
    default = 0


class BellwaysRequireBellBeast(Toggle):
    """
    Require Bell Beast to be defeated before using Bellways.
    When disabled, unlocked Bellways can be used before the fight.
    """

    display_name = "Bellways Require Bell Beast"


class EnemyRosaryMultiplier(Choice):
    """
    Multiply Rosaries dropped by defeated enemies only.
    """

    display_name = "Enemy Rosary Multiplier"
    option_x1 = 0
    option_x1_5 = 1
    option_x2 = 2
    option_x3 = 3
    option_x5 = 4
    option_x10 = 5
    default = option_x2


class EnemyShardMultiplier(Choice):
    """
    Multiply Shell Shards dropped by defeated enemies only.
    """

    display_name = "Enemy Shell Shard Multiplier"
    option_x1 = 0
    option_x1_5 = 1
    option_x2 = 2
    option_x3 = 3
    option_x5 = 4
    option_x10 = 5
    default = option_x2


class PurchasePriceRandomization(Choice):
    """
    Choose how one purchase family derives its prices for this seed.
    """

    option_vanilla = 0
    option_free = 1
    option_shuffle = 2
    option_cheap = 3
    option_expensive = 4
    default = option_vanilla


class ToolRefillCost(Choice):
    """
    Choose whether tool refills at benches cost Shell Shards.
    Free only for enabled skips covers tools used by your enabled trick settings.
    """

    display_name = "Tool Refill Cost"
    option_normal = 0
    option_free = 1
    option_free_only_for_enabled_skips = 2
    default = option_normal


class NormalShopPrices(PurchasePriceRandomization):
    """
    Randomize prices for ShopItem purchases other than maps and pins.
    """

    display_name = "Normal Shop Prices"


class BellwayPrices(PurchasePriceRandomization):
    """
    Randomize prices charged by Bellway toll machines.
    """

    display_name = "Bellway Prices"


class VentricaPrices(PurchasePriceRandomization):
    """
    Randomize prices charged by Ventrica toll machines.
    """

    display_name = "Ventrica Prices"


class BenchPrices(PurchasePriceRandomization):
    """
    Randomize bench unlock tolls and Underworks bench fees.
    """

    display_name = "Bench Prices"


class MiscellaneousPrices(PurchasePriceRandomization):
    """
    Randomize Pilgrim's Rest admission and pin gallery entry fees.
    """

    display_name = "Miscellaneous Prices"


class MapPrices(PurchasePriceRandomization):
    """
    Randomize prices for Shakra's area maps and Citadel map machines.
    """

    display_name = "Map Prices"


class PinPrices(PurchasePriceRandomization):
    """
    Randomize prices for Shakra's permanent map pins.
    """

    display_name = "Pin Prices"


class UpgradePrices(PurchasePriceRandomization):
    """
    Randomize the two paid Needle-upgrade service prices.
    """

    display_name = "Upgrade Prices"


class DonationPrices(PurchasePriceRandomization):
    """
    Randomize Rosary and Shell Shard Wish donation requirements.
    """

    display_name = "Donation Prices"


class VogHintPrices(PurchasePriceRandomization):
    """
    Randomize the price of Vog's area reports.
    """

    display_name = "Vog Hint Prices"


class FasterDialogue(Toggle):
    """
    Speed up ordinary NPC dialogue without skipping conversations.
    """

    display_name = "Faster Dialogue"
    default = 1


class FasterSilkheartAnimation(Toggle):
    """
    Collect boss Silkhearts on contact. 

    False keeps the vanilla pickup animation but skips the dream sequence.
    """

    display_name = "Faster Silkheart Animation"
    default = 0


class DeathLink(Toggle):
    """
    Share deaths with other DeathLink players.

    You can change this in the mod's DeathLink settings during a run.
    """

    display_name = "Death Link"
    default = 0


class SilkLink(Toggle):
    """
    Share only the base Spool's current Silk with other enabled Silksong players.
    """

    display_name = "Silk Link"
    default = 0


class RosaryLink(Toggle):
    """
    Share loose Rosary gains and costs with other enabled Silksong players.
    """

    display_name = "Rosary Link"
    default = 0


class ShellShardLink(Toggle):
    """
    Share base-pouch Shell Shard gains and costs with enabled Silksong players.
    """

    display_name = "Shell Shard Link"
    default = 0


class KnockbackLink(Toggle):
    """
    Share hit and Stagger Trap knockback with other enabled players.

    Incoming impacts use their direction at normal Stagger Trap strength.
    """

    display_name = "Knockback Link"
    default = 0


class TrapDisguises(Toggle):
    """
    Disguise traps as major items in shops, wishes and crest slots.

    Shop and wish icons are mirrored. Shop and crest-slot names contain small typos.
    """

    display_name = "Trap Disguises"
    default = 1


class TrapPercentage(Range):
    """
    Percent of eligible filler items in the random pool replaced by traps.

    If every trap weight is zero, no traps are added.
    """

    display_name = "Trap Percentage"
    range_start = 0
    range_end = 100
    default = 0


class TrapWeight(Range):
    """
    Relative trap frequency. Zero disables that trap type.
    """

    range_start = 0
    range_end = 100
    default = 25


class StaggerTrapWeight(TrapWeight):
    """
    Relative frequency of Stagger Traps, zero disables them.

    When staggered, Hornet receives knockback but takes no damage.
    """

    display_name = "Stagger Trap Weight"


class RosarySpillTrapWeight(TrapWeight):
    """
    Relative frequency of Rosary Spill Traps, zero disables them.
    """

    display_name = "Rosary Spill Trap Weight"


class DarknessTrapWeight(TrapWeight):
    """
    Relative frequency of Darkness Traps, zero disables them.

    The screen is darkened to a small area of light around Hornet for 20 seconds.
    """

    display_name = "Darkness Trap Weight"


class CursedCrestTrapWeight(TrapWeight):
    """
    Relative frequency of Cursed Crest Traps, zero disables them.

    Hornet is inflicted with the Cursed Crest for 90 seconds, as if she had done
    the Rite of Rebirth quest with Greyroot.
    """

    display_name = "Cursed Crest Trap Weight"


class MuckmaggotStatusTrapWeight(TrapWeight):
    """
    Relative frequency of Muckmaggot Status Traps, zero disables them.

    Hornet is afflicted with Muckmaggots as if she fell into Bilewater. Binding
    or using a bench removes them.
    """

    display_name = "Muckmaggot Status Trap Weight"


class NakedTrapWeight(TrapWeight):
    """
    Relative frequency of 90-second Naked Traps, zero disables them.

    Hornet is left naked as if she were in the Slab escape sequence for 90 seconds.
    """

    display_name = "Naked Trap Weight"


class LiteracyTrapWeight(TrapWeight):
    """
    Relative frequency of Literacy Traps, zero disables them.

    Interrupts with a randomly selected passage of pre-written text.
    Advance each dialogue box to regain control while the action continues around you.
    """

    display_name = "Literacy Trap Weight"

class ShaderTrapWeight(TrapWeight):
    """
    Relative frequency of Shader Traps, zero disables them.

    Applies a shader to the game camera with the potential shaders:
    Oil Painting, Grayscale
    """

    display_name = "Shader Trap Weight"


class IncludeSeaOfSorrow(Choice):
    """
    Sea of Sorrow areas and items aren't available in the randomizer yet.
    Its entrances stay locked until the new content is mapped.
    Only false is available for now.
    """

    display_name = "Include Sea of Sorrow"
    option_false = 0
    default = option_false


class SilkAndSoulPoints(Range):
    """
    Wish points required for Silk and Soul for the Act 3 goal. Other goals
    keep the vanilla 17-point requirement. Mandatory wishes and story
    requirements remain unchanged. Nuu's wish does not count in logic.
    Values above 23 are treated as 23, or 22 in Steel Soul.
    """
    display_name = "Silk and Soul Points"
    range_start = 0
    range_end = 23
    default = 17

    def __init__(self, value: int):
        super().__init__(min(value, self.range_end))


def get_silk_and_soul_points(options) -> int:
    if getattr(getattr(options, 'goal', None), 'current_key', None) != 'act_3':
        return 17
    maximum = 22 if getattr(getattr(options, 'game_mode', None), 'current_key', None) == 'steel_soul' else SilkAndSoulPoints.range_end
    return max(0, min(maximum, getattr(getattr(options, 'silk_and_soul_points', None), 'value', 17)))


class EntranceRandomization(Choice):
    """
    EXPERIMENTAL FEATURE. Couple room exits with matching directions.
    """
    display_name = "Entrance Randomization (Beta)"
    visibility = Visibility.none
    option_off = 0
    option_coupled = 1
    default = 0


class EntranceRandomizationScope(Choice):
    """
    Choose the coupled entrance pool. Full shuffles all supported connections.
    Interiors shuffles door/interior pairs. Within Areas shuffles connections
    inside each area and leaves area boundaries unchanged.
    """
    display_name = "Entrance Randomization Scope (Beta)"
    visibility = Visibility.none
    option_full = 0
    option_interiors = 1
    option_within_areas = 2
    default = 0


@dataclass
class SilksongOptions(PerGameCommonOptions):
    accessibility: SilksongAccessibility
    game_mode: GameMode
    goal: Goal
    spelling_bee_phrase: SpellingBeePhrase
    flea_hunt_count: FleaHuntCount
    starting_location: StartingLocation
    entrance_randomization: EntranceRandomization
    entrance_randomization_scope: EntranceRandomizationScope
    starting_crest: StartingCrest
    force_naked: ForceNaked
    start_inventory_from_pool: StartInventoryPool
    early_sprint: EarlySprint
    include_sea_of_sorrow: IncludeSeaOfSorrow
    silk_and_soul_points: SilkAndSoulPoints
    ledgegrab_ability_rando: LedgegrabAbilityRando
    directional_ledge_grab: DirectionalLedgeGrab
    swim_ability_rando: SwimAbilityRando
    bind_randomization: BindRandomization
    directional_cling_grip: DirectionalClingGrip
    directional_swift_step: DirectionalSwiftStep
    directional_clawline: DirectionalClawline
    split_dash_and_sprint: SplitDashAndSprint
    trails_end_requirement: TrailsEndRequirement
    enemy_pogo_logic: EnemyPogoLogic
    proficient_combat: ProficientCombat
    damage_boost_logic: DamageBoostLogic
    platforming_capability: PlatformingCapability
    flea_brew_jump_logic: FleaBrewJumpLogic
    smart_tool_usage_logic: SmartToolUsageLogic
    smart_skill_usage_logic: SmartSkillUsageLogic
    silk_skill_stall_logic: SilkSkillStallLogic
    silk_soar_cancel_logic: SilkSoarCancelLogic
    shaman_scuttle_slide_logic: ShamanScuttleSlideLogic
    voltvessel_water_pogo: VoltvesselWaterPogo
    red_tool_stall_logic: RedToolStallLogic
    drill_crystal_pogo_logic: DrillCrystalPogoLogic
    crest_pogo_logic: CrestPogoLogic
    naked_pogo_logic: NakedPogoLogic
    needle_strike_logic: NeedleStrikeLogic
    sharpdart_logic: SharpdartLogic
    scuttlebrace_logic: ScuttlebraceLogic
    heal_stall_logic: HealStallLogic
    hazard_respawn_logic: HazardRespawnLogic
    start_with_maps: StartWithMaps
    start_fully_mapped: StartFullyMapped
    automatic_compass: AutomaticCompass
    randomized_bell_markers: RandomizedBellMarkers
    randomized_melody_markers: RandomizedMelodyMarkers
    vog_area_hints: VogAreaHints
    bellways_require_bell_beast: BellwaysRequireBellBeast
    enemy_rosary_multiplier: EnemyRosaryMultiplier
    enemy_shard_multiplier: EnemyShardMultiplier
    tool_refill_cost: ToolRefillCost
    normal_shop_prices: NormalShopPrices
    bellway_prices: BellwayPrices
    ventrica_prices: VentricaPrices
    bench_prices: BenchPrices
    miscellaneous_prices: MiscellaneousPrices
    map_prices: MapPrices
    pin_prices: PinPrices
    upgrade_prices: UpgradePrices
    donation_prices: DonationPrices
    vog_hint_prices: VogHintPrices
    faster_dialogue: FasterDialogue
    faster_silkheart_animation: FasterSilkheartAnimation
    quill_randomization: QuillRandomization
    compass_randomization: CompassRandomization
    skill_randomization: SkillRandomization
    tool_randomization: ToolRandomization
    silk_skill_randomization: SilkSkillRandomization
    silk_soar_begone: SilkSoarBegone
    crest_randomization: CrestRandomization
    eva_randomization: EvaRandomization
    soul_randomization: SoulRandomization
    old_heart_randomization: OldHeartRandomization
    everbloom_randomization: EverbloomRandomization
    memento_randomization: MementoRandomization
    materium_randomization: MateriumRandomization
    farsight_randomization: FarsightRandomization
    bellhome_randomization: BellhomeRandomization
    cogheart_piece_randomization: CogheartPieceRandomization
    quest_collectible_randomization: QuestCollectibleRandomization
    twisted_bud_randomization: TwistedBudRandomization
    flea_randomization: FleaRandomization
    crest_slot_randomization: CrestSlotRandomization
    mask_shard_randomization: MaskShardRandomization
    spool_fragment_randomization: SpoolFragmentRandomization
    silk_heart_randomization: SilkHeartRandomization
    silk_heart_logic: SilkHeartLogic
    bellway_randomization: BellwayRandomization
    ventrica_randomization: VentricaRandomization
    map_randomization: MapRandomization
    needle_upgrade_randomization: NeedleUpgradeRandomization
    pale_oil_randomization: PaleOilRandomization
    melody_randomization: MelodyRandomization
    pin_randomization: PinRandomization
    relic_randomization: RelicRandomization
    crafting_kit_randomization: CraftingKitRandomization
    major_key_randomization: MajorKeyRandomization
    diving_bell_key_randomization: DivingBellKeyRandomization
    memory_locket_randomization: MemoryLocketRandomization
    craftmetal_randomization: CraftmetalRandomization
    mossberry_randomization: MossberryRandomization
    pollip_heart_randomization: PollipHeartRandomization
    silkeater_randomization: SilkeaterRandomization
    tool_pouch_randomization: ToolPouchRandomization
    lore_tablet_randomization: LoreTabletRandomization
    frayed_rosary_string_randomization: FrayedRosaryStringRandomization
    rosary_string_randomization: RosaryStringRandomization
    rosary_necklace_randomization: RosaryNecklaceRandomization
    heavy_rosary_necklace_randomization: HeavyRosaryNecklaceRandomization
    pale_rosary_necklace_randomization: PaleRosaryNecklaceRandomization
    shard_bundle_randomization: ShardBundleRandomization
    beast_shard_randomization: BeastShardRandomization
    pristine_core_randomization: PristineCoreRandomization
    rosary_cache_randomization: RosaryCacheRandomization
    shell_shard_cache_randomization: ShellShardCacheRandomization
    boss_souls: BossSouls
    npc_souls: NpcSouls
    enemy_souls: EnemySouls
    boss_sanity: BossSanity
    journal_randomization: JournalRandomization
    fish_sanity: FishSanity
    journal_scope: JournalScope
    journal_checks: JournalChecks
    bell_shrine_sanity: BellShrineSanity
    wish_sanity: QuestSanity
    shuffle_wish_offers: ShuffleWishOffers
    wish_plando: WishPlando
    individual_relic_turn_ins: IndividualRelicTurnIns
    death_link: DeathLink
    silk_link: SilkLink
    rosary_link: RosaryLink
    shell_shard_link: ShellShardLink
    knockback_link: KnockbackLink
    alphabet_mode: AlphabetMode
    trap_disguises: TrapDisguises
    trap_percentage: TrapPercentage
    stagger_trap_weight: StaggerTrapWeight
    rosary_spill_trap_weight: RosarySpillTrapWeight
    darkness_trap_weight: DarknessTrapWeight
    cursed_crest_trap_weight: CursedCrestTrapWeight
    muckmaggot_status_trap_weight: MuckmaggotStatusTrapWeight
    naked_trap_weight: NakedTrapWeight
    literacy_trap_weight: LiteracyTrapWeight
    shader_trap_weight: ShaderTrapWeight


silksong_option_groups = [
    OptionGroup("General/Goal Options", [
        ProgressionBalancing,
        SilksongAccessibility,
        GameMode,
        Goal,
        SpellingBeePhrase,
        BellwaysRequireBellBeast,
        FleaHuntCount,
        IncludeSeaOfSorrow,
        SilkAndSoulPoints,
        TrailsEndRequirement,
    ], start_collapsed=False),
    OptionGroup("Starting Options", [
        StartingLocation,
        StartingCrest,
        ForceNaked,
        StartWithMaps,
        StartFullyMapped,
        AutomaticCompass,
    ], start_collapsed=False),
    OptionGroup("Proficiency/Skip Options", [
        PlatformingCapability,
        ProficientCombat,
        DamageBoostLogic,
        FleaBrewJumpLogic,
        SmartToolUsageLogic,
        SmartSkillUsageLogic,
        SilkSkillStallLogic,
        SilkSoarCancelLogic,
        VoltvesselWaterPogo,
        RedToolStallLogic,
        DrillCrystalPogoLogic,
        EnemyPogoLogic,
        CrestPogoLogic,
        NakedPogoLogic,
        NeedleStrikeLogic,
        SharpdartLogic,
        ScuttlebraceLogic,
        ShamanScuttleSlideLogic,
        HealStallLogic,
        HazardRespawnLogic,
    ], start_collapsed=True),
    OptionGroup("Randomization Options", [
        RandomizedBellMarkers,
        RandomizedMelodyMarkers,
        QuillRandomization,
        CompassRandomization,
        SkillRandomization,
        ToolRandomization,
        SilkSkillRandomization,
        SilkSoarBegone,
        CrestRandomization,
        EvaRandomization,
        SoulRandomization,
        OldHeartRandomization,
        EverbloomRandomization,
        MementoRandomization,
        MateriumRandomization,
        FarsightRandomization,
        BellhomeRandomization,
        CogheartPieceRandomization,
        QuestCollectibleRandomization,
        TwistedBudRandomization,
        FleaRandomization,
        CrestSlotRandomization,
        MaskShardRandomization,
        SpoolFragmentRandomization,
        SilkHeartRandomization,
        SilkHeartLogic,
        BellwayRandomization,
        VentricaRandomization,
        MapRandomization,
        NeedleUpgradeRandomization,
        PaleOilRandomization,
        MelodyRandomization,
        PinRandomization,
        RelicRandomization,
        CraftingKitRandomization,
        MajorKeyRandomization,
        DivingBellKeyRandomization,
        MemoryLocketRandomization,
        CraftmetalRandomization,
        MossberryRandomization,
        PollipHeartRandomization,
        SilkeaterRandomization,
        ToolPouchRandomization,
        LoreTabletRandomization,
        FrayedRosaryStringRandomization,
        RosaryStringRandomization,
        RosaryNecklaceRandomization,
        HeavyRosaryNecklaceRandomization,
        PaleRosaryNecklaceRandomization,
        RosaryCacheRandomization,
        ShardBundleRandomization,
        BeastShardRandomization,
        PristineCoreRandomization,
        ShellShardCacheRandomization,
        JournalRandomization,
        JournalScope,
        JournalChecks,
        BossSanity,
        BellShrineSanity,
        QuestSanity,
        ShuffleWishOffers,
        WishPlando,
        IndividualRelicTurnIns,
        AlphabetMode,
    ], start_collapsed=True),
    OptionGroup("Split/Directional Abilities", [
        LedgegrabAbilityRando,
        DirectionalLedgeGrab,
        SwimAbilityRando,
        BindRandomization,
        DirectionalClingGrip,
        DirectionalSwiftStep,
        DirectionalClawline,
        SplitDashAndSprint,
    ], start_collapsed=True),
    OptionGroup("Costsanity", [
        ToolRefillCost,
        NormalShopPrices,
        BellwayPrices,
        VentricaPrices,
        BenchPrices,
        MiscellaneousPrices,
        MapPrices,
        PinPrices,
        UpgradePrices,
        DonationPrices,
        VogHintPrices,
    ], start_collapsed=True),
    OptionGroup("BETA Features", [
        EntranceRandomization,
        EntranceRandomizationScope,
    ], start_collapsed=True),
    OptionGroup("Link Options", [
        DeathLink,
        SilkLink,
        RosaryLink,
        ShellShardLink,
        KnockbackLink,
    ], start_collapsed=True),
    OptionGroup("Miscellaneous", [
        EarlySprint,
        VogAreaHints,
        EnemyRosaryMultiplier,
        EnemyShardMultiplier,
        FasterDialogue,
        FasterSilkheartAnimation,
        TrapDisguises,
        TrapPercentage,
        StaggerTrapWeight,
        RosarySpillTrapWeight,
        DarknessTrapWeight,
        CursedCrestTrapWeight,
        MuckmaggotStatusTrapWeight,
        NakedTrapWeight,
        LiteracyTrapWeight,
        ShaderTrapWeight,
    ], start_collapsed=True),
]
