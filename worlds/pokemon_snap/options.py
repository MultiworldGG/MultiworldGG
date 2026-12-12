from dataclasses import dataclass
from Options import Choice, DefaultOnToggle, PerGameCommonOptions, Toggle, OptionSet, OptionGroup, StartInventoryPool, NamedRange, Range, Visibility, OptionError
from .addresses import CAMERA_INVERSION_OPTION_INVERTED, CAMERA_INVERSION_OPTION_NORMAL

import random

class EnhancedOptionSet(OptionSet):
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.valid_keys:
            keys = list(cls.valid_keys)
            for meta in ("_All", "_Random"):
                if meta not in keys:
                    keys.append(meta)
            cls.valid_keys = keys

    def __init__(self, value, random_str=None):
        if random_str:
            value = [random.choice([k for k in self.valid_keys if not k.startswith('_')])]
        if isinstance(value, list):
            value = [x.title() if x.title() in ('_All', '_Random') else x for x in value]

            if "_All" in value:
                value = [k for k in self.valid_keys if not k.startswith("_")]

            if "_Random" in value:
                value = [v for v in value if v != "_Random"]
                value += [k for k in sorted(self.valid_keys) if not k.startswith("_") and random.getrandbits(1)]
                if len(value) == 0: value = [random.choice([k for k in self.valid_keys if not k.startswith('_')])]

        super().__init__(set(value))

    def verify(self, world, player_name, plando_options):
        super().verify(world, player_name, plando_options)
        if not self.value:
            raise OptionError(
                f"'{self.display_name}' for '{player_name}' must include at least one of: " + ', '.join(sorted(self.valid_keys))
            )


class RainbowCloudUnlocks(EnhancedOptionSet):
    """
    Select one or more goals to unlock Rainbow Cloud. Then submit a picture of Mew to beat the game.
    You must complete ALL the goals you select.

    - Pokemon Pictures: Find the number of Pokemon Pictures specified by the pokemon_pictures_required option (in the multiworld).
    - Sign Pictures: Find the number of Sign Pictures specified by the sign_pictures_required option (in the multiworld).
    - PKMN Report Count: Photograph the number of Pokemon specified by the report_count_goal option.
    - PKMN Report Score: Reach the report score total specified by report_score_goal option.

    Use `random` for one random goal. Use _Random for a random combination. Use _All for all goals.
    """

    POKEMON_PICTURES = "Pokemon Pictures"
    SIGN_PICTURES = "Sign Pictures"
    PKMN_REPORT_COUNT = "PKMN Report Count"
    PKMN_REPORT_SCORE = "PKMN Report Score"

    default = [POKEMON_PICTURES]
    valid_keys = [POKEMON_PICTURES, SIGN_PICTURES, PKMN_REPORT_SCORE, PKMN_REPORT_COUNT]
    display_name = "Rainbow Cloud Unlocks"


class WonderfulMewRequired(Toggle):
    """
    Determines if submitting a "Good Technique" photo of Mew is required to win.
    Does nothing if "Good Technique" photos are disabled
    """
    display_name = "'Good Technique' Mew Required"


class SignsRequired(Range):
    """
    Determines the number of Sign Pictures required to unlock the Rainbow Cloud, if required.

    If "Sign Pictures" is one of your Rainbow Cloud unlocks and this option is set to 0, 
    it will be overridden to be the default.
    """
    display_name = "Signs Required"
    range_start = 0
    range_end = 6
    default = 6


class ExtraSignPictures(Range):
    """
    Determines how many extra Sign Pictures to add to the pool.
    """
    display_name = "Extra Sign Pictures"
    default     = 0
    range_start = 0
    range_end   = 6


class PokemonRequired(Range):
    """
    Determines the number of Pokemon Pictures required to unlock the Rainbow Cloud, if required.
    
    If "Pokemon Pictures" is one of your Rainbow Cloud unlocks and this option is set to 0, 
    it will be overridden to be the default.
    """
    display_name = "Pokemon Required"
    range_start = 0
    range_end = 63
    default = 50


