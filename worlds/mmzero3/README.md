# Mega Man Zero 3 Archipelago

Thank you for checking out my project! Here you will find my development of a custom Archipelago World for Mega Man Zero 3 on the GBA. You should probably read everything here so you know what to expect before playing!

This world also optionally adds all content from Mega Man Zero 2, read more about that below!

There's a PopTracker pack for this world made by ambibii. [Get it here!](https://github.com/ambibii/mmz3-poptracker/releases/latest)

<div align="center">
<img width="800" height="296" alt="logo" src="https://github.com/user-attachments/assets/0954b2d4-f197-4c53-8bff-699af4b382a5" />
</div>

## General Information (IMPORTANT)
- **Locations:** All 180 secret disks, stage clears, an A+ rank clear in each of the 15 stages, the nine armor chips, both sub tanks, Cerveau's Recoil Rod and Shield Boomerang, and eleven miniboss fights. Optionally 10 extra life pickups, 82 itemsanity items, a configurable number of shop slots, and the legacy stages' checks.
- **Item pool:** 180 secret disks, four weapons as progressive upgrade unlocks, nine armor chips, twelve EX Skills, two sub tanks, fifteen stage access items and two Story Progress items. `legacy_stages` adds the Chain Rod, Zero 2's nine forms and the stage access items. E-Crystal pickups and optional traps are filler.
- There's a modified mission select screen, which allows you to select from any level as long as you have its access item.
  - Boss portraits are in groups of four like in vanilla, but now you can tab between the pages with left and right on the d-pad (the shoulder buttons work too).
  - Hovering a level tells you how many of its secret disks, items, 1-UPs, and bosses you have found, as well as your best rank achieved.
  - Picking a level you have already beaten asks you how you want to replay it. EXPLORE is the vanilla revisit for picking up disks you missed. RETRY MISSION plays the level as a regular mission again, so the boss is back and you get another attempt at the A rank check.
