from Options import Toggle, Range, Choice, ItemSet, OptionSet, PerGameCommonOptions, OptionGroup, FreeText, Visibility, OptionCounter, DefaultOnToggle
from dataclasses import dataclass
from .RiftCollections import RotNCollections

class DLCMusicPacks(OptionSet):
    """
    Choose which DLC Packs will be included in the pool of chooseable songs.
    Both individual songs and dlc pack names work.

    Current DLC Pack Groups: ["All", "Celeste", "Pizza Tower", "Hatsune Miku", "Hololive", "Everhood", "Monstercat", "Shovel Knight", 
                              "Friday Night Funkin'", "VA-11 HALL-A", "Undertale", "Volume 2", "K/DA", "Omega Strikers", "Hatsune Miku 2",
                              "Mystery Skulls", "Hololive 2"]
    """
    display_name = "DLC Packs"
    valid_keys = [dlc for dlc in RotNCollections.DLC]

class StartingSongs(Range):
    """The number of songs that will be unlocked from the start"""
    range_start = 3
    range_end = 10
    default = 5
    display_name = "Starting Song Count"

class AdditionalSongs(Range):
    """The total number of songs that will be placed in the randomization pool.
    - This does not count any starting songs or the goal song.
    - The final song count may be lower due to other settings.
    """
    range_start = 15
    range_end = 2000
    default = 30
    display_name = "Additional Song Count"

class DuplicateSongPercentage(Range):
    """
    Percentage of duplicate songs to place in remaining filler slots.
    Duplicate songs are considered Useful and thus out of logic.
    """
    range_start = 0
    range_end = 100
    default = 20
    display_name = "Duplicate Song Percentage"

class IncludeRemixMode(Toggle):
    """
    Adds remix mode songs as separate items and locations. When off, both normal and remix mode unlocks are the same. 
    """
    display_name = "Include Remix Mode"

class IncludeMinigames(Choice):
    """
    Adds minigames to the song pool.
    Split allows medium and hard variants to be shuffled separately.
    """
    display_name = "Include Minigames"
    option_false = 0
    option_true = 1
    option_Split = 2

class IncludeBossBattles(Choice):
    """
    Add boss battles to the song pool
    Split allows medium and hard variants to be shuffled separately.
    """
    display_name = "Include Boss Battles"
    option_false = 0
    option_true = 1
    option_Split = 2

class DifficultyOption(OptionSet):
    """
    Determines what difficulties to be selected for song filtering (Rhythm Rifts only)
    This setting will not force you to play on any of the selected difficulties and intened to be used with the following intensity settings
    """
    display_name = "Difficulty Selection"
    default = ["Easy", "Medium", "Hard", "Impossible"]
    valid_keys = ["Easy", "Medium", "Hard", "Impossible"]

class MinIntensity(Range):
    """ 
    Ensures chosen rhythm rift will have a chart with an intensity value higher than this value (Rhythm Rifts only)
    Note: Highest intensity song in vanilla is 30
    """
    range_start = 1
    range_end = 40
    default = 1
    display_name = "Minimum Intensity"

class MaxIntensity(Range):
    """
    Ensures chosen rhythm rift will have a chart with an intensity value lower than this value (Rhythm Rifts only)
    Note: Highest intensity song in vanilla is 30
    """
    range_start = 1
    range_end = 40
    default = 40
    display_name = "Maximum Intensity"

class StartingHealth(Range):
    """
    Sets starting max health [1-10].
    Only applicable to Rhythm/Remix Rifts
    """
    range_start = 1
    range_end = 10
    default = 10
    display_name = "Starting Health"

class MaxHealth(Range):
    """
    Sets maximum possible health to achieve from Max Health Increasing items.
    Does nothing if equal to starting health.
    """
    range_start = 1
    range_end = 20
    default = 10
    display_name = "Maximum Health"

class RequireHealth(DefaultOnToggle):
    """
    Makes health upgrades required for harder songs.
    Intensity rating is based on the lowest intensity chart within your selected intensity ranges and difficulty choices.
    Only applicable to Rhythm/Remix Rifts
    """
    display_name = "Require Health"

class GradeNeeded(Choice):
    """
    Minimum Grade required on song completion to send a check
    """
    display_name = "Grade Needed"
    option_Any = 0
    option_C = 1
    option_B = 2
    option_A = 3
    option_S = 4
    option_S_Plus = 5
    default = 0
    
class FullComboNeeded(Toggle):
    """
    Requires a full combo on song completion to send a check
    """
    display_name = "Full Combo Needed"

class GoalCondition(Choice):
    """
    Sets requirements needed to unlock your goal song.
    Diamonds: Adds diamond items to the pool, goal song is unlocked once a certain percentage of them are obtained.
    Song Clears: Complete a set percentage of your total songs.  (Note: this is based on location clears, not recomended if playing with !collect enabled)
    """
    display_name = "Goal Song Unlock Condition"
    option_diamonds = 0
    option_song_clears = 1
    option_both = 2