class ExtraPokemonPictures(Range):
    """
    Determines how many extra Pokemon Pictures to add to the pool.
    """
    display_name = "Extra Pokemon Pictures"
    default     = 0
    range_start = 0
    range_end   = 20


class DeprecatedPokemonReportPhotoCount(Toggle):
    """
    This option is deprecated. Use report_count_goal and report_count_step instead.

    Include the three photo count rewards from Professor Oak as checks. 
    They are rewarded for having 6, 22, and 40 pictures in your PKMN Report.
    """
    display_name = "[Deprecated] PKMN Report Photo Rewards"
    visibility = Visibility.none


class PokemonReportCountGoal(NamedRange):
    """
    Adds checks for completing PKMN Report count milestones.
    This setting specifies the count at which you'll get the final check.

    If "PKMN Report Count" is one of your Rainbow Cloud unlocks and this option is set to 0, 
    it will be overridden to be the default.
    """
    display_name = "PKMN Report Photo Count Goal"
    default = 40
    range_start = 0
    range_end = 62
    special_range_names = {
        'none': 0,
        'vanilla': default,
        'max': range_end
    }


class PokemonReportCountStep(NamedRange):
    """
    If you have a PKMN Report count goal, specifies the step interval at which your checks are placed.
    For example, if you set your count goal to 50 and this setting to 10, you will have checks at
    10, 20, 30, 40, and 50 pokemon in the PKMN Report
    You will always get a check at your goal regardless of this setting.

    A value of -1 means to use the vanilla report count checks, i.e. 6, 22, and 40.
    """
    display_name = "PKMN Report Photo Count Step"
    default = -1
    range_start = -1
    range_end = 62
    special_range_names = {
        'none': 0,
        'vanilla': default,
        'abundant': 5,
        'common': 10,
        'rare': 20
    }


class DeprecatedPokemonReportTotalScore(Toggle):
    """
    This option is deprecated. Use report_score_goal and report_score_step instead.

    Include the three PKMN Report score checkpoint rewards from Professor Oak as checks. 
    They are rewarded for having a score of 24,000, 72,500, and 130,000 in your PKMN Report.
    """
    display_name = "[Deprecated] PKMN Report Score Rewards"
    visibility = Visibility.none


class PokemonReportScoreGoal(NamedRange):
    """
    Adds checks for completing PKMN Report score milestones.
    This setting specifies the score (in thousands) at which you'll get the final check.
    Hard logic can make these checks _very_ hard.

    For example, setting this to 125 would grant your final check at 125,000.
    Some settings automatically lower this, e.g. normal logic caps this at 200,000.

    If "PKMN Report Score" is one of your Rainbow Cloud unlocks and this option is set to 0, 
    it will be overridden to be the default.
    """
    display_name = "PKMN Report Score Goal"
    default = 130
    range_start = 0
    range_end = 240
    special_range_names = {
        'none': 0,
        'vanilla': default,
        'max': range_end
    }


class PokemonReportScoreStep(NamedRange):
    """
    If you have a PKMN Report score goal, specifies the step interval (in thousands) at which your checks are placed.
    For example, if you set your score goal to 100 and this setting to 20, you will have checks at
    20k, 40k, 60k, 80k, and 100k report score.
    You will always get a check at your goal regardless of this setting.

    A value of -1 means to use the vanilla report score checks, i.e. 24k, 72.5k, and 130k.
    """
    display_name = "PKMN Report Score Step"
    default = -1
    range_start = -1
    range_end = 240
    special_range_names = {
        'none': 0,
        'vanilla': default,
        'abundant': 10,
        'common': 30,
        'rare': 50
    }


class GoalItemNamingScheme(Choice):
    """
    Determines how the goal items are named.

    Generic: All goal items will be called "Pokemon Picture"/"Sign Picture"
    Specific: Items will be labeled to specific locations, e.g. "Pokemon Picture: Charmander"/"Sign Picture: Kingler Rock"
    """
    display_name = "Picture Names"
    default = 0
    option_generic = 0
    option_specific = 1


class FilmCapacityStart(Range):
    """
    Sets the amount of film available at the start of the game.
    """
    display_name = "Starting Film"
    range_start = 1
    range_end = 60
    default = 15


