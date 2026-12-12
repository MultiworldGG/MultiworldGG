"""NPC gift locations (GrantItemsAction in the game's scripts).

From the original Monster Sanctuary client's gift list, checked against the
gift actions found in the current game's scenes (action IDs unchanged).
Rule spec keys: logic (token string), items [[name, count]], champions (count
of champion fights won), champion (a specific one), reach (regions that must
be reachable), monsters (monster events needed), excluded (no progression).
"""
from typing import Any, Dict, List, Tuple

# (location id, name, region, room, gift action id, vanilla item, quantity, rule spec)
GIFTS: List[Tuple[int, str, str, str, int, str, int, Dict[str, Any]]] = [
    (4700001, '(MP) Old Buran 1', 'MountainPath_West6', 'MountainPath_West6', 134, 'Mountain Path key', 1, {}),
    (4700002, '(MP) Old Buran 2', 'MountainPath_West6', 'MountainPath_West6', 135, 'Apple', 2, {}),
    (4700003, '(MP) Old Buran 3', 'MountainPath_West6', 'MountainPath_West6', 136, 'Potato', 2, {}),
    (4700004, '(MP) Old Buran - Blob Key', 'MountainPath_West6', 'MountainPath_West6', 2100040, 'Blob Key', 1, {'reach': ['MagmaChamber_West7']}),
    (4700005, '(KS) Smith 1', 'KeeperStronghold_Smith', 'KeeperStronghold_Smith', 290, 'Copper', 4, {}),
    (4700006, '(KS) Smith 2', 'KeeperStronghold_Smith', 'KeeperStronghold_Smith', 291, 'Cotton', 2, {}),
    (4700007, '(KS) Smith 3', 'KeeperStronghold_Smith', 'KeeperStronghold_Smith', 292, 'Red Gem', 1, {}),
    (4700008, '(KS) Smith 4', 'KeeperStronghold_Smith', 'KeeperStronghold_Smith', 293, 'Green Gem', 1, {}),
    (4700009, '(KS) Smith 5', 'KeeperStronghold_Smith', 'KeeperStronghold_Smith', 294, 'Blue Gem', 1, {}),
    (4700010, '(KS) Parents - Gift from Father', 'KeeperStronghold_ParentsRoom', 'KeeperStronghold_ParentsRoom', 326, 'Brooch', 1, {}),
    (4700011, '(KS) Parents - Gift from Mother', 'KeeperStronghold_ParentsRoom', 'KeeperStronghold_ParentsRoom', 403, 'Small Potion', 3, {}),
    (4700012, '(KS) Parents - Keeper Seeker Gift', 'KeeperStronghold_ParentsRoom', 'KeeperStronghold_ParentsRoom', 2800011, 'Reward Box lvl 1', 1, {'champions': 5}),
    (4700013, '(KS) Parents - Keeper Ranger Gift', 'KeeperStronghold_ParentsRoom', 'KeeperStronghold_ParentsRoom', 2800021, 'Reward Box lvl 2', 1, {'champions': 9}),
    (4700014, '(KS) Parents - Keeper Champion Gift', 'KeeperStronghold_ParentsRoom', 'KeeperStronghold_ParentsRoom', 2800022, 'Reward Box lvl 3', 1, {'champions': 15}),
    (4700015, '(KS) Duel Circle', 'KeeperStronghold_DuelCircle', 'KeeperStronghold_DuelCircle', 701, 'Reward Box lvl 1', 1, {}),
    (4700016, '(EE) Spectral Wolf', 'KeeperStronghold_EndOfTime', 'KeeperStronghold_EndOfTime', 42700002, 'Spectral Wolf Egg', 1, {'champions': 9, 'logic': 'DJ | DLA'}),
    (4700017, '(EE) Spectral Eagle', 'KeeperStronghold_EndOfTime', 'KeeperStronghold_EndOfTime', 42700027, 'Spectral Eagle Egg', 1, {'champions': 9, 'logic': 'DJ | DLA'}),
    (4700018, '(EE) Spectral Toad', 'KeeperStronghold_EndOfTime', 'KeeperStronghold_EndOfTime', 42700013, 'Spectral Toad Egg', 1, {'champions': 9}),
    (4700019, '(EE) Spectral Lion', 'KeeperStronghold_EndOfTime', 'KeeperStronghold_EndOfTime', 42700020, 'Spectral Lion Egg', 1, {'champions': 9}),
    (4700020, '(BC) Underworld Entrance 1', 'BlueCave_South5', 'BlueCave_South5', 29300061, 'Reward Box lvl 3', 1, {'items': [['Sanctuary Token', 5]], 'reach': ['AncientWoods_Center6_Lower', 'StrongholdDungeon_Library']}),
    (4700021, '(BC) Underworld Entrance 2', 'BlueCave_South5', 'BlueCave_South5', 29300065, 'Sanctuary Token', 1, {'items': [['Sanctuary Token', 5]], 'reach': ['AncientWoods_Center6_Lower', 'StrongholdDungeon_Library']}),
    (4700022, '(BC) Specter Hallway - Bex Gift', 'BlueCave_WestWaters7_East', 'BlueCave_WestWaters7', 10500008, 'Crystal Shard', 3, {}),
    (4700023, '(SD) Library', 'StrongholdDungeon_Library', 'StrongholdDungeon_Library', 14200159, 'Reward Box lvl 1', 1, {}),
    (4700024, '(SNP) Oracle', 'SnowyPeaks_ChampionRoom', 'SnowyPeaks_ChampionRoom', 17000045, 'Sanctuary Token', 1, {'logic': 'DJ | DL'}),
    (4700025, '(SNP) Cryomancer - Egg Reward 1', 'SnowyPeaks_Cryomancer', 'SnowyPeaks_Cryomancer', 17900062, 'Shockhopper Egg', 1, {'monsters': ['Dodo']}),
    (4700026, '(SNP) Cryomancer - Light Egg Reward', 'SnowyPeaks_Cryomancer', 'SnowyPeaks_Cryomancer', 17900065, 'Shockhopper Egg', 1, {'monsters': ['Dodo'], 'excluded': True}),
    (4700027, '(SNP) Cryomancer - Dark Egg Reward', 'SnowyPeaks_Cryomancer', 'SnowyPeaks_Cryomancer', 17900066, 'Shockhopper Egg', 1, {'monsters': ['Dodo'], 'excluded': True}),
    (4700028, '(SNP) Cryomancer - Egg Reward 2', 'SnowyPeaks_Cryomancer', 'SnowyPeaks_Cryomancer', 17900077, 'Reward Box lvl 2', 1, {'monsters': ['Dodo'], 'excluded': True}),
    (4700029, '(SNP) Clothesmaker', 'SnowyPeaks_ClothesmakerHouse', 'SnowyPeaks_ClothesmakerHouse', 17700033, 'Warm Underwear', 1, {'items': [['Raw Hide', 1]]}),
    (4700030, '(SUN) Bex', 'SunPalace_West3', 'SunPalace_West3', 19700006, 'Monster Bell', 3, {'reach': ['SunPalace_West3']}),
    (4700031, '(SUN) Caretaker 1', 'SunPalace_North2', 'SunPalace_North2', 20800117, 'Koi Egg', 1, {}),
    (4700032, '(SUN) Caretaker 2', 'SunPalace_North2', 'SunPalace_North2', 20800135, 'Shift Stone', 1, {}),
    (4700033, '(SUN) Caretaker 3', 'SunPalace_North2', 'SunPalace_North2', 20800142, 'Sanctuary Token', 1, {}),
    (4700034, '(AW) Tree of Evolution Gift', 'AncientWoods_TreeOfEvolution', 'AncientWoods_TreeOfEvolution', 9900049, 'Magical Clay', 1, {}),
    (4700035, '(AW) Ostanes Battle', 'AncientWoods_Center6_Lower', 'AncientWoods_Center6', 8500062, 'Reward Box lvl 1', 1, {}),
    (4700036, '(HB) Old Man by the Sea', 'HorizonBeach_Center1', 'HorizonBeach_Center1', 21900081, 'Reward Box lvl 2', 1, {'items': [['Memorial Ring', 1]]}),
    (4700037, '(HB) Bex', 'HorizonBeach_East5', 'HorizonBeach_East5', 24500009, 'Switch Stone', 1, {'reach': ['SunPalace_West3', 'HorizonBeach_East5']}),
    (4700038, '(HB) Fisherman', 'HorizonBeach_Fisher', 'HorizonBeach_Fisher', 24300040, 'Fishing Rod', 1, {'items': [['Rare Seashell', 5]]}),
    (4700039, '(HB) Elderjel Room - Julia Reward', 'HorizonBeach_Champion', 'HorizonBeach_Champion', 24200118, 'Skill Potion', 1, {}),
    (4700040, '(MC) Bex', 'MagmaChamber_North8_East', 'MagmaChamber_North8', 27900026, 'Skorch Egg', 1, {'reach': ['SunPalace_West3', 'HorizonBeach_East5', 'MagmaChamber_North8_East']}),
    (4700041, '(MC) Alchemist Lab', 'MagmaChamber_AlchemistLab_East', 'MagmaChamber_AlchemistLab', 27700082, 'Reward Box lvl 2', 1, {}),
    (4700042, '(MC) Mozzie Room', 'MagmaChamber_PuppyRoom', 'MagmaChamber_PuppyRoom', 44200172, 'Mozzie', 1, {}),
    (4700043, '(MC) Legendary Keeper Room - Velvet Melody Statue', 'MagmaChamber_LegendaryKeeperRoom', 'MagmaChamber_LegendaryKeeperRoom', 43900165, 'Magma Chamber key', 1, {'logic': 'DJ | DLA'}),
    (4700044, '(MC) Legendary Keeper Room - Mozzie Reward 1', 'MagmaChamber_LegendaryKeeperRoom', 'MagmaChamber_LegendaryKeeperRoom', 43900176, 'Gold', 1, {'items': [['Mozzie', 1]], 'logic': 'DJ | DLA'}),
    (4700045, '(MC) Legendary Keeper Room - Mozzie Reward 2', 'MagmaChamber_LegendaryKeeperRoom', 'MagmaChamber_LegendaryKeeperRoom', 43900178, 'Linen', 1, {'items': [['Mozzie', 1]], 'logic': 'DJ | DLA'}),
    (4700046, '(MC) Legendary Keeper Room - Mozzie Reward 3', 'MagmaChamber_LegendaryKeeperRoom', 'MagmaChamber_LegendaryKeeperRoom', 43900179, 'Emerald', 1, {'items': [['Mozzie', 1]], 'logic': 'DJ | DLA'}),
    (4700047, '(MC) Legendary Keeper Room - Mozzie Reward 4', 'MagmaChamber_LegendaryKeeperRoom', 'MagmaChamber_LegendaryKeeperRoom', 43900180, 'Ruby', 1, {'items': [['Mozzie', 1]], 'logic': 'DJ | DLA'}),
    (4700048, '(MC) Legendary Keeper Room - Mozzie Reward 5', 'MagmaChamber_LegendaryKeeperRoom', 'MagmaChamber_LegendaryKeeperRoom', 43900181, 'Sapphire', 1, {'items': [['Mozzie', 1]], 'logic': 'DJ | DLA'}),
    (4700049, '(UW) Leonard Battle', 'Underworld_Center1', 'Underworld_Center1', 29000021, 'Reward Box lvl 3', 1, {}),
    (4700050, '(MW) Bex', 'MysticalWorkshop_Center1_Upper', 'MysticalWorkshop_Center1', 33200006, 'Shift Stone', 1, {'reach': ['SunPalace_West3', 'HorizonBeach_East5', 'MagmaChamber_North8_East', 'MysticalWorkshop_Center1_Upper']}),
    (4700051, '(FW) Wanderer Room', 'ForgottenWorld_WandererRoom', 'ForgottenWorld_WandererRoom', 45100110, 'Bard Egg', 1, {'items': [['Celestial Feather', 3]]}),
    (4700052, '(FW) Crystal Room - Defeat Dracomer Reward', 'ForgottenWorld_WorldTree', 'ForgottenWorld_WorldTree', 46100009, 'Mandolin', 1, {'items': [['Celestial Feather', 3]], 'champion': 'Dracomer'}),
    (4700053, '(AT) Ostanes and Vallalar Battle', 'AbandonedTower_Center8', 'AbandonedTower_Center8', 38300133, 'Reward Box lvl 4', 1, {}),
    (4700054, '(AT) Zosimos Battle', 'AbandonedTower_North1', 'AbandonedTower_North1', 38800022, 'Reward Box lvl 4', 1, {}),
    (4700055, '(AT) Chymes Battle', 'AbandonedTower_North9', 'AbandonedTower_North9', 39700006, 'Reward Box lvl 4', 1, {}),
]