- To beat the game, clear the Abandoned Research Laboratory. It won't open until you have cleared a configurable percent of the other stages (default: all) AND you are holding a configurable percent of the secret disks (default: 67%, which is 120)
- Later NPC conversations, and the checks attached to them, are gated behind the two Story Progress items.
- EX Skills are awarded based on your score on the level you just completed, rather than on your average score going into that level. (Yes, that's how they worked in the vanilla game). Your global rank score is calculated based on your average of all of your highest scores on completed levels.
- `legacy_stages` adds all stages from Mega Man Zero 2, as well as the Chain Rod and Zero 2's forms. Can either shuffle the stages into the Zero 3 stages, or add them all on top. Requires a Zero 2 USA ROM to patch.

## Weapon Progression

Each of the four weapons is a progressive item. For example, the item pool holds several copies of "Progressive Z-Saber", and every copy you receive moves that weapon one step up its upgrade path. This feature works very similar to the weapon XP system from Zero 1 and 2.

The first copy sends you the weapon itself, the ones after it unlock that weapon's abilities, and the last three are attack power boosts (ripped from the E-Reader cards).

The upgrade progress is shown in game as stars in the pause menu, like in Zero 1 and 2.

| Weapon | Progressive Upgrades |
| --- | --- |
| Buster | weapon, semi charge, full charge, damage (+1, +2, +3) |
| Z-Saber | weapon, 2nd slash, 3rd slash, charged slash, damage (+1, +2, +3) |
| Recoil Rod | weapon, charged rod,  damage (+1, +2, +3) |
| Shield Boomerang | weapon, charged throw,  damage (+1, +2, +3) |
| Chain Rod (with `legacy_stages`) | weapon, charged spin, damage (+1, +2, +3) |

Note: Anything you list in `starting_weapons`  begins at step 1. You will still have to collect the progressive items in order to upgrade it.

## Legacy Stages
With `legacy_stages` on, your seed also gets all sixteen stages from Mega Man Zero 2, along with the Chain Rod as a fifth weapon and Zero 2's forms as items and locations. `all` adds them on top of Zero 3's for 32 stages, and `shuffle` swaps some of them in for Zero 3's stages.

Requires a Mega Man Zero 2 US ROM in order to pull the necessary data.

The enemy randomizer is not implemented in the Zero 2 stages yet.

### Zero 2's Forms
To equip a form you have received, open the pause menu and select the Zero spinning figure in the middle.

The effects from the forms have been slightly modified from their Zero 2 versions. They now also provide stat bonuses based on their stars, in addition to their normal bonuses.

| Form | Effect |
|---|---|
| Energy | Enemies drop much more items. The Buster is slightly stronger, but only 2 shots can exist on screen (down from 3). Movement speed decreased slightly. The 3-hit Saber combo is much slower, but deals the same damage. |
| Erase | Saber slashes and thrown shields erase bullets. Take slightly less damage. One slash instead of a combo. |
| Defense | Takes 2/3 damage with no knockback. The shield boomerang deals more damage, the Saber does much less damage. |
| Rise | The third Saber slash is a quicker, stronger rising slash. Movement speed slightly increased. |
| Power | Saber combo replaced with a slow Saber slash that hits hard. Other weapons are slightly stronger too. Movement speed slightly decreased. |
| Active | Jumping and dashing Saber attacks can spin. Movement speed greatly increased. One slash instead of a combo. |
| X | Much stronger Buster with 4 shots on screen. Movement speed slightly increased. One slash instead of a combo. |
| Proto | Every weapon deals more damage, but Zero takes double damage and only the Shield Boomerang can be charged. One slash instead of a combo. |
| Ultimate | Every weapon is a bit stronger, takes slightly less damage, and movement speed slightly increased. Charged attacks can be performed without charge using button commands. |

The Ultimate Form's commands (facing right) are:

| Weapon | Command | Attack |
|---|---|---|
| Buster | ↓↘→ | Half charge  |
| Buster | ↓↘→↓↘→ | Full charge  |
| Z-Saber | →↘↓ | Charged slash |
| Recoil Rod | ↓↘→ | Charged thrust |
| Recoil Rod | →↗↑ | Charged thrust upward |
| Recoil Rod | →↘↓ | Charged thrust downward (Rod jump) |
| Shield Boomerang | ↓↘→ | Charged throw |
| Chain Rod | →↘↓ | Charged spin |

Every form except Ultimate is also a location. The challenges are based on the ones from Zero 2. Unlike in Zero 2, you don't need to do them all in one level.

| Location | Unlock requirements |
|---|---|
| Energy Form | Pick up 25 life capsules |
| Erase Form | Block 30 enemy bullets with the Shield Boomerang |
| Defense Form | Kill 20 enemies with a thrown Shield Boomerang |
| Rise Form | Kill 10 enemies with a mid-air Saber slash |
| Power Form | Pull with the Chain Rod 30 times |
| Active Form | Kill 20 enemies with a dashing Saber slash |
| X Form | Kill 50 enemies with the Buster |
| Proto Form | Clear Yggdrasil (only included if your seed contains the stage) |

## Cerveau Shop
Cerveau now has a shop, visit it by pressing L or R on his secret disk analysis screen. Items are purchasable by using e-Crystals. Press SELECT on an unbought item to send a hint for it. Prices and amount of items are configurable using YAML options.

## Quality of Life Stuff
- All skippable cutscenes are skippable by default.
- You can leave any level at any time.
- Pressing SELECT during gameplay does one thing of your choosing. By default it swaps sub weapons, configurable by an option.
- When Archipelago gives you an item, a small icon pops up over Zero's head with a unique icon displayed for each item, and for a secret disk the game's own message box describes it along the bottom of the screen.
- Collecting certain lore related secret disks will simultaneously unlock a random e-Reader graphical change. A full list can be seen [here](https://tcrf.net/Mega_Man_Zero_3/e-Reader_Functions).
- Your player rank is based on the average of your best clear in each stage.
- Pressing select on the secret disk analysis screen will open all of the disks that you own.

## Options
- `required_secret_disks`:  
  The percentage of the 180 secret disks you need to be holding before the final stage will open. Default is 80%, which is 144 disks.

- `required_stage_clears`:  
  The percentage of the other stages you need to clear before the final stage will open. Default is 80%.

- `final_stage_rank`:  
  The rank you must get on clearing a stage in order to count toward opening the final stage. Default is F, which means any clear will count.

- `ex_skill_rank`:\
  The rank you must get on clearing a stage in order to send that stage's EX Skill check (the "A+ Rank Clear" locations). Default is A, matching vanilla. Set to F to get the check on any clear. The fusion elf that increases your rank works to unlock that check on one stage too!

- `starting_weapons`:  
  Which of the four you begin with. To give all, use `starting_weapons: ['Buster', 'Z-Saber', 'Recoil Rod', 'Shield Boomerang']` 

- `extra_life_sanity`:  
  Static 1-UP pickups added as location checks: 10 in Zero 3 stages, and 22 in Zero 2. On by default.

- `itemsanity`:  
  Static life capsules and E-Crystals added as location checks: 82 in Zero 3 stages and 151 in Zero 2.

- `select_button`:  
  The select button's functionality. Choose between Cycling the sub weapon (default), the main weapon, the head, body or foot chip, or use the fullest subtank.

- `weapon_damage_upgrades`:  
  On by default. Off, the last three steps of each progressive weapon (the damage increases) do nothing when received. The items stay in the pool.

- `cyber_elves`:  
  Modifications to Cyber Elf usage. Satellite elves remain unmodified.

  - Vanilla: Unmodified Vanilla.
  - No Penalty: Fusing an elf does not affect rank.
  - Auto: Every passive elf received via disk is automatically opened and applied. Does not affect rank. Gives the game a nice sense of progression, but makes it a lot easier.

- `infinite_lives`:  
  Infinite Lives.

- `attack_mode_b`:\
  Start a new game with the attack mode set to Type B instead of Type A. Saves you several seconds at the start of a run.

- `double_tap_dash`:\
  Disable to remove double tapping to dash, leaving you to only dash with the dash button. On by default, as in the vanilla game.

- `air_spin_slash`:\
  Changes how the spinning slash from cyber elf Malthas (Disk 066) is performed: holding up while air slashing (vanilla), every air slash as in Zero 1 and 2, or pressing attack again during an air slash as in ZX.

- `randomize_enemies`:  
    Randomize each enemy spawn location. Also includes the spawning of mettaurs and Battle Network enemies!
    If an enemy is randomized into a position where the occupant in the vanilla game would have more health, then multiple enemies would be set to spawn there.
    So expect a lot of chaos!
    WARNING: VERY EARLY WORK IN PROGRESS. DO NOT TAKE INTO BIG MULTIWORLDS! See the "Known bugs" part of the readme for more information!

- `enemy_difficulty`:
    Only applies if `randomize_enemies` is enabled. Higher difficulties put more enemies in the spot for one, based off of the health of the spot being replaced.
    
    Minimal: Tries to match enemy placements by health. If a less health enemy replaces one with more health, place multiple copies at that location.
    Chaos: Places multiple enemies around every spawnpoint regardless of HP or enemy type. Leads to many more enemies per stage. Developer's choice!
    Insanity: Places as many enemies as possible. Tries to place enemies with higher HP size first. Expect many shield enemies in tight quarters. Good luck!

- `enemy_disk_markers`:
    Show a small Archipelago logo above enemies that can drop disks.
    Recommended with enemy randomizer!

- `trap_percentage`:  
  The percentage of filler items replaced with traps. Default 0. `enabled_traps` picks which ones may appear (all three by default), for example `enabled_traps: ['Earthquake', 'Slippery Floor']`. Currently implemented traps are Earthquake, Pixelate, and Slippery Floor.

- `disk_name_popup`:  
  On by default. When a Secret Disk arrives from Archipelago, a small message box appears to describe it.

- `randomized_palettes`:  
  Every stage is drawn in a randomly chosen color scheme

- `zero_color`:  
  What decides Zero's color when he has both a body chip and a Zero 2 form equipped. `body_chip` (default) prefers selected body chip, `form` prefers selected form, and `fixed` is always the color chosen in the next option.

- `zero_fixed_color`:  
  Color for `fixed`.

- `hit_blood`:  
  On by default. Brings back the red splash from the Japanese release when you kill an enemy or boss with a Saber slash.

- `shop_slots` / `shop_price_scale`:  
  How many slots Cerveau's shop has (default 30, max 90) and how expensive they are, as a percentage.

- `legacy_stages`:  
  Adds Mega Man Zero 2's levels (and items): `all` to add 16 new levels  on top of Zero 3's for 32 stages total, or `shuffle` to shuffle them around with Zero 3's instead, with the total count remaining at 16. Requires a Zero 2 ROM in your Archipelago folder.

- `legacy_shuffle_count`:\
  ONLY WHEN `shuffle` is selected for legacy_stages! How many of Zero 3's 15 stages are replaced. Set to 0 for `coin_flip` for a 50/50 chance each. NOTE: Zero 2 stages have fewer locations than Zero 3 stages, so shuffling stages can cause generation failures due to the lack of locations. If this were to happen, the world will automatically add slots to Cerveau's shop until the world can generate. Enable Extra-Life Sanity or Itemsanity for more locations if desired.

- `start_inventory_from_pool`:  
  Starting inventory but the items don't appear in the pool.

- `death_link`:  
  Standard DeathLink. Dying sends, and receiving kills you.

## Hinting and Tracking

Items and locations are sorted into groups. Try using `!hint`.

| locations | |
| --- | --- |
| per stage | `Resistance Base` (all three mission sets), `Aegis Volcano Base`, `Sunken Library`, `Sand Wilderness`, and so on |
| by type | `Secret Disks`, `Stage Clears`, `Chips`, `A+ Rank Clears`, `Subtanks`, `Weapons`, `1-UPs`, `Minibosses`, `Refights`, `Itemsanity`, `Shop`, `Cyber Elves`, `Forms` |

| items | |
| --- | --- |
| by type | `Secret Disks`, `Stage Access`, `Chips`, `Body Chips`, `Foot Chips`, `Head Chips`, `EX Skills`, `Subtanks`, `Weapons`, `Forms`, `Traps` |

For example: `!hint Stage Access` or `!missing Sub Arcadia`.


## Known Bugs.
- The enemy randomizer is an early work in progress, with many bugs attached to it. Feel free to report any more, this feature is not fully stable yet.
  - Some enemies intentionally have fewer animation frames. Mostly death animations and kill gibs were cut. 
    - Most of the Pantheons were the hardest hit, with the Lamports also being heavily affected.
    - These will be updated later, once engine changes are made.
  - Missile Factory: the enemies that spawn on conveyor belts sometimes don't appear. They sometimes fall through the floor to other rooms.
  - Petatrias can act strangely when spawned on certain walls.
  - Twilight Desert: after the boss, some flying enemies spawn far too high up to hit.
  - Giant Elevator: on some seeds the top-left item is very hard to reach, because the jump needs an enemy there. 
    - This item is a pain in the ass in the normal game too. I'll probably just add some kind of block there.
  - Abandoned Research Laboratory: the last part of the level lacks enemies. I don't know why yet.
  - Oceanic Highway Ruins: an enemy near the start can look scrambled during the opening cutscene with Childre.
- The Zero 2 levels are also an early work in progress. Many of the bugs are undocumented right now. But expect a lot of small graphic issues, minor gameplay differences, or slight incorrect randomization logic. If you find anything big or gamebreaking, please feel free to report these issues on the discord.
  
## Planned Features.
- Levels from the rest of the Zero games.
- Enemy Randomizer support for Zero 2 levels.
- Configurable options from in game rather than relying on YAML options.
- Breakable containers and other collectables as location checks.
- Level geometry or entrance randomization.
- Some kind of training mode or practice dummy to test combos on.
- Something to do with the minigames.
- Probably split this readme into multiple files or something.

---
Report bugs on [GitHub](https://github.com/brodieberger/MMZero3Archipelago/issues).

And if you'd like to see the source code for the ROM, [check it out here!](https://github.com/brodieberger/rmz3/tree/ap). 

Huge thanks to akatsuki105, [whose WIP decompilation of RMZ3 laid the groundwork for this world!](https://github.com/mmzret/rmz3)

And a thank you to Shadyrix Phantom (@OfficialPhantomX) for the logo artwork.
