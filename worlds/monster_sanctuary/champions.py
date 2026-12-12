"""Champion fights and Blob monuments, read from the game's scenes.

A champion fight's champion is its single monster, or the middle one of three
(MonsterEncounter.Start picks index 1). The client counts a champion as beaten
with ProgressManager.WasChampionKilled, the same record the Keeper rank uses.

Not counted: the Mad Lord (final boss), the four spectral familiars in
Eternity's End and the secret Dark Catzerker fight; both of the latter only
open at Keeper Master rank, i.e. after all of these.
"""
from typing import List, Tuple

# (room, champion)
CHAMPIONS: List[Tuple[str, str]] = [
    ("AncientWoods_East3", "Raduga"),
    ("AncientWoods_North3", "Goblin King"),
    ("AncientWoods_SouthChampion", "Brutus"),
    ("BlobBurg_Champion", "King Blob"),
    ("BlueCave_ChampionRoom", "Minitaur"),
    ("BlueCave_ChampionRoom2", "Specter"),
    ("BlueCave_ChampionRoom3", "Ascendant"),
    ("ForgottenWorld_DracomerLair", "Dracomer"),
    ("ForgottenWorld_TerradrileLair2", "Terradrile"),
    ("HorizonBeach_Champion", "Elderjel"),
    ("HorizonBeach_EastChampion", "Vodinoy"),
    ("MagmaChamber_Champion", "Asura"),
    ("MagmaChamber_Champion2", "Gryphonix"),
    ("MountainPath_Center7", "Monk"),
    ("MountainPath_West6", "Steam Golem"),
    ("MysticalWorkshop_North4", "Goblin Pilot"),
    ("MysticalWorkshop_Vertraag", "Vertraag"),
    ("SnowyPeaks_ChampionRoom", "Akhlut"),
    ("SnowyPeaks_ChampionRoom2", "Dracozul"),
    ("StrongholdDungeon_South2", "Beetloid"),
    ("StrongholdDungeon_SummonRoom", "Aazerach"),
    ("SunPalace_East6", "Qilin"),
    ("SunPalace_EastChampion", "Diavola"),
    ("SunPalace_North3", "Kanko"),
    ("Underworld_West4", "Spinner"),
    ("Underworld_WestCatacomb9", "Draconoir"),
]

CHAMPION_EVENT = "Champion Defeated"

# Blob Burg opens once the green, blue and red Blob monuments are activated
# with the Blob Key (BlobMonument / BlobMonumentActivatable in the game).
BLOB_MONUMENTS: List[Tuple[str, str]] = [
    ("StrongholdDungeon_EastKeys", "Green"),
    ("SunPalace_EastSewers6", "Blue"),
    ("MysticalWorkshop_East3", "Red"),
]

MONUMENT_EVENT = "Blob Monument Activated"
