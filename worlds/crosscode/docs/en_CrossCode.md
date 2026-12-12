# CrossCode

## Where is the options page?

The [player options page for this game][../player-options] contains all the options you
need to configure and export a config file.

## What gets shuffled?

CCMultiworldRandomizer shuffles locations
in every main area in the game,
excluding DLC areas.
The default set of locations
includes all chests and cutscene items
in these areas.
Quest rewards and shop items
can additionally be added to the pool
by enabling their respective YAML options.

A small number of quests
contain items that unlock things
in the vanilla game.
The rewards of these quests
are also included in the randomizer,
but they are marked as "excluded" by default
if Quest Randomization is not enabled.
This means that if you don't want
to worry about quests,
they will not contain important items
and you will never need to check them.

Additionally, the Broken Weapons,
despite being part of the
*A Promise is a Promise* questline
are included in the pool.
The quests themselves are not in the pool
unless Quest Randomization is on.

The default set of locations
is about 250 locations in size.

## Quest Randomization

When Quest Randomization is enabled,
the rewards for all quests
(with a few exceptions)
will be randomized as well.
There will be one location in the world
for each item reward the quest has.

Items found while completing a quest
are not shuffled
(with the exception of
the *A Promise is a Promise* questline
explained in the last section),
so quests function mostly as units
that can be tackled
similar to how they are in vanilla.

Quest randomization adds
about **200** locations to the pool.

## Shop Randomization

Shop Randomization creates locations
that are sent by purchasing items from shops.
The particulars
of what Shop Randomization adds
depends on YAML options;
however, in all cases,
once a randomized slot is purchased,
the vanilla behavior of the slot returns
and its item can be purchased.

If **Shop Send Mode** is **Per-Item Type**,
then a location is added
for each type of item
(for example, Sandwich).
Therefore, purchasing a sandwich
from any shop in the game
clears the same check.
With this option,
about **60** locations are added.
If **Shop Send Mode** is **Per Slot**,
then a location is added
for each item slot in each shop.
Therefore, purchasing a Sandwich in Rookie Harbor
clears a separate check
than purchasing a Sandwich in Bergen Village.
With this option,
about **200** locations are added.

Shop slots are locked based on
the **Shop Receive Mode** option.
Read the template YAML
for more information on this option.

## How long does it take to complete CrossCode randomized?

CrossCode is a long game. Without quest randomization, there are about 250 locations, most of which require significant
effort to reach. Gaia's Garden itself has over 60 chests, most of which are only accessible after long platforming
puzzles spanning multiple screens. One area in CrossCode is the size of a shorter Archipelago game. Without quests, runs
can take 6-10 hours, and with quests that number is closer to 12-15.

## Starter info ##

There's a few important story-tied events that change in order to make Open World have a little more freedom. The content can be done in any order and shouldn't be tied to doing most events in story order, at least per area. 

