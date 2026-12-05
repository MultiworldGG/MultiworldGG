from Options import Range, StartInventoryPool, PerGameCommonOptions, Choice, FreeText, Toggle, DeathLink, \
    DefaultOnToggle, OptionList, OptionError, Removed, TextChoice
from dataclasses import dataclass


class Goal(Choice):
    """
    This determines the goal of the game.
    shadow_queen: Defeat the Shadow Queen.
    crystal_stars: Collect a specified amount of Crystal Stars.
    bonetail: Defeat Bonetail.
    recipes: Cook a specified amount of Zess T.'s recipes (requires Cooksanity).
    """
    display_name = "Goal"
    option_shadow_queen = 1
    option_crystal_stars = 2
    option_bonetail = 3
    option_recipes = 4
    default = 1


class GoalStars(Range):
    """
    This determines how many crystal stars are required to enter the Throne Room in the Palace of Shadow.
    This also determines how many stars are required to goal with the crystal_stars goal selected.
    """
    display_name = "Goal Crystal Stars"
    range_start = 1
    range_end = 7
    default = 7


class GoalRecipesRange(Range):
    """
    This determines how many recipes must be cooked to goal with the recipes goal selected.
    """
    display_name = "Goal Recipes"
    range_start = 12
    range_end = 57
    default = 30


class PalaceStars(Range):
    """
    This determines how many Crystal Stars are required to enter the Palace of Shadow.
    """
    display_name = "Palace Crystal Stars"
    range_start = 0
    range_end = 7
    default = 7


class RequiredStarsToggle(Toggle):
    """
    Toggles the Required Stars setting.
    This will force the stars selected in Required Stars to be needed to enter the Palace of Shadow.
    Leaving this off will cause the stars needed to be chosen randomly.
    """
    display_name = "Required Stars Selection"


class RequiredStars(OptionList):
    """
    Select which stars are required to enter the Palace of Shadow.
    If you do not toggle this option the stars will be chosen randomly.
    If this has more stars in it than goal stars required, it will use the ones that come first in the list.
    If this has fewer stars in it than goal stars required, it will fill the rest in randomly.
    """
    display_name = "Required Stars"
    valid_keys = ["Diamond Star", "Emerald Star", "Gold Star", "Ruby Star", "Sapphire Star", "Garnet Star", "Crystal Star"]
    default = valid_keys

    def verify(self, world, player_name: str, plando_options) -> None:
        super().verify(world, player_name, plando_options)
        seen = set()
        unique = []
        for star in self.value:
            if star not in seen:
                seen.add(star)
                unique.append(star)
        self.value = unique


class StarShuffle(Choice):
    """
    Crystal Stars will be added as items to the item pool.
    vanilla: Crystal Stars will remain in their original locations.
    stars_only: Crystal Stars will be shuffled into other crystal star locations.
    all: Crystal Stars will be shuffled into any location.
    """
    display_name = "Star Shuffle"
    option_vanilla = 1
    option_stars_only = 2
    option_all = 3
    default = 1


class PitItems(Choice):
    """
    This determines what type of items are in the Pit of 100 Trials.
    vanilla: The locations contain the same items as the original game, and the locations themselves will not be created.
    filler: The locations will be marked as excluded.
    all: The locations can contain any item.
    """
    display_name = "Pit Items"
    option_vanilla = 0
    option_filler = 1
    option_all = 2
    default = 1


class TattleSanityOption(Toggle):
    """
    Creates a location for every enemy being tattled.
    All key items can possibly be placed in these locations.
    """
    display_name = "Tattlesanity"


class Cooksanity(Toggle):
    """
    Zess T.'s 57 recipes become locations: cooking a recipe from the unlocked-ingredient menu awards its check.
    Her vanilla inventory cooking stays available.
    Disabling this removes the recipe locations and Zess T. cooks fully vanilla.
    """
    display_name = "Cooksanity"


class Piecesanity(Choice):
    """
    Determines if Star Piece locations will be randomized.
    vanilla: Star Piece locations will remain in their original locations.
    nonpanel_only: Only Star Pieces that are not in panels will be randomized.
    all: All Star Pieces will be randomized.
    """
    display_name = "Star Piecesanity"
    option_vanilla = 0
    option_nonpanel_only = 1
    option_all = 2
    default = 1


