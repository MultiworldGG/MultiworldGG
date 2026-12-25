from Options import DeathLink, OptionCounter, OptionGroup, Range, Toggle
from dataclasses import dataclass

from Options import PerGameCommonOptions, Range, Choice, Removed
from schema import Schema, Optional

class AmountOfGrass(Range):
    """In this randomizer, your goal is to collect enough grass and go to the final platform.
    This option sets the total amount of grass in the game. Remaining items become flower filler items."""
    display_name = "Amount Of Grass"
    default = 100
    range_start = 10
    range_end = 160
    
class RequiredGrassPercentage(Range):
    """This options sets the percentage of grass you need in order to win when you go to the final platform.
    0 means you don't need any grass at all and just need to find the final platform.
    Note: choosing max grass and 100% required may lead to some FillErrors in solo games."""
    display_name = "Required Grass Percentage"
    default = 70
    range_start = 0
    range_end = 100
    
class Goal(Choice):
    """
    Sets which button or platform is the goal that needs to be reached to win the game.
    You can choose the following:
    - Button 31-1: the goal from the original, the golden button!
    - Button 1-1: the first button in the game.
    - random_known_button: a random button. The UI will show you which button it is.
    - random_unknown_button: a random button. The UI will NOT show you which button it is until pressed.
    - Platform 1-5: right next to the starting platform
    - Platform 21-1: easy to reach platform in Cluster 21 (bottom-left)
    - Platform 29-2: epic high platform in Cluster 29 for which you need Cluster 25 and jumppads (top-left)
    - random_known_platform: randomly chosen platform. The UI will show you which platform it is.
    - random_unknown_platform: randomly chosen platform. The UI will NOT show you which platform it is until you jump on it.
    - random_known: a random button or platform. The UI will show you which one it is.
    - random_unknown: a random button or platform. The UI will NOT show you which one it is.
    Note: if you choose an unknown goal, you can !hint Goal Location and it will tell you the location.
    """
    display_name = "Goal"
    option_button_31_1 = 0
    option_button_1_1 = 1
    option_random_known_button = 2
    option_random_unknown_button = 3
    option_platform_1_5 = 4
    option_platform_21_1 = 5
    option_platform_29_2 = 6
    option_random_known_platform = 7
    option_random_unknown_platform = 8
    option_random_known = 9
    option_random_unknown = 10
    default = 0

class Cubes(Choice):
    """
    Cubes are also location checks in the main gamemode! This option determines when you can collect cubes.
    Always: cubes are always collectable (they are red).
    Red Cubes Bag: you need to find the Red Cubes Bag item first to be able to collect cubes.
    Never: there are no cubes at all in your game (and they are not location checks).
    """
    display_name = "Cubes"
    option_always = 0
    option_red_cubes_bag = 1
    option_never = 9
    default = 1

class ExtraCubes(Choice):
    """
    This option adds extra cubes throughout the main game (above water).
    For some you need Pipes (some are *in* pipes), Jump Pads or Swim.
    Always: extra cubes are always collectable (they are green).
    Red Cubes Bag: you need to find the Red Cubes Bag item first to be able to collect extra cubes.
    Green Cubes Bag: you need to find the Green Cubes Bag item first to be able to collect extra cubes.
    Never: there are no extra cubes at all in your game.
    """
    display_name = "Extra Cubes"
    option_always = 0
    option_red_cubes_bag = 1
    option_green_cubes_bag = 2
    option_never = 9
    default = 2

class NumberOfMinigames(Range):
    """
    Refunct allows for adding several minigames to your game, which you have to unlock first.
    This options sets how many minigames are included in the game.
    Set this to -1 if you want all minigames. This even includes minigames not in your yaml, but excludes minigames with likeliness 0.
    Set this to 0 if you don't want any minigames.
    Another option allows you to tweak how likely each minigame is to be included, but the default is probably OK!
    """
    display_name = "Number of Minigames"
    default = 8
    range_start = -1
    range_end = 20
    