class FilmCapacityStep(Range):
    """
    Sets the amount of film granted by each "Film Capacity Upgrade" item.
    """
    display_name = "Film Upgrade Amount"
    range_start = 1
    range_end = 60
    default = 5


class FilmCapacityCap(Range):
    """
    Sets the maximum amount of film available.
    Making this number very small will increase the length of your playthrough.
    """
    display_name = "Maximum Film"
    range_start = 10
    range_end = 60
    default = 60


class ExtraFilmUpgrades(Range):
    """
    Adds the specified number of extra "Film Capacity Upgrade" items to the item pool.
    """
    display_name = "Extra Film Capacity Upgrades"
    range_start = 0
    range_end = 20
    default = 1


class PhotoScoring(Choice):
    """
    Determines how the photo score bonuses, "Good Technique" and "Multiple PKMN", are unlocked.
    - vanilla: Photo score bonuses are available from the start. "Multiple PKMN" score requires "Good Technique."
    - separate: Photo score bonuses are available from the start. "Multiple PKMN" can be scored *without* "Good Technique."
    - progressive_unlocks: Adds "Progressive Scoring" items that unlock "Good Technique" then "Multiple PKMN."
    - separate_unlocks: Adds items that unlock "Good Technique" and "Multiple PKMN" scoring separately.
    """
    display_name = "Photo Scoring"
    option_vanilla             = 0
    option_separate            = 1
    option_progressive_unlocks = 2
    option_separate_unlocks    = 3
    default = 0


class ExtraPhotoScoringItems(Range):
    """
    Adds the specified number of extra scoring bonus items to the pool, making it more likely
    to unlock "Good Technique" and "Multiple PKMN" bonuses earlier.
    
    If `photo_scoring` is set to `vanilla` or `separate`, this does nothing.
    """
    display_name = "Extra 'Photo Score Bonus' Items"
    range_start = 0
    range_end = 2
    default = 0


class MapFragments(Range):
    """
    Determines the number of items required to unlock a course.
    
    Examples:
    - If set to 1, finding the "Beach" item will unlock the Beach course.
    - If set to 2+, you will need that many "Beach: Map Fragment" items to unlock the Beach course.
    """
    display_name = "Map Fragments"
    range_end = 6
    range_start = 1
    default = 1


class UnlockItemsPerCourse(DefaultOnToggle):
    """
    Unlock the Apple, Pester Ball, and PokeFlute for each level separately, rather than every level at once.
    """
    display_name = "Per-Course Item Unlocks"


class FillerItemNamingScheme(Choice):
    """
    Determines how filler items are named. 

    Simple: all filler items will be called "Bad Picture"
    Flavorful: filler items will have flavorful names, e.g. "Faded Photo of Blastoise"
    """
    display_name = "Filler Item Names"
    default = 1
    option_simple = 0
    option_flavorful = 1


class AppleNamingScheme(Choice):
    """
    Determines what the "Apple-Shaped Pokemon Food" unlock is called in the AP world. Has no impact on gameplay.
    """
    display_name = "'Apple-shaped Pokemon Food' Item Name"
    default = 0
    option_apples = 0
    option_pokemon_food = 1


class PhotoBonusChecks(Choice):
    """
    Determines which photo bonuses to include as checks.
    - technique_and_multiple: adds "Good Technique" and "Multiple Pokemon" photos as checks 
    - technique_only: adds "Good Technique" photos as checks
    - none: only normal photos are checks
    """
    display_name = "Include photo bonuses"
    default = 2
    option_none = 0
    option_technique_only = 1
    option_technique_and_multiple = 2


class SpecialPoses(DefaultOnToggle):
    """
    Include the 11 "Special Pose" photos as checks. The special poses are:
    - Beach:   Surfing Pikachu, Pikachu on a Stump, Gust-Using Pidgey
    - Tunnel:  Pikachu on a Ball
    - Volcano: Fighting Magmar
    - River:   Speed Pikachu
    - Cave:    Balloon Pikachu, Flying Pikachu, Jigglypuff on Stage, Jigglypuff Trio on Stage
    - Valley:  Graveler's Group Dance
    """
    display_name = "Include special poses"