class Shopsanity(DefaultOnToggle):
    """
    Shop items will be randomized.
    This only includes regular shops.
    """
    display_name = "Shopsanity"


class ShopPurchaseLimit(Choice):
    """
    This determines which items in the shop will be replenished infinitely when purchasing.
    infinite: All non-progression items in shops can be purchased infinitely.
    consumables_only: Only consumable items can be purchased infinitely.
    badges_only: Only badges can be purchased infinitely.
    limited: No items can be purchased infinitely.
    """
    display_name = "Shop Purchase Limit"
    option_infinite = 0
    option_consumables_only = 1
    option_badges_only = 2
    option_limited = 3
    default = 1


class Shinesanity(DefaultOnToggle):
    """
    Shine Sprites will be randomized.
    """
    display_name = "Shinesanity"


class Keysanity(DefaultOnToggle):
    """
    Chapter specific keys will be added to the item pool.
    Disabling this will place the keys in their own chapters dungeon.
    """
    display_name = "Keysanity"


class Troublesanity(Toggle):
    """
    The trouble center will have their items randomized.
    Disabling this will keep the trouble center items in their original locations.
    """
    display_name = "Troublesanity"


class DazzleRewards(Choice):
    """
    This determines what type of items are given as rewards by Dazzle.
    vanilla: The rewards are the same as the original game.
    filler: The rewards will be non-progression items.
    all: The rewards can be any item.
    """
    display_name = "Dazzle Rewards"
    option_vanilla = 1
    option_filler = 2
    option_all = 3
    default = 3


class StartingPartner(Choice):
    """
    Choose the partner that you start with.
    This settings will not be applied if partner shuffle is set to Vanilla.
    """
    display_name = "Starting Partner"
    option_goombella = 1
    option_koops = 2
    option_bobbery = 3
    option_yoshi = 4
    option_flurrie = 5
    option_vivian = 6
    option_ms_mowz = 7
    default = 1


class LimitChapterLogic(Toggle):
    """
    Progression items will only appear in required chapters, and in common areas. You will not need to
    check the chapters that are out of logic whatsoever. You can still visit them for local items (badges, consumables, etc) if you want or need to.
    To view what chapters are expected of you, you're able to check what stars are illuminated on the Thousand-Year Door.
    """
    display_name = "Limit Chapter Logic"


class LimitChapterEight(Toggle):
    """
    All chapter 8 keys items will be placed in vanilla locations.
    All other locations will have local non-progression items.
    """
    display_name = "Limit Chapter 8"


class BluePipeToggle(DefaultOnToggle):
    """
    Toggle whether the blue pipes in Rogueport Sewers are usable.
    Disabling this will remove the blue switches and the pipes will become inaccessible.
    """
    display_name = "Blue Pipe Warp"


class PalaceSkip(Toggle):
    """
    Entering the Thousand-Year door will take you straight to Grodus.
    """
    display_name = "Palace Skip"


class CutsceneSkip(DefaultOnToggle):
    """
    Skips some of the longer cutscenes in the game,
    such as the Shadow Queen cutscene, Fahr Outpost Cannon etc.
    """
    display_name = "Skip Cutscenes"


class EpilogueSkip(Toggle):
    """
    After the final boss, warp straight to the credits instead of
    playing the Rogueport epilogue.
    """
    display_name = "Skip Epilogue"


class OpenWestside(Toggle):
    """
    Rogueport Westside is open from the start.
    """
    display_name = "Open West Side"


class GrubbaBribeDirection(Choice):
    """
    Sets how bribing grubba behaves in-game.
    Set if you want grubba to require coins for moving up or down the rankings respectively.
    up_rank_only: Grubba accepts coins to move up the rankings. (20 -> 1). Moving down is free.
    down_rank_only: Grubba accepts coins bribes to move down the rankings. (1 -> 20). Moving up is free.
    both_directions: Grubba accepts coins for moving both up and down the rankings.
    """
    display_name = "Grubba Bribe Direction"
    option_up_rank_only = 0
    option_down_rank_only = 1
    option_both_directions = 2
    default = 2