# Important changes #
- Vermillion Wasteland is open as soon as you gain access to Sapphire Ridge. The passage is on the Old Dojo right side, where the hidden passage is normally. If you're using the Meteor Shade Wasteland lock, you'll also need that shade to get there. 
- To unlock the Guild Area, you will need to get a D-Link (from Emilie or Schneider), after obtaining the Mine Pass. This makes him (and Emilie if she's not in your party) appear in Old Obelisk in Autumn's Rise, who gives you the item check for the Guild Pass, which also enables access to the Guild Area.
- Temple Mine only needs Mine Pass to enter, and isn't tied to meeting with the guild.
- Maroon Tree requires meeting with the Eldress in Ba'kii Kum, obtaining the Maroon Tree Pass, and inviting C'tron in your party (which you can invite after speaking with the Eldress, or meet with him in the usual map).
- Rhombus Square will be accessible through CrossCentral, as soon as you obtain Meteor Shade.
- Old Hideout is always accessible on the Northern Sapphire Ridge, as long as you have Meteor Shade, and no members in your party. This is only to obtain Shizuka as a party member / contact.
- To enter Old Dojo, you need to have the Golden Bugs quest started, and the Key to grant access to it.
- Vermillion Tower will be open by default, unless you're using the Shade Lock patch that adds 2 barriers there that require killing specific 4 bosses and getting 4 specific shades. 
- The Sneak section on Vermillion only gives one chest, and can't access Vermillion Tower area through there.

Certain quests will be tied to getting shades instead of dungeon progress. This is:
- Getting Red Flame Shade to unlock the third set of quests in Rookie Harbor, and the second set of quests in Ba'kii Kum
- Getting Blue Ice Shade to unlock the second set of quests in Bergen Village
- Getting Red Flame Shade and Blue Ice Shade for Master Sensei quests in Rookie Harbor Info Hub

-------------------
# Extra Patches #
These are small patches that you can add to your runs, to slightly modify some places in order to add more variety to the Open World. You can activate these patches from the Randomizer menu in CCItemRandomizer, or through the .yaml settings in the CCMultiworldRandomizer

## Vermillion Tower Shade and Boss lock:
- A condition that locks Vermillion Tower entrance until you get all 4 element shades (Azure Drop, Purple Bolt, Blue Ice, and Red Flame Shades), and beaten the 4 element dungeons (Mine, Faj'ro, So'najiz and Zir'vitar).

## Vermillion Tower floor skips:
- Enables all Tower floors once you finish the ground floor fight. This allows skipping the entirety of Vermillion Tower up to the last fight before the boss

## Meteor Shade Wasteland:
- Locks Vermillion Wasteland Tunnel behind a Meteor Shade barrier.

## Open Faj'ro Temple:
- Enables a few extra passages on Upper Faj'ro Temple to make it less linear. This means most puzzles can be done in reverse order to access certain locations in reverse.
  This includes:
* F4 South Corridor has no doors locked (you can access Test of Surprise or Test of Memory earlier)
* F4 East Corridor can now be done in reverse
* F4 Gateway side doors are now accesible from the top floor
* F4 East Pathway can now be solved from both sides (from the bottom side, you have to solve the puzzle in reverse to exit up)
* F3 Test of Wisdom can now be accessed from F3 Bottom Chamber. This means to access F4 East Corridor through F3 Right Chamber, you have to solve the puzzle in reverse

## What's up with these weird-colored chests?

Because CrossCode is such a long game, it has proven to be very helpful for the player to differentiate at a glance
between chests that should be prioritized and chests that are not as relevant to logic. Therefore, chests are
color-coded and given symbols according to what kinds of items they contain. Green chests with the `!!` symbol are
progression items and should probably be opened if possible. Deep blue chests with the `+` symbol are useful items. They
are not relevant to logic, but they might help another player to finish their game easier. Light blue chests with the
Archipelago logo contain filler items. Their contents are often less than helpful. Light blue chests with no logo (the
kind that look like vanilla chests) are not shuffled. Chests containing traps appear as if they contained useful items.

## Is there a way to figure out which chest is which?

Yes! Enter analyze mode (left on the quick menu) and hover any unopened chest in the game. A dialog will appear
indicating the chest's name and what type of item it contains (filler, useful, or progression).

## I can't hint the shade that I need to continue! What do I do?

You probably have `progressive_area_unlocks` set, which replaces all instances of particular shades and passes with the
correct number of items named "Progressive (something) Unlock".

Depending on the value of that option, you need to search for different things:

| Item | `dungeons` | `overworld` | `split` | `combined` |
|---|---|---|---|---|
| Green Leaf Shade  | Green Leaf Shade | Progressive Overworld Area Unlock | Progressive Overworld Area Unlock | Progressive Area Unlock |
| Mine Pass         | Progressive Dungeon Unlock | Mine Pass         | Progressive Dungeon Unlock | Progressive Area Unlock |
| Blue Ice Shade    | Blue Ice Shade   | Progressive Overworld Area Unlock | Progressive Overworld Area Unlock | Progressive Area Unlock |
| Yellow Sand Shade | Progressive Dungeon Unlock | Yellow Sand Shade | Progressive Dungeon Unlock | Progressive Area Unlock |
| Red Flame Shade   | Red Flame Shade  | Progressive Overworld Area Unlock | Progressive Overworld Area Unlock | Progressive Area Unlock |
| Green Seed Shade  | Green Seed Shade | Progressive Overworld Area Unlock | Progressive Overworld Area Unlock | Progressive Area Unlock |
| Purple Bolt Shade | Progressive Dungeon Unlock | Purple Bolt Shade | Progressive Dungeon Unlock | Progressive Area Unlock |
| Azure Drop Shade  | Progressive Dungeon Unlock | Azure Drop Shade  | Progressive Dungeon Unlock | Progressive Area Unlock |
| Star Shade        | Star Shade       | Progressive Overworld Area Unlock | Progressive Overworld Area Unlock | Progressive Area Unlock |
| Meteor Shade      | Meteor Shade     | Progressive Overworld Area Unlock | Progressive Overworld Area Unlock | Progressive Area Unlock |
| Azure Archipelago Pass\* | Azure Archipelago Pass | Progressive Overworld Area Unlock | Progressive Overworld Area Unlock | Progressive Area Unlock |
| Ancient Shade\*   | Progressive Dungeon Unlock | Ancient Shade     | Progressive Dungeon Unlock | Progressive Area Unlock |

\* Only shuffled when DLC is enabled

## The mod won't update past 0.7.0. What do I do?

This is due to a change in the mod repositories. In fact, no mods will update in this state. The simplest solution to
this is to simply reinstall CCLoader. Simply follow the [installation instructions](https://wiki.c2dl.info/CCLoader)
once again. You can also change the repositories manually, but this is more manual a process. Ask for help on the
Discord if you are interested in doing this.

## Is glitched logic supported?

No, and it probably will never be.
The reason is that even the simplest of glitches blow this game wide open. Barrier skips, which are easy in concept if
not execution, destroy what little progression gating there is, which would make almost every overworld check an
instant sphere 1. Flare jumps, another popular glitch, allow you to get almost anywhere in a dungeon as long as you have
heat.

Glitched logic in CrossCode, as far as anyone has been able to think to implement it, basically just means no logic.

## Will you support *X*?

Maybe. Before asking us on Discord, you may want to search for previous conversations on the topic. You're free to bring
it up again with your own spin on the idea. Or, if you're interested, you can also [work on it yourself](Contributing.md).