class NerfMinigameChecks(Toggle):
    """
    Most minigames have a lot of checks (~37).
    If this option is *on*, flowers will be forced into the minigames, so that only 10 items per minigame are not necessarily flowers.
    With the option *off*, all items in the minigames are actual checks.
    """
    display_name = "Nerf Minigame Checks"
    default = False
    

class NumberOfUnlocksPerMinigame(Range):
    """
    Each minigame needs to be unlocked first by finding its unlock item in the main game.
    This option sets how many unlock items of each minigame are there in the main game.
    Just one unlock item is enough to play, so having more than one makes it more likely that you can play that minigame.
    """
    display_name = "Number of Unlocks per Minigame"
    default = 1
    range_start = 1
    range_end = 2


class ObjectRando(Choice):
    """
    The Object Rando (OR) gamemode starts you out in a world with only the starting platform.
    Collect "Object Rando Objects" to make a path towards platforms and cubes.
    Every platform is worth 1 point, every cube is worth 5.
    Reach certain scores to get your checks. There are 50 checks.

    No - Object Rando is not included
    Isolated - There is one OR unlock item in the multiworld that unlocks the minigame and from there you can beat the entire gamemode in one go.
    Shuffled - 15 OR unlocks item are shuffled in the multiworld. With every item you can get checks, and if you have 10 you can beat the gamemode.
    """

    display_name = "Object Rando"
    option_no = 0
    option_isolated = 1
    option_shuffled = 2
    default = 2