class GrubbaBribeCost(Range):
    """
    Sets the cost to bribe Grubba to move up the rankings.
    Grubba can be found in his office after your first battle in the glitz pit.
    """
    display_name = "Grubba Bribe Cost"
    range_start = 0
    range_end = 50
    default = 20


class EnemyRandomizer(Choice):
    """
    Toggles the randomization of enemies in battles.
    vanilla: Enemies will be the same as the original game.
    within_chapter: Enemy encounters will be shuffled with other encounters that appear in the same chapter.
    random: Enemy encounters will be shuffled with any other encounter in the game.
    """
    display_name = "Enemy Randomizer"
    option_vanilla = 0
    option_within_chapter = 1
    option_randomize = 2
    default = 0


class EnemyFormations(Choice):
    """
    Determines how many formations each fight can use when Enemy Randomizer is enabled.
    Multiple: Randomize every formation separately.
    Singular: Enemy encounters will be reduced to 1 singular, randomized formation.
    """
    display_name = "Enemy Formations"
    option_multiple = 0
    option_singular = 1
    default = 1


class EncounterShuffleType(Choice):
    """
    This determines how enemies are grouped when randomizing.
    Enemy randomizer must be set to either within_chapter or random for this option to have an effect.
    vanilla_groups: Enemies will be grouped by encounter, and shuffled as a group.
    custom_groups: Enemies will be shuffled individually, and grouped into new encounters based on their new enemy count.
    """
    display_name = "Enemy Randomizer Grouping"
    option_vanilla_groups = 0
    option_custom_groups = 1
    default = 0


class EnemyStatScaling(Toggle):
    """
    With Enemy Randomizer on, randomized enemies replicate the vanilla HP, Defense and Attack
    of the enemy that originally occupied that fight.
    Encounters left unrandomized are instead scaled to the chapter they appear in.
    """
    display_name = "Enemy Stat Scaling"


class BossRandomizer(Choice):
    """
    Shuffles bosses amongst each other.
    vanilla: Bosses will be the same as the original game.
    chapter_bosses: Only end-of-chapter bosses will be shuffled amongst each other.
    mini_bosses: Only mini-bosses will be shuffled amongst each other.
    full: All bosses and mini-bosses will be shuffled together.
    """
    display_name = "Boss Randomizer"
    option_vanilla = 0
    option_chapter_bosses = 1
    option_mini_bosses = 2
    option_full = 3
    default = 0


class BossStatScaling(DefaultOnToggle):
    """
    Scales randomized bosses to replicate the exact HP and level of the boss that originally occupied that fight.
    This is independent of Enemy Stat Scaling and only affects bosses; when disabled, bosses are never scaled.
    """
    display_name = "Boss Stat Scaling"


class BossScalingNerfs(DefaultOnToggle):
    """
    With this enabled, some bosses will be nerfed with Boss Stat Scaling enabled for balancing.
    Currently: Cortez's HP scales to a third of the replaced boss's HP, so his three phases
    add up to the fight's intended total.
    Has no effect unless Boss Stat Scaling is enabled.
    """
    display_name = "Boss Scaling Nerfs"


class FasterMoonSpeed(Toggle):
    """
    Mario's walking speed on the moon will be increased to be the same as his normal walking speed.
    """
    display_name = "Faster Moon Speed"


class FasterMario(Toggle):
    """
    Mario walks and runs 1.5 times as fast.
    Logic does not account for this.
    """
    display_name = "Faster Mario"


class TattleKeepsTurn(Toggle):
    """
    Tattling an enemy in battle no longer uses up the partner's turn: they can act again right after.
    """
    display_name = "Tattle Keeps Turn"


class KeepCoinsWhenFleeing(Toggle):
    """
    Running away from a battle no longer makes Mario drop coins afterward.
    """
    display_name = "Keep Coins When Fleeing"


class PitBumpAttack(Toggle):
    """
    Bump Attack and First Attack also skip weak enemies' battles in the Pit of 100 Trials.
    """
    display_name = "Bump Attack in the Pit"


