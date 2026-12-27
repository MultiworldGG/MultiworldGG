# Flipwitch Forbidden Sex Hex

## Where is the options page?

The [player options page for this game](../player-options) contains all the options you
need to configure and export a config file.

## What does randomization do to this game?

- Randomizes all chest contents.
- Randomizes quest rewards and quest items.
- Randomizes pots.
- Randomizes shop items.
- Can randomize away starting double jump and roll.
- Can randomize away the ability to jump on honey blocks and climb ladders.

## What is the goal?

The goal is to defeat the Chaos Queen.

## What does X item do?
There are a few items in the randomizer that aren't present in the base game.
- Rose Ribbon: Normal double jump you start with.  Uses unused graphic.
- Orb of Avoidance: Dodge you start with.  Uses unused crystal ball graphic.
- Sex Experience: Item form of the "experience" you gain from quest rewards that gets you rewards from Beatrice.
- X Honey Blocks: Allows Honey Blocks from region X to bounce you.
- X Ladders: Allows the ability to climb ladders in region X.
- Woods Crystal Blockade Removal: Removes the crystal in Witchy Woods; this is removed by the giant fairy in the base game.
- City Crystal Blockade Removal: Removes the crystal in Spirit City; this is removed by defeating the Goblin Queen in the base game.

## Exceptions Made For Settings
Sometimes, a setting would cause a logic problem, and so an exception is made.  A **bolded** setting is what will cause the change in-game, and an *italicized* setting is the other settings in combination that creates the issue that is being resolved with the exception.  Usually the trigger is starting area, and the rest are the reasons why it happens.
- **Starting Area Tengoku**, *Quest For Sex Off/Sensei*, *Crystal Teleports Off*: The bounce block that leads to a series of gender bounce blocks sends you all the way to the top, as otherwise you are stuck in this region and the game is unplayable.
- **Starting Area Slime Citadel**, *Quest for Sex Off/Sensei*, *Crystal Teleports Off*: A bounce block is created to skip the series of gender platforms, as otherwise you cannot escape and the game is unplayable.
- **Starting Area Goblin Caves**, *Honey Blocks Objects*: The honey block at the Goblin Caves is still functional, as otherwise no locations exist and the game is unplayable.
- **Starting Area Tengoku**, *Honey Blocks Objects*: The honey block at Tengoku is still functional, as otherwise no locations exist and the game is unplayable.
- **Starting Area Tengoku**, *Ladder Objects*: The ladder at Tengoku is still functional, as otherwise no locations exist and the game is unplayable.
- **Starting Area Umi Umi**, *Honey Blocks Objects*, *Female Start*, *Crystal Teleports Off*: Its highly likely there will not be enough checks to escape (restrictive start error on generation).  The honey blocks in Water Junction and Coral Jump are still functional in this case.

## What basic techniques should I know?
Note that many of these techniques won't be necessary in a future Easy logic setting, but are currently required.
- You have infinite coyote timer, meaning you can fall off a ledge and jump and it counts as the first jump.
- There is a hidden path in Jigoku that skips the Collapsed Temple Key requirement.
- Angel Feathers jump is higher than the base double jump.
- Environmental hazards aren't considered for logic, meaning its likely you will have to damage boost through an area that has them if you can't skip it.
- The bounce block at the bottom of Ghost Castle's first big area can be hit by falling into it from the right using any double jump.  You cannot be gaining height while entering its hitbox as it will not activate then.
- If you cannot reach a platform via jumping but have Demon Wings, it might be possible to gain height further away, demon wing dash, then jump from that position instead.  An example of this is the Ghost Castle secret room enterable in Slime Form; the platforms can be reached via a Demon Dash and single jump by falling off a ledge from the right.
- Defeating bosses means the barrier that blocks entering their area from another position is removed, so it might be possible to get checks more easily by beating a boss and then taking their back path.
- Its possible to abuse a corner to run in place to reset jumps.  The climb from the bottom of Anthill in Jigoku to the top is an example of this where it can be climbed with just triple jump (and the ability to climb ladders if shuffled).
- Some jumps aren't impossible but are tight.  With one jump, it may seem that saving in Tengoku will get you stuck, but a maximum height jump can get you over the lip of the edges and let you continue, for example.  Sometimes it helps to jump away and towards the wall, or swing a weapon during approach, from personal experience.