class MinigamesLikeliness(OptionCounter):
    """
    Refunct allows for adding several minigames to your game, which each have their own items and locations.
    You can switch between Move Rando (main game) and the minigames in the Archipelago menu in-game.
    This setting determines the likeliness of each minigame to be included.
    The default settings are tweaked already so that the "better" minigames are more likely to appear.
    You can set the likeliness of a minigame to 0 and it will never appear. 
    
    Vanilla Minigame:
    Adding this minigame will let you play the original vanilla refunct game, once you unlock it.
    You have all your abilities and every button is a check.
     
    Seeker Minigame:
    Adding this minigame will let you search for 10 platforms that are not grassified yet, once you unlock it.
    You have all your abilities and jumping on empty platforms will give you checks.
     
    Button Galore Minigame:
    This minigame spawns you in a game with all plaforms already there.
    And you just press every button that there is for a check.
    
    OG Randomizer Minigame:
    This is where it all started, you'll get to play the very first Refunct randomizer.
    Hitting a button triggers a random platform to appear somewhere in the level, and it gives a check!
    
    Block Brawl Minigame:
    A randomly generated arena of blocks appears, and your goal is to get the cubes within them.
    There are four colors of cubes, each has to be unlocked separately.
    The number of checks are 5, 20, 45 and 80 in total if you have 1, 2, 3 or 4 colors unlocked respectively.
    The more blocks you pick up in one go, the more points you get. Score points to get checks!
    Hitting New Game will reshuffle the blocks and cubes but you will keep your points.
    There is no guarantee cubes are reachable so reset as needed.
    
    Climb Minigames:
    There are different Climb minigames that you can play: Line, Spiral, Chaos and Narrow.
    You will have to climb up 100 meters of randomly placed platforms, and you get checks for every 10 meters climbed.
    Each minigame has a slightly different pattern of platform placements.
    These gamemodes might need some skill and patience (which is why they are off by default) :)
    
    Block Blub Minigame:
    This is the underwater version of Block Brawl!
    This is much easier and shorter than Block Brawl, it still has four color of cubes, but only 32 checks in total.
    
    Refunct Mountain Minigame:
    The vanilla game, except there's no wall jump, ledge grab, lifts and pipes.
    Instead, there is a dash! Press the buttons for checks.
    PRESS E TO DASH, YOU (CURRENTLY) CANNOT REBIND THIS IN-GAME (which is why it's off by default)
    Tip: use steam controller settings to map dash to a button of your choice.
    
    Rando Mountain Minigame:
    Randomized button order in a world with *only* jump and dash (no swim or anything else).
    Press the buttons for checks.
    PRESS E TO DASH, YOU (CURRENTLY) CANNOT REBIND THIS IN-GAME (which is why it's off by default)
    Tip: use steam controller settings to map dash to a button of your choice.
    
    Funny Bridge Game Minigame:
    Based on the Glass Bridge game from Squid Game.
    Five pairs of platforms appear, but only one of each pair is real.
    Are you lucky enough to beat the game?
    This minigame has one check :)
    
    Clique:
    Based on Archipelago game "Clique". Hard-mode!
    There is one free item in this minigame. Once the "button activation" item is found, 
    you can press the button for another check.
    
    Custom Minigame:
    You can now play custom maps as part of archipelago! Every button you press is a check.
    Download *any* custom map you want, you can find them pinned in the archipelago-refunct post/thread.
    Put the custom map in the correct folder (open the mod, press CTRL+SHIFT+M, "Open Maps Folder").
    And then when starting the minigame, choose the map you want to play!
    
    Defunct Minigame:
    All the platforms are there already, pressing buttons sinks them.
    Goal: sink the entire game D:
    
    Defunct Rando Minigame:
    Defunct Minigame but randomized. Three buttons light up at a time.
    Keep pressing them until the entire game is gone D:
    
    Relocate Minigame:
    You see a picture on screen, recreate it perfectly and press T for 2 checks. There are 3 photos.
    
    Memory of a Bird Minigame:
    You start in the sky with 3 buttons activated. Remember them carefully, because once on the ground,
    you have to hit exactly those 3 buttons for 3 checks.
    
    Trollfunct Minigame:
    Just a normal minigame where you have to hit 10 buttons, nothing special here.
    I've made sure it is possible to be completed. I mean why wouldn't it be haha
    """
   
    display_name = "Likeliness of minigames"
    # all keys must be present and values must be integers >= 0
    schema = Schema({
        Optional("Vanilla Minigame"): int,
        Optional("Seeker Minigame"): int,
        Optional("Button Galore Minigame"): int,
        Optional("OG Randomizer Minigame"): int,
        Optional("Block Brawl Minigame"): int,
        Optional("Climb Line Minigame"): int,
        Optional("Climb Spiral Minigame"): int,
        Optional("Climb Chaos Minigame"): int,
        Optional("Climb Narrow Minigame"): int,
        Optional("Block Blub Minigame"): int,
        Optional("Refunct Mountain Minigame"): int,
        Optional("Rando Mountain Minigame"): int,
        Optional("Funny Bridge Game Minigame"): int,
        Optional("Clique"): int,
        Optional("Custom Minigame"): int,
        Optional("Defunct Minigame"): int,
        Optional("Defunct Rando Minigame"): int,
        Optional("Relocate Minigame"): int,
        Optional("Memory of a Bird Minigame"): int,
        Optional("Trollfunct Minigame"): int,
    })
    min = 0
    default = {
        "Vanilla Minigame": 2,
        "Seeker Minigame": 2,
        "Button Galore Minigame": 2,
        "OG Randomizer Minigame": 5,
        "Block Brawl Minigame": 5,
        "Climb Line Minigame": 1,
        "Climb Spiral Minigame": 1,
        "Climb Chaos Minigame": 1,
        "Climb Narrow Minigame": 1,
        "Block Blub Minigame": 3,
        "Refunct Mountain Minigame": 2,
        "Rando Mountain Minigame": 5,
        "Funny Bridge Game Minigame": 1,
        "Clique": 1,
        "Custom Minigame": 1,
        "Defunct Minigame": 2,
        "Defunct Rando Minigame": 4,
        "Relocate Minigame": 4,
        "Memory of a Bird Minigame": 1,
        "Trollfunct Minigame": 1,
    }
    