class TubeWithoutPaper(Toggle):
    """
    Tube Mode no longer needs Paper Mode to activate.
    The logic is adjusted to not require paper mode for tube mode checks and regions.
    """
    display_name = "Tube Mode Without Paper Mode"


class PermanentPeekaboo(Toggle):
    """
    The Peekaboo badge is always active, even when not equipped.
    """
    display_name = "Permanent Peekaboo"


class FullRunBar(Toggle):
    """
    The run bar in battle always starts at 100 percent.
    """
    display_name = "Full Run Bar"


class DisableIntermissions(DefaultOnToggle):
    """
    After obtaining a crystal star, mario will stay in the boss' room,
    and the sequence will be updated past the intermission.
    """
    display_name = "Disable Intermissions"


class FastTravel(DefaultOnToggle):
    """
    Enable this to gain the ability to warp to any area you have visited from the map
    screen in the main menu. Press A on the destination to open the warp confirmation dialog.
    """
    display_name = "Fast Travel"


class InGameTracker(DefaultOnToggle):
    """
    Adds a logic tracker to the journal map.
    All map nodes are colored by check availability.
    Pressing X on a node opens a list of that area's locations and their accessibility.
    """
    display_name = "In-Game Tracker"


class PanelHints(Toggle):
    """
    Colors hidden flip panels on the floor by accessibility.
    This is recommended for beginners who want to learn where flip panels are located.
    """
    display_name = "Flip Panel Hints"


class MirrorMode(Toggle):
    """
    Mirrors the game horizontally.
    Everything in the overworld and in-battle will be mirrored completely.
    """
    display_name = "Mirror Mode"


class AlwaysSucceedConditions(Toggle):
    """
    Enable this to make it so the battle condition in fights in the Glitz Pit
    will always be fulfilled, regardless of their actual fulfillment.
    """
    display_name = "Always Succeed Conditions"


class ZeroBPFirstAttack(Toggle):
    """
    The First Attack badge costs 0 BP, just like the remake.
    """
    display_name = "0 BP First Attack"


class BadgeBP(Choice):
    """
    Change the BP cost of all badges.
    This will not affect badges with unique costs such as First Attack, Power Bounce, etc.
    vanilla: All badges will have their normal BP cost.
    shuffled: All badges will have their BP cost shuffled among each other.
    random_costs: All badges will have a random BP cost between 0 and 6.
    """
    display_name = "Badge BP Cost"
    option_vanilla = 0
    option_shuffled = 1
    option_random_costs = 2
    default = 0


class BadgeFP(Choice):
    """
    Change the FP cost of all badges.
    This will not affect badges with unique costs such as Refresh, etc.
    vanilla: All badges will have their normal FP cost.
    shuffled: All badges will have their FP cost shuffled among each other.
    random_costs: All badges will have a random FP cost between 0 and 6.
    """
    display_name = "Badge FP Cost"
    option_vanilla = 0
    option_shuffled = 1
    option_random_costs = 2
    default = 0


class PartnerFP(Choice):
    """
    Change the FP cost of all partners.
    This will not affect partners with unique costs such as Vivian, etc.
    vanilla: All partner abilities will have their normal FP cost.
    shuffled: All partner abilities will have their FP cost shuffled among each other.
    random_costs: All partner abilities will have a random FP cost between 0 and 6.
    """
    display_name = "Partner FP Cost"
    option_vanilla = 0
    option_shuffled = 1
    option_random_costs = 2
    default = 0


class MusicSettings(Choice):
    """
    Choose in-game music settings.
    normal: Music will not change.
    silent: No music will play at all.
    randomized: Music will be randomized.
    """
    display_name = "Music Settings"
    option_normal = 0
    option_silent = 1
    option_randomized = 2
    default = 0


class BlockVisibility(Choice):
    """
    Choose how visible item blocks are.
    normal: All blocks will keep their vanilla visibility.
    all_visible: All blocks will be visible.
    """
    display_name = "Block Visibility"
    option_normal = 0
    option_all_visible = 1
    default = 1