class PokemonSigns(DefaultOnToggle):
    """
    Include the 6 Pokemon Sign photos as checks (requires Pokemon Sign Detector).
    """
    display_name = "Include pokemon signs"


class SecretExits(DefaultOnToggle):
    """
    Include taking each of the 3 Secret Exits (Tunnel, River, and Valley) as checks. 
    """
    display_name = "Include secret exits"


class PoseSanity(Range):
    """
    The number of Pokemon poses to include as checks.
    These are the poses that Oak has a line for, but do not give a "Special Pose" bonus.
    
    Setting this to a high number will make your playthrough much longer. See the Pose FAQ for a guide to each pose.
    Note that some poses are hard/RNG checks, so this number may be adjusted during generation if you do not have those enabled.
    """
    display_name = "Posesanity"
    range_start = 0
    range_end = 141
    default = 0


class DeprecatedIncludeRNGChecks(Toggle):
    """
    This option is deprecated. Please use `include_rng_photos` and/or `include_rng_poses`.
    
    Include the luck-heavy photos as checks. The photos are:
    - [Volcano] Arcanine: Multiple
    - [  River] Cloyster: Multiple and Psyduck: Multiple
    - [ Valley] Magikarp (Valley): Multiple and Dratini: Multiple

    Some regular poses are RNG checks. See the Pose FAQ for a list.
    """
    display_name = "[Deprecated] Include random checks"
    visibility = Visibility.none

class DeprecatedIncludeHardChecks(Toggle):
    """
    This option is deprecated. Please use `include_hard_photos` and/or `include_hard_poses`.
    
    Include the hard photos as checks. They are:
    - [ River] Pikachu (River): Good Technique
    - [  Cave] Zubat (Cave): Multiple, Magikarp (Cave): Wonderful, Balloon Pikachu, and Flying Pikachu
    - [Valley] Staryu: Multiple, Starmie: Multiple, and Goldeen: Good Technique

    Some regular poses are hard checks. See the Pose FAQ for a list.
    """
    display_name = "[Deprecated] Include hard checks"
    visibility = Visibility.none

class IncludeRNGPhotos(Toggle):
    """
    Include the luck-heavy photos as checks. The photos are:
    - [Volcano] Arcanine: Multiple
    - [  River] Cloyster: Multiple and Psyduck: Multiple
    - [ Valley] Magikarp (Valley): Multiple and Dratini: Multiple
    """
    display_name = "Include random photos"


class IncludeRNGPoses(Toggle):
    """
    Include the luck-heavy poses as checks.
    See the Pose FAQ for a list of what poses are considered lucky heavy (tagged "RNG").
    """
    display_name = "Include random poses"


class IncludeHardPhotos(Toggle):
    """
    Include the hard photos as checks. They are:
    - [ River] Pikachu (River): Good Technique
    - [  Cave] Zubat (Cave): Multiple, Magikarp (Cave): Wonderful, Balloon Pikachu, and Flying Pikachu
    - [Valley] Staryu: Multiple, Starmie: Multiple, and Goldeen: Good Technique
    """
    display_name = "Include hard photos"


class IncludeHardPoses(Toggle):
    """
    Include the hard poses as checks.
    See the Pose FAQ for a list of what poses are considered hard (tagged "HARD").
    """
    display_name = "Include hard poses"


class UseHardLogic(Toggle):
    """
    Enable hard logic.
    
    This puts more checks in-logic earlier, with potentially much more difficult requirements. 
    This also makes the PKMN Report score checks *much* more difficult
    Only enable this option if you are experienced and want a challenge.
    """
    display_name = "Hard logic"


class StartWithDashEngine(DefaultOnToggle):
    """
    Start with the Dash Engine.

    This makes up to six more checks available from the beginning.
    """
    display_name = "Start with Dash Engine"


class PressLToStop(Choice):
    """
    Adds the ability to start/stop the Zero-One by pressing L.
    - start_with: start the game with this ability
    - in_item_pool: add the ability to the item pool
    - disabled: default
    """
    display_name = "Press L to start/stop"

    option_start_with   = 0
    option_in_item_pool = 1
    option_disabled     = 2

    default = 0


