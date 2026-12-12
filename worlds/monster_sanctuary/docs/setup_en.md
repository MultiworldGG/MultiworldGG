# Monster Sanctuary MultiworldGG Setup Guide

## Required software

- [Monster Sanctuary](https://store.steampowered.com/app/814370/Monster_Sanctuary/) (Steam, PC)
- [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64, version 5.4.x)
- The Monster Sanctuary Archipelago mod: `MonsterSanctuaryAP.dll`,
  `Archipelago.MultiClient.Net.dll`, `Newtonsoft.Json.dll` and `websocket-sharp.dll`
- [MultiworldGG](https://github.com/MultiworldGG/MultiworldGG/releases). Archipelago users also need `monster_sanctuary.apworld`.

## Installing the mod

1. Extract BepInEx into the Monster Sanctuary folder (the one containing
   `Monster Sanctuary.exe`), then start the game once and close it so BepInEx
   creates its folders.
2. Copy all four mod DLLs into `BepInEx\plugins`. Use these exact files: the
   game ships without `System.Numerics`, so other builds of Newtonsoft.Json fail
   to load inside the game.

## Generating a game

1. If you use Archipelago, put `monster_sanctuary.apworld` in its `custom_worlds` folder.
2. Create a player YAML (the MultiworldGG Launcher can generate a template) and
   generate as usual.

**Plugins** (`.mspl`) go in an `msplugins` folder next to the apworld, and the
same files go in `BepInEx/plugins/msplugins` in the game. Every player needs
the plugins the seed was made with. Turn one off for your slot with
`disabled_plugins: [<plugin id>]`. To write your own, see the
[plugin template](https://github.com/MuratDev41/MonsterSanctuaryAP-PluginTemplate).

Notable options:

- **Include Underworld / Include Forgotten World** (off by default): when off,
  that area's chests are not locations and are removed from the game. You can
  still explore the area, and its monsters still count for logic.
- **Remove Story** (on by default): story events count as already seen, so they
  no longer block paths. Logic assumes those paths are open, so leave it on.
- **Always drop eggs**: every defeated monster adds its egg to the battle rewards.
- **Death Link**: losing a battle is sent to the other Death Link players
  (deaths from others are shown in the item feed).
- **Type of Monster Randomization / Monster Grouping**: the world decides where
  every monster appears and sends it to the game, so logic and the game agree.
- **Goal**:
  - *mad lord*: beat the Mad Lord; the Key of Power is somewhere in the multiworld.
  - *mad lord and*: beat the Mad Lord; the mod gives you the Key of Power once you
    have beaten the set number of champions (1-26).
  - *all champions*: beat all 26 champions. The Mad Lord, the Eternity's End
    familiars and the secret Dark Catzerker do not count.

## Connecting

1. Start a new game (or load a save made for this seed).
2. Click the Archipelago status box in the top-left corner and enter the host,
   port, slot name and password. The in-game box is limited to 20 characters;
   for a longer host name, set `HostName` (and optionally `SlotName` and
   `Password`) in `BepInEx\config\com.slotlock.monstersanctuaryap.cfg` and the
   prompts start from those values.
3. Once connected, the status box shows your slot name.

## Playing

- NPC gifts are locations too (55: Old Buran, the Smith, your parents' rank
  rewards, Bex, the Caretaker, the Cryomancer, the Clothesmaker, the
  Fisherman, the Old Man by the Sea, keeper battle rewards and more). The NPC
  gives you the multiworld item instead; trades still need their vanilla item
  (Raw Hide, Memorial Ring, 5 Rare Seashells, 3 Celestial Feathers, Mozzie),
  which are in the item pool. Post-game gifts keep their vanilla items.
- Opening a chest that is a location sends it to the multiworld. If the item is
  for another player, a message says who found what; your own items arrive like
  normal treasure.
- Received items go straight into your inventory and are listed in the item
  feed (top left). Progression items also get a popup, shown once you are
  standing or swimming; popups per item type can be switched on or off under
  `[Notifications]` in the config file. Items are tracked in your save file, so
  reconnecting never gives them twice.
- Chests opened while disconnected are sent the next time you connect.
- Map tracker: the minimap shows checks done / total for the current area, map
  cells with unchecked locations (chests and NPC gifts) get a marker, and the
  map screen shows the area's checks and your goal. Markers say how many of
  their checks are in logic with the items you have ("2 Checks (1 in logic)")
  and are tinted green when something is in logic, dim red when nothing is,
  and yellow for "maybe" (a rule the game can't read, e.g. from a plugin's
  own code). Needs a seed generated with apworld 0.3.1 or newer.
- Randomize Champions (`champran`): each champion fight can use a different
  monster: `shuffle` swaps the champions between rooms, `any` picks from every
  monster (none twice). The fight keeps its room, level, minions and champion
  passive. Beating it counts for that room: Keeper rank, champion goals and
  story events that wait for "the champion of this room". The spoiler log and
  the monster journal show where each champion is.
- Ability Lock (`ability_lock`): a monster can't use its explore ability until
  you receive its unlock item(s). Locked monsters are greyed out when you pick
  a follower, their tooltip says what they need ("0/1 Progressive Mobility"),
  and receiving an unlock item tells you which monsters it unlocked.
- Monster journal: every monster's page starts with "Where to find": the areas
  where it is met in your seed (with how many rooms, green when one is in
  logic), champion fights, starter choices and egg items, plus what it needs
  under Ability Lock. Monsters you haven't seen show their name and this
  section; their stats stay hidden.
- Beating the Mad Lord (or, for *all champions*, the last champion) completes
  your goal. Champion progress is read from your save, so it also counts offline.
- The EXP multiplier (Options, Mods) defaults to 1x and is saved in the config.