class ExperiencePercentage(Range):
    """
    The experience you gain from battles, as a percentage: 100 is normal, 200 is double, 0 gives none.
    """
    display_name = "Experience Percentage"
    range_start = 0
    range_end = 1000
    default = 100


class ExperienceMultiplier(Removed):
    """Replaced by experience_percentage."""

    def __init__(self, value: str):
        # Before v0.14.0 this was a 0-10 multiplier; fail old yamls instead of ignoring the key
        if value:
            raise OptionError("experience_multiplier was replaced by experience_percentage, a percentage "
                              "where 100 is normal EXP (the old 2x is 200). Update your options file.")
        super().__init__(value)


class StartingHP(Range):
    """
    How much health you start with.
    """
    display_name = "Starting HP"
    range_start = 1
    range_end = 100
    default = 10


class StartingFP(Range):
    """
    How much flower points you start with.
    """
    display_name = "Starting FP"
    range_start = 0
    range_end = 100
    default = 5


class StartingBP(Range):
    """
    How many badge points you start with.
    """
    display_name = "Starting BP"
    range_start = 0
    range_end = 99
    default = 3


class StartingLevel(Range):
    """
    What level you start at.
    """
    display_name = "Starting Level"
    range_start = 1
    range_end = 99
    default = 1


class StartingCoins(Range):
    """
    How many coins you start with.
    """
    display_name = "Starting Coins"
    range_start = 0
    range_end = 999
    default = 100


class YoshiColor(Choice):
    """
    Select the color of your Yoshi partner.
    """
    display_name = "Yoshi Color"
    option_green = 0
    option_red = 1
    option_blue = 2
    option_orange = 3
    option_pink = 4
    option_black = 5
    option_white = 6
    default = 0


# Preset colours for Mario's hat and pants (RGB); "vanilla" keeps the game's own
MARIO_COLOR_PRESETS = {
    "red": (230, 30, 30),
    "orange": (255, 140, 20),
    "yellow": (250, 220, 30),
    "green": (40, 190, 50),
    "cyan": (40, 210, 220),
    "blue": (40, 70, 230),
    "purple": (130, 50, 200),
    "pink": (255, 120, 190),
    "white": (245, 245, 245),
    "gray": (128, 128, 128),
    "black": (40, 40, 40),
    "brown": (130, 80, 40),
}


def parse_mario_color(value, random=None):
    """(r, g, b) for a Mario colour option's value: a choice's index, '#RRGGBB', 'RRGGBB' or 'r,g,b'; None for
    vanilla. The random_rgb choice rolls three values 0-255 with `random` (the world's RNG)."""
    if isinstance(value, int):
        if value == 0:
            return None
        if value == 13:
            return tuple(random.randint(0, 255) for _ in range(3))
        return list(MARIO_COLOR_PRESETS.values())[value - 1]
    text = str(value).strip().lower()
    if text in MARIO_COLOR_PRESETS:
        return MARIO_COLOR_PRESETS[text]
    if "," in text:
        parts = [p.strip() for p in text.split(",")]
        if len(parts) == 3 and all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
            return tuple(int(p) for p in parts)
    else:
        hexa = text[1:] if text.startswith("#") else text
        if len(hexa) == 6 and all(c in "0123456789abcdef" for c in hexa):
            return tuple(int(hexa[i:i + 2], 16) for i in (0, 2, 4))
    raise OptionError(f"'{value}' is not a colour: use one of the choices, '#RRGGBB' or 'r,g,b' (0-255 each)")


class MarioColor(TextChoice):
    """Base for Mario's colour options: a preset, random_rgb, or any colour as '#RRGGBB' or 'r,g,b'."""
    option_vanilla = 0
    option_red = 1
    option_orange = 2
    option_yellow = 3
    option_green = 4
    option_cyan = 5
    option_blue = 6
    option_purple = 7
    option_pink = 8
    option_white = 9
    option_gray = 10
    option_black = 11
    option_brown = 12
    option_random_rgb = 13
    default = 0

    @classmethod
    def validate_text(cls, value: str) -> None:
        parse_mario_color(value)