class EffectsAndTraps(OptionCounter):
    """
    Refunct has many effect- and trap items. This option will replace flowers by them.
    This option determines the amount each of them is added.
    An effect is usually just a pretty visual effect.
    A trap will affect the gameplay a bit more.
    Don't worry if you put too many, 
    """
   
    display_name = "Effects and Traps"
    # all keys must be present and values must be integers >= 0
    schema = Schema({
        "Dark Skies": int,
        "No Skylight": int,
        "Starry Sky": int,
        "Red Sky": int,
        "Hurricane": int,
        "Slo-mo Trap": int,
        "Fast-mo Trap": int,
        "Blurrrgh Trap": int,
        "Ascend Trap": int,
        "Depthless Trap": int,
    })
    min = 0
    default = {
        "Dark Skies": 3,
        "No Skylight": 3,
        "Starry Sky": 3,
        "Red Sky": 3,
        "Hurricane": 3,
        "Slo-mo Trap": 1,
        "Fast-mo Trap": 1,
        "Blurrrgh Trap": 1,
        "Ascend Trap": 1,
        "Depthless Trap": 1,
    }
    
    
class RenameFlowers(Choice):
    """
    This option changes "Flower" to names of actual flowers such as "Rose" and "Tulip".
    You can choose between the English or the Latin names of the flowers.
    """
    display_name = "Replace Flowers by Actual Flowers"
    option_none = 0
    option_english = 1
    option_latin = 2
    option_both = 3
    default = 0

class RenameGrass(Choice):
    """
    This option changes "Grass" to names of actual grass types such as "Fine fescue" and "Kentucky bluegrass".
    You can choose between the English or the Latin names of the grass types.
    """
    display_name = "Replace Grass by Actual Grass"
    option_none = 0
    option_english = 1
    option_latin = 2
    option_both = 3
    default = 0
    
class SeeOtherPlayers(Range):
    """
    When other players have this on too, you can see them walking around in your world!
    This option is the number of other players you can see. 0 means it is off.
    You can probably just pick a large number, but the game might lag if you pick too many.
    Don't worry, you can change this setting in-game too!
    """
    display_name = "See Other Players"
    default = 0
    range_start = 0
    range_end = 100
    
    
@dataclass
class RefunctOptions(PerGameCommonOptions):
    required_grass: Removed
    amount_of_grass: AmountOfGrass
    required_grass_percentage: RequiredGrassPercentage
    goal: Goal
    
    cubes: Cubes
    extra_cubes: ExtraCubes
    
    object_rando: ObjectRando
    number_of_minigames: NumberOfMinigames
    nerf_minigame_checks: NerfMinigameChecks
    number_of_unlocks_per_minigame: NumberOfUnlocksPerMinigame
    minigames_likeliness: MinigamesLikeliness
    # just_clique: JustClique
    
    see_other_players: SeeOtherPlayers
    
    effects_and_traps: EffectsAndTraps
    rename_grass: RenameGrass
    rename_flowers: RenameFlowers
    death_link: DeathLink

refunct_option_groups = [
    OptionGroup("Grass and Goal",
        [
            AmountOfGrass,
            RequiredGrassPercentage,
            Goal,
        ],
    ),
    OptionGroup(
        "Cubes",
        [
            Cubes,
            ExtraCubes,
        ],
    ),
    OptionGroup(
        "Objects & Minigames",
        [
            ObjectRando,
            NumberOfMinigames,
            NerfMinigameChecks,
            NumberOfUnlocksPerMinigame,
            MinigamesLikeliness,
            # JustClique,
        ],
    ),
    OptionGroup(
        "See Other Players",
        [
            SeeOtherPlayers,
        ]
    ),
    OptionGroup(
        "Fillers, Traps and Deathlink",
        [
            EffectsAndTraps,
            RenameGrass,
            RenameFlowers,
            DeathLink,
        ],
    ),
]