class DeprecatedPressLToStop(Toggle):
    """
    Deprecated. Use the new option `left_bumper_to_start_stop` instead.
    """
    display_name = "[Deprecated] Press L to start/stop"
    visibility = Visibility.none


class CameraInversion(Choice):
    """
    Choose if the camera controls are Normal or Inverted.
    """
    display_name = "Camera Inversion"

    # DO NOT change these values, they match the values in the ROM
    default = CAMERA_INVERSION_OPTION_NORMAL
    option_inverted = CAMERA_INVERSION_OPTION_INVERTED
    option_normal = CAMERA_INVERSION_OPTION_NORMAL


@dataclass
class PokemonSnapOption(PerGameCommonOptions):
    rainbow_cloud_unlocks: RainbowCloudUnlocks
    good_technique_mew_photo: WonderfulMewRequired
    sign_pictures_required: SignsRequired
    extra_sign_pictures: ExtraSignPictures
    pokemon_pictures_required: PokemonRequired
    extra_pokemon_pictures: ExtraPokemonPictures
    goal_item_names: GoalItemNamingScheme

    photo_scoring: PhotoScoring
    extra_photo_scoring_items: ExtraPhotoScoringItems
    starting_film: FilmCapacityStart
    maximum_film:  FilmCapacityCap
    film_upgrade_amount: FilmCapacityStep
    extra_film_upgrades: ExtraFilmUpgrades
    map_fragments: MapFragments
    per_course_items: UnlockItemsPerCourse
    filler_item_names: FillerItemNamingScheme
    pokemon_food_name: AppleNamingScheme

    photo_bonuses: PhotoBonusChecks
    special_poses: SpecialPoses
    pokemon_signs: PokemonSigns
    secret_exits:  SecretExits
    report_photo_count: DeprecatedPokemonReportPhotoCount
    report_score_total: DeprecatedPokemonReportTotalScore
    report_count_goal: PokemonReportCountGoal
    report_count_step: PokemonReportCountStep
    report_score_goal: PokemonReportScoreGoal
    report_score_step: PokemonReportScoreStep
    posesanity: PoseSanity

    rng_checks:  DeprecatedIncludeRNGChecks
    hard_checks: DeprecatedIncludeHardChecks
    include_rng_photos:  IncludeRNGPhotos
    include_rng_poses:   IncludeRNGPoses
    include_hard_photos: IncludeHardPhotos
    include_hard_poses:  IncludeHardPoses
    hard_logic:          UseHardLogic

    start_with_dash_engine: StartWithDashEngine
    left_bumper_to_start_stop: PressLToStop
    enable_left_bumper_to_start_stop: DeprecatedPressLToStop
    camera_inversion: CameraInversion
    start_inventory_from_pool: StartInventoryPool

pokemon_snap_option_groups = [
    OptionGroup("Goal Settings", [
        RainbowCloudUnlocks,
        WonderfulMewRequired,
        SignsRequired,
        ExtraSignPictures,
        PokemonRequired,
        ExtraPokemonPictures,
        GoalItemNamingScheme,
        PokemonReportCountGoal,
        PokemonReportCountStep,
        PokemonReportScoreGoal,
        PokemonReportScoreStep,
    ]),
    OptionGroup("Items", [
        PhotoScoring,
        ExtraPhotoScoringItems,
        FilmCapacityStart,
        FilmCapacityCap,
        FilmCapacityStep,
        ExtraFilmUpgrades,
        MapFragments,
        UnlockItemsPerCourse,
        FillerItemNamingScheme,
        AppleNamingScheme,
    ]),
    OptionGroup("Checks - Categories", [
        PhotoBonusChecks,
        SpecialPoses,
        PokemonSigns,
        SecretExits,
        PoseSanity,
    ]),
    OptionGroup("Checks - Difficulty Settings", [
        IncludeRNGPhotos,
        IncludeRNGPoses,
        IncludeHardPhotos,
        IncludeHardPoses,
        UseHardLogic,
    ]),
    OptionGroup("Quality Of Life", [
        StartWithDashEngine,
        PressLToStop,
        CameraInversion,
    ]),
]