class MarioHatColor(MarioColor):
    """
    The colour of Mario's cap and shirt (in the field; your emblem badges still change it).
    A preset, random_rgb (a random colour) or any color as "#RRGGBB" or "r,g,b" (each 0-255),
    e.g. "#3CB4FF" or "60,180,255".
    """
    display_name = "Mario Hat Color"


class MarioPantsColor(MarioColor):
    """
    The colour of Mario's overalls.
    A preset, random_rgb (a random colour) or any color as "#RRGGBB" or "r,g,b" (each 0-255),
    e.g. "#3CB4FF" or "60,180,255".
    """
    display_name = "Mario Pants Color"


class YoshiName(FreeText):
    """
    Set the name of your Yoshi partner.
    This has a maximum length of 8 characters.
    """
    display_name = "Yoshi Name"
    default = "Yoshi"


class MultiplayerToggle(DefaultOnToggle):
    """
    Toggle multiplayer features on or off.
    Turning this off means you will not see any other players in-game.
    """
    display_name = "Multiplayer"


class RemoteItems(Toggle):
    """
    Toggle Remote Items on or off.
    Turning this on means all items including ones in your own world will be sent to you from the server.
    All local items will be AP items.
    """
    display_name = "Remote Items"


@dataclass
class TTYDOptions(PerGameCommonOptions):
    death_link: DeathLink
    multiplayer: MultiplayerToggle
    remote_items: RemoteItems
    goal: Goal
    goal_stars: GoalStars
    goal_recipes_range: GoalRecipesRange
    palace_stars: PalaceStars
    required_stars_toggle: RequiredStarsToggle
    required_stars: RequiredStars
    star_shuffle: StarShuffle
    tattlesanity: TattleSanityOption
    piecesanity: Piecesanity
    cooksanity: Cooksanity
    shopsanity: Shopsanity
    shop_purchase_limit: ShopPurchaseLimit
    shinesanity: Shinesanity
    keysanity: Keysanity
    troublesanity: Troublesanity
    dazzle_rewards: DazzleRewards
    pit_items: PitItems
    tube_without_paper: TubeWithoutPaper
    limit_chapter_logic: LimitChapterLogic
    limit_chapter_eight: LimitChapterEight
    blue_pipe_toggle: BluePipeToggle
    palace_skip: PalaceSkip
    cutscene_skip: CutsceneSkip
    epilogue_skip: EpilogueSkip
    disable_intermissions: DisableIntermissions
    fast_travel: FastTravel
    in_game_tracker: InGameTracker
    panel_hints: PanelHints
    mirror_mode: MirrorMode
    succeed_conditions: AlwaysSucceedConditions
    open_westside: OpenWestside
    grubba_bribe_direction: GrubbaBribeDirection
    grubba_bribe_cost: GrubbaBribeCost
    enemy_randomizer: EnemyRandomizer
    enemy_formations: EnemyFormations
    encounter_shuffle_type: EncounterShuffleType
    enemy_stat_scaling: EnemyStatScaling
    boss_randomizer: BossRandomizer
    boss_stat_scaling: BossStatScaling
    boss_scaling_nerfs: BossScalingNerfs
    moon_speed: FasterMoonSpeed
    faster_mario: FasterMario
    permanent_peekaboo: PermanentPeekaboo
    full_run_bar: FullRunBar
    tattle_keeps_turn: TattleKeepsTurn
    keep_coins_when_fleeing: KeepCoinsWhenFleeing
    first_attack: ZeroBPFirstAttack
    pit_bump_attack: PitBumpAttack
    badge_bp: BadgeBP
    badge_fp: BadgeFP
    partner_fp: PartnerFP
    music_settings: MusicSettings
    block_visibility: BlockVisibility
    experience_percentage: ExperiencePercentage
    experience_multiplier: ExperienceMultiplier
    starting_hp: StartingHP
    starting_fp: StartingFP
    starting_bp: StartingBP
    starting_coins: StartingCoins
    starting_level: StartingLevel
    starting_partner: StartingPartner
    yoshi_color: YoshiColor
    yoshi_name: YoshiName
    mario_hat_color: MarioHatColor
    mario_pants_color: MarioPantsColor
