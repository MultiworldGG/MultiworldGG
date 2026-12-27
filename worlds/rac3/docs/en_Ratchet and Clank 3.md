# Ratchet & Clank 3: Up Your Arsenal (PS2)

In MultiworldGG, you might find the Gravity Boots on Florana, buy another player's item at a Gadgetron vendor, or get the
Infobot for Aquatos from a friend playing a completely different game.

## How do I get started?

The RaC3 client connects to PCSX2 through PINE. You can play the US, EU/Australian or Japanese PS2 release of the game.
Make sure you use an ISO that has not been patched by other mods. The DNAS-Patch for online multiplayer is fine.

- [English setup guide](https://github.com/Taoshix/Archipelago-RaC3/blob/staging/worlds/rac3/docs/setup_en.md)
- [日本語セットアップガイド](https://github.com/Taoshix/Archipelago-RaC3/blob/staging/worlds/rac3/docs/setup_ja.md)
- [Frequently asked questions](https://github.com/Taoshix/Archipelago-RaC3/blob/staging/worlds/rac3/docs/frequently_asked_questions_Rac3_en.md)

Use the [player options page](../player-options) to configure your game and export your YAML. You can also use Options
Creator in the Archipelago Launcher, but it is recommended to use the Generate Template Options and manually editing
your YAML with a text editor such as notepad. This makes it easier to change in the future.

## How do I win?

By default, you win by defeating the Biobliterator. You can change that goal or combine it with others. **You need to
complete every enabled goal.** Type `/goal_status` in the RaC3 client to see which goals remain.

- Defeat specific bosses, win Qwarktastic Battle, or unlock the Insomniac Museum teleporter and visit the Museum.
- Reach a Nanotech level or collect a set number of Sewer Crystals, Titanium Bolts or Skill Points.
- Complete a set number of planets or check a percentage of eligible locations. Reaching the end of a planet and
  collecting its story check counts as completing it. Planets with multiple paths require all story paths to be
  completed. For example, completing Daxx requires infiltrating the weapons facility and defeating the Warship.

If Dr. Nefarious or the Biobliterator is a goal, you can enable `lock_command_center`. You will earn the Command Center
Infobot by meeting all other goal requirements obtainable prior to Command Center. If the Museum is also a goal, you can
finish it after Command Center opens.

## What gets shuffled?

The item pool can include Weapons, Gadgets, Clank packs, Armor upgrades, Infobots and Vid-Comics. Your YAML can also add
Progressive OmniWrenches, Weapon Mods and extra Vid-Comic health upgrades.

A **check** is a location that sends an item when you complete it. Story events and gadget pickups are checks. Your YAML
lets you add checks for the following activities and collectibles.

- Collecting each of the 40 Titanium Bolts, 15 trophies, 30 Skill Points and 101 Sewer Crystals
- Completing Ranger missions, Phoenix VR challenges, Annihilation Nation challenges and the 5 Vid-Comics
- Purchasing items from the Weapon, Mega Weapon, Armor and Ship vendors
- Level up your Weapons, Nanotech milestones and Vid-Comic health

Titanium Bolt checks and items are separate. With `titanium_bolts` enabled and `goal_tbolts` set to 0, picking up a
Titanium Bolt still sends an item, but the pool contains no Titanium Bolt items. If you disable those checks and keep a
Titanium Bolt goal, the game counts the bolts you pick up yourself.

## How do I find my next check?

By default, you skip Veldin and start on the Starship Phoenix. Open the **Galactic Map** in your ship to see how many
checks you have completed on each planet. The map also shows counts by category. A green count means you have finished
that category.

Receiving `Infobot: Aquatos`, for example, adds Aquatos to your ship. Annihilation Nation has two Infobots. Either one
adds the planet to your ship and makes Agents of Doom available at the vendor. Each opens its own set of challenges, so
you can start with Annihilation Nation 2 if you find it first.

The `vendor_access` option lets you choose whether new vendor stock generally appears when you visit a planet or as soon
as you receive its Infobot. Check the vendor before spending your bolts to see what you are buying.

You can play unlocked Arena and Gauntlet challenges, Phoenix VR combat challenges, and Ranger missions in any order.
Their challenge descriptions show what you will get and who it is for. Once you have collected all the rewards, the
description changes to **Challenge Complete. All Rewards Collected.**

## What happens when I receive an item?

Items can be in your world or another player's world. You can use `local_items` YAML option to keep specific items in
your own world. In-game notifications show what you send and receive.

Eligible weapons and gadgets fill empty Quick Select slots in the order you receive them. The client saves your Quick
Select on the server and restores your layout when you reconnect.

### Weapon upgrades

By default, weapons level up by earning XP. With `progressive_weapons`, the first copy unlocks the weapon. What the next
copies do depends on your settings.

- **Manual leveling** raises the level cap. You must still earn the XP yourself to level them up.
- **Automatic leveling** upgrades the weapon immediately. Enabling weapon level checks forces manual leveling.

With `ngplus_items`, the RY3N0 joins the item pool. Regular weapons get individual Mega Upgrade items that take them
from V5 to V6. For progressive weapons, obtaining at least 6 copies of the item will upgrade the V5 version to V6.

With `ngplus_vendors`, upgrading a weapon to at least V5 unlocks a randomized item to be purchased at the vendor. You
still need the corresponding upgrade to reach V6. Enabling weapon vendors as well adds the RY3N0 purchase as a check.

### Filler and traps

Filler can give you bolts, Nanotech XP, weapon XP or a temporary stackable Jackpot multiplier. If you enable traps, you
can adjust their weights and effects in your YAML. For example, Wrench Only Trap temporarily restricts you to only using
your wrench, while Gadgetron Debt Trap takes a percentage of your bolts.

The impact of filler and traps can be controlled with the `filler_magitude` and `trap_magnitude` yaml options.

## Useful client commands

- `/respawn` teleports you to your ship or forces a respawn where ship teleport is not available. You can also hold
  Square on the pause menu.
- `/homewarp` returns you to the Starship Phoenix after the intro. You can also press **L1 + L2 + R1 + R2 + Select**.
- `/ryno 4` caps the RY3N0 at V4. Use `/ryno 5` to allow the RYNOCIRATOR again. The command accepts levels 1–5.
- `/sewer_gravity` toggles the use of Gravity Boots in the Aquatos Sewers once you own them.
- `/one_hp Ratchet` toggles the 1 HP Challenge for Ratchet. You can also use `Clank`, `Giant Clank`, `Qwark` or
  `Vehicle`.
- `/deathlink` toggles DeathLink. `/track_deaths` toggles showing your death count after each death.