class DiamondCountPercentage(Range):
    """
    Percentage of filler item to be replaced with diamonds.
    Ignored if Goal Song Unlock Condition is set to `song_clears`
    """
    range_start = 50
    range_end = 100
    default = 80
    display_name = "Total Diamond Percentage"

class DiamondWinPercentage(Range):
    """
    The percentage of diamonds in the item pool that are needed to unlock the goal song.
    Ignored if Goal Song Unlock Condition is set to `song_clears`
    """
    range_start = 50
    range_end = 100
    default = 80
    display_name = "Diamond Goal Percentage"

class SongClearPercentage(Range):
    """
    The percentage of song clears needed to unlock the goal song
    Ignored if Goal Song Unlock Condition is set to `diamonds`"""
    range_start = 50
    range_end = 100
    default = 80
    display_name = "Song Clear Percentage"

class IncludeSongsPercentage(Range):
    """
    Percentage chance for songs in the included list to be chosen.
    """
    range_start = 0
    range_end = 100
    default = 100
    display_name = "Include Songs Percentage"

class IncludeSongs(ItemSet):
    """
    These songs will be guaranteed* to show up within the seed.
    - You must have the DLC or respective game mode enabled for these songs to actually be picked.
    - Difficulty options will affect these songs.
    - *Changing Include Songs Percentage from 100% will make it no longer guarenteed.
    """
    verify_item_name = True
    display_name = "Include Songs"


class ExcludeSongs(ItemSet):
    """
    These songs will be guaranteed to not show up within the seed.
    
    Note: Does not affect songs within the "Include Songs" list.
    """
    verify_item_name = True
    display_name = "Exclude Songs"

class GoalSongPool(ItemSet):
    """
    Songs listed here will randomly chosen to be the final song.
    If empty, the goal song will be chosen randomly from all included songs.
    """
    verify_item_name = True
    display_name = "Goal Song Pool"

class ModData(FreeText):
    """
    Experimental: Custom songs to add to the pool.  If you want to use this, ppen the custom songs menu
    with the mod active and paste the contents of the /Output/CustomSongs.json file here.

    Note: Any songs with intensity ratings outside of the range -1 - 40 will be automatically changed to fit this range
    If this is an issue, exclude them instead
    """
    default = ''
    visibility = Visibility.simple_ui | Visibility.template | Visibility.complex_ui

class FillerPool(OptionCounter):
    """
    Set weight distribution for filler items.
    """
    display_name = "Filler Weight"
    valid_keys = RotNCollections.filler_weights.keys()
    min = 0
    max = 100
    default = RotNCollections.filler_weights

class TrapPercentage(Range):
    """
    Set percentange of filler pool to be replaced with traps.
    """
    display_name = "Trap Percentage"
    range_start = 0
    range_end = 100
    default = 0

class TrapPool(OptionCounter):
    """
    Set weight distribution for trap items.
    """
    display_name = "Trap Weight"
    valid_keys = RotNCollections.trap_weights.keys()
    min = 0
    max = 100
    default = RotNCollections.trap_weights

rotn_option_groups = [
    OptionGroup("Game Length Settings", [
        GoalCondition,
        DiamondCountPercentage,
        DiamondWinPercentage,
        SongClearPercentage,
        StartingSongs,
        AdditionalSongs,
        DuplicateSongPercentage,
    ]),
    OptionGroup("Song Choice Settings", [
        DLCMusicPacks,
        IncludeRemixMode,
        IncludeBossBattles,
        IncludeMinigames,
        IncludeSongsPercentage,
        IncludeSongs,
        ExcludeSongs,
        GoalSongPool,
        ModData,
    ]),
    OptionGroup("Difficulty Filtering Settings", [
        StartingHealth,
        MaxHealth,
        RequireHealth,
        DifficultyOption,
        MinIntensity,
        MaxIntensity,
    ]),
    OptionGroup("Difficulty Modifiers", [
        GradeNeeded,
        FullComboNeeded,
    ]),
    OptionGroup("Item Pool", [
        FillerPool,
        TrapPercentage,
        TrapPool,
    ]),
]

@dataclass
class RotNOptions(PerGameCommonOptions):
    dlc_songs: DLCMusicPacks
    starting_song_count: StartingSongs
    additional_song_count: AdditionalSongs
    duplicate_song_percentage: DuplicateSongPercentage
    include_remix: IncludeRemixMode
    include_minigames: IncludeMinigames
    include_boss_battle: IncludeBossBattles
    difficulty_option: DifficultyOption
    min_intensity: MinIntensity
    max_intensity: MaxIntensity
    starting_health: StartingHealth
    max_health: MaxHealth
    require_health: RequireHealth
    grade_needed: GradeNeeded
    full_combo_needed: FullComboNeeded
    diamond_count_percentage: DiamondCountPercentage
    diamond_win_percentage: DiamondWinPercentage
    include_songs_percentage: IncludeSongsPercentage
    include_songs: IncludeSongs
    exclude_songs: ExcludeSongs
    goal_song_pool: GoalSongPool
    rotn_mod_data: ModData
    filler_weights: FillerPool
    trap_percentage: TrapPercentage
    trap_weights: TrapPool
    goal_condition: GoalCondition
    song_clear_percentage: SongClearPercentage