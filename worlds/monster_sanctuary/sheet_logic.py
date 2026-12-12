"""Per-chest requirements from the community chest / requirements spreadsheet.

Matched to locations through each chest's vanilla contents (read from the
game's scenes) and added on top of the location's own rule, so they can only
make logic stricter. Generated; the sheet's wording is kept in comments.
"""

sheet_logic: dict[str, str] = {
    '(AT) Center Dark Room - Lower Chest': 'DR & To',  # DR + To
    '(AT) Center Dark Room - Upper Chest': 'DR & To',  # DR + To
    '(AT) Center Diamond Chest': 'DBA',  # DB+
    '(AT) Center Lightning Orb Chest': 'LO',  # LO
    '(AT) Center Switch Chest 1': 'GS & HB',  # GS + HB
    '(AT) Center Switch Chest 2': 'GS & HB',  # GS + HB
    '(AT) Center Timed Chest': 'M',  # Timed, M
    '(AT) East Invisible Platform Chest': 'IP',  # SV
    '(AT) Final - Reward Box Chest': 'BW',  # Boss + BW
    '(AT) North Hidden Room 1': 'BW',  # BW
    '(AT) North Ice Orb Chest': 'IO',  # IO
    '(AT) South East Climb': 'GS',  # GS
    '(AT) South Fire Orb Chest': 'BW & FO',  # BW + FO
    '(AT) South Grapple Chest': 'GA',  # GA
    '(AT) South Hidden Room': 'BW',  # BW
    '(AT) South Morph Ball Room 1': 'NC',  # NC
    '(AT) South Water Orb Chest': 'WO',  # WO
    '(AW) Dark Caves - Vertical Shaft': 'DR',  # DR
    '(AW) Door Puzzle 1': 'IV',  # IV
    '(AW) East - Lightning Orb Chest': 'LO',  # LO
    '(AW) East - Scaffold Chest 2': 'DL',  # DL
    '(AW) South - Back of Brutus': 'DLA',  # DL+
    '(AW) South 1 - Hide Chest': 'BW',  # BW
    '(AW) South Dark Room': 'DR',  # DR
    '(AW) South Glowfly Room 1': 'DR',  # DR
    '(AW) South Hidden 1 - Gold Chest': 'BW & DLA',  # BW + DL+
    '(AW) Torches Room 2': 'To',  # To
    '(AW) Upper East - Chest 1': 'DLA',  # DL+
    '(AW) Upper East - Grapple Chest': 'DLA & GA',  # DL+ + GA
    '(AW) West Caves - Breakable Wall': 'BW',  # BW
    '(AW) West Deep Caves - Dark Room': 'DR | To',  # DR or To
    '(AW) West Deep Caves - Spike Fall Chest 1': 'DL',  # DL
    '(AW) West Deep Caves - Spore Shroud Chest': 'MV',  # MV
    '(AW) West Deep Caves - Vines Chest': 'IV',  # IV
    '(AW) West Deep Caves Spike Room': 'IV',  # IV
    '(AW) West Jump Puzzle 2': 'BW',  # BW
    '(BB) North Morph Ball Tunnel': 'NC',  # NC
    '(BB) South Room - Levitate Chest': 'BB',  # BB
    '(BB) South Room - Underwater Chest': 'S',  # S
    '(BB) West Room - Center Chest 2': 'SA',  # S+
    '(BB) West Room - Eastern Chest': 'SA',  # S+
    '(BB) Worm Room - Upper Chest': 'IP',  # SV
    '(BC) Central Hidden Area': 'BW',  # BW
    '(BC) Crystal Room - Middle Ledge Chest': '(DL & IV) | (DJ & IV)',  # DL + IV or DJ + IV
    '(BC) Crystal Room - Upper Ledge Chest 1': 'DJ',  # DJ
    '(BC) Crystal Room - Upper Ledge Chest 2': 'DJ',  # DJ
    '(BC) Levitate Room 1': 'BB',  # BB
    '(BC) Levitate Room 2': 'BB',  # BB
    '(BC) North Fork': 'DJ',  # DJ
    '(BC) North Fork - Cape Chest': 'DJ',  # DJ
    '(BC) North Fork - East Ledge Chest': 'DL | GS | DJ',  # DL or GS or DJ
    '(BC) North Fork - Ground Switch Chest': 'GS',  # GS
    '(BC) North Fork - Nook Chest': 'BW',  # BW
    '(BC) Platforms - Breakable Wall Chest': 'BW',  # BW
    '(BC) Platforms - Ledge Chest': 'DJ | BCS',  # DJ (or the switch room's platforms, as in the original logic)
    '(BC) South Big Rock Room': 'GSA',  # GS+
    '(BC) South Jump Puzzle Room 2': 'DJ',  # DJ
    '(BC) Specter Hallway - Earth Orb Chest': 'EO',  # EO
    '(BC) Specter Hallway - Lightning Orb Chest': 'LO',  # LO
    '(BC) Sun Palace Entrance - Switch Puzzle Chest': 'GS & HB',  # GS + HB Puzzle
    '(BC) Upper South Vertical': 'DL | GS | DJ',  # DL or GS or DJ
    '(BC) West Waters - Breakable Walls Chest': 'BW',  # BW
    '(BC) West Waters 5 - Diadem Chest': 'DR | (DJ & DL)',  # DR or DJ + DL
    '(BC) West Waters Hidden - Crystal Shard Chest': 'SA',  # S+
    '(FW) Caves 12 - Torch Chest': 'TaA',  # Ta+
    '(FW) Caves 4 - Silk Chest': 'GA',  # GA
    '(FW) Center Jungle - Crumble Bridge Chest': 'BW & BWA',  # BW + Charging Mount
    '(FW) East Caves Large Room - NE Chest': 'BW',  # BW
    '(FW) East Caves Large Room - West Chest': 'MV',  # MV
    '(FW) East Jungle - Beneath Mushrooms': 'Ta & BW',  # Ta + BW
    '(FW) East Tar Pits Vertical - Upper Chest': 'Ta',  # Ta
    '(FW) Magic Vine Maze - Lower Chest': 'MV & BW',  # MV + BW
    '(FW) Magic Vine Maze - Middle Chest': 'MV',  # MV
    '(FW) Magma Chamber Entrance': 'BW',  # BW
    '(FW) North Center Climb - Diamond Blocks 1': 'BWA',  # Charging Mount
    '(FW) North East Climb': 'MW',  # MW
    '(FW) North East Tar Pits': 'Ta',  # Ta
    '(FW) South Caves Dark Room': 'DRA | (M & DR)',  # Sonar Mount or M + DR
    '(FW) South Climb - Puzzle Chest': 'IVA & HB',  # IV+ + HB
    '(FW) South Waters - Currents Chest': 'SA',  # S+
    '(FW) South Waters - Dual Mobility Chest': 'TaA',  # Dual Mobility
    '(FW) South Waters - Hidden Room': 'SA',  # S+
    '(FW) Terradrile Lair - East Chest': 'NC & BWA',  # NC + Charging Mount
    '(FW) Terradrile Lair Vertical': 'BWA',  # BW+
    '(FW) West Caves - Levitate Chest': 'BB',  # BB
    '(HB) Center 3 - Big Potion Chest': 'BW',  # BW
    '(HB) Central - Fast Currents Chest 3': 'SA',  # S+
    '(HB) East - Middle Ledge Chest 1': 'BW',  # BW
    '(HB) East 2 - Shell Chest': 'S & DL',  # S + DL
    '(HB) East Hidden': 'NC',  # NC
    '(HB) West - Fast Currents Chest': 'SA',  # S+
    '(MC) Center - Below Lava Pit': 'BW',  # BW
    '(MC) Center - Invisible Platform Chest 1': 'IP & DL',  # SV + DL
    '(MC) Center - Invisible Platform Chest 2': 'IP & DL',  # SV + DL
    '(MC) Center - Lava Puddle Chest': 'DL',  # DL
    '(MC) Crumble Bridge Puzzle - Upper Chest': 'DLA & GS',  # DL+ + GS
    '(MC) Crumbling Bridge': 'M',  # M
    '(MC) East - Behind Diamond Block': 'DBA',  # DB+
    '(MC) Forgotten World Exit - Crumble Bridge Chest': 'M',  # M
    '(MC) South Vertical Shaft - Grapple Chest': 'GA',  # GA
    '(MC) West - Ledge Chest': 'DLA',  # DL+
    '(MP) Catzerker Ledge Chest': 'IV',  # IV
    '(MP) Chest Above Monolith': 'DL | DJ',  # DL or DJ
    '(MP) East of Buran - Ledge Chest': 'DJ & DL',  # DJ + DL
    '(MP) East of Crystal Room - Ledge Chest': 'BW',  # BW
    '(MP) Fire Orb Chest': 'FO',  # FO
    '(MP) Manticorb Room': '(DJ & DL) | (DJ & GS)',  # DJ + DL or DJ + GS
    '(MP) Music Wall Chest': 'MW',  # MW
    '(MP) Narrow Corridor Room': 'NC',  # NC
    '(MP) Platform Warp Room Chest': 'IV',  # IV
    '(MP) Snowy Peaks Entrance': '(DJ & DL) | M',  # DJ + DL or M
    '(MP) Tutorial Chest Behind Breakable Wall': 'BW',  # BW
    '(MP) Tutorial Chest on Upper Ledge': 'DL | DJ',  # DL or DJ
    '(MP) Warp Room Behind Vines (1)': 'IV',  # IV
    '(MP) West Hidden Area': 'BW',  # BW
    '(MW) Before Golem Merchant': 'FOA',  # Timed, FO+
    '(MW) Hidden Clock Room': 'BB',  # BB
    '(MW) Hidden Clock Room - Levitate Chest 2': 'BB',  # BB
    '(MW) South - Behind Diamond Block': 'DBA',  # DB+
    '(MW) Timed Lever Puzzle 2': 'M',  # M
    '(SD) Big Rock Room - Behind Gate': 'GSA',  # GS+
    '(SD) Central Dark Room': 'DR',  # DR
    '(SD) East Dark Corridor': 'DR',  # DR
    '(SD) East Sewer - Central Ledge': 'DR & DJ',  # DR + DJ
    '(SD) Jail Hidden Area': 'BW',  # BW
    '(SD) Library Hidden Area 1': 'NC',  # NC
    '(SD) Library Hidden Area 2': 'NC',  # NC
    '(SD) North Dark Room': 'DR',  # DR
    '(SD) West Hidden - Breakable Wall': 'BW',  # BW
    '(SD) West Hidden - Nook': 'BW',  # BW
    '(SD) Workshop Entrance': 'DLA | MA',  # DL+ or M+
    '(SNP) Dracozul Climb - Upper Chest': 'DBA',  # DB+
    '(SNP) East - Floating Platform Chest': 'BW | DLA',  # BW or DL+
    '(SNP) East Dark - Claws Chest': 'WU & DR & DL',  # WU + DR + DL
    '(SNP) East Hills - Breakable Walls Chest': 'BW',  # BW
    '(SNP) East Mountain - Underwater Chest': 'WU',  # WU
    '(SNP) East Mountain - Water Orb Chest': '(GS & WO) | (BW & WO)',  # GS + WO or BW + WO
    '(SNP) East Mountain 5 - Helmet Chest': 'DL & BW',  # DL + BW
    '(SNP) East Mountain Peak - Floating Ledge Chest': 'DL',  # DL
    '(SNP) West Cave - Ice Orb Chest': 'IO',  # IO
    '(SNP) West Cave - Middle Chest': 'BW',  # BW
    '(SNP) West Mountain - Ice Orb Chest': 'IOA',  # IO+
    '(SNP) West Mountain 7 - Crimson Gem Chest': 'DL & BW',  # DL + BW
    '(SNP) West Mountain 7 - Gold Chest': 'IP',  # SV
    '(SNP) West Mountain Peak - Hidden Area Chest': 'DL | DLA',  # DL or DL+
    '(SNP) West Mountain Peak - Ledge Chest': 'DL',  # DL
    '(SUN) Blue Cave Entrance 1': 'LO | EO',  # LO or EO
    '(SUN) Blue Cave Entrance 2': 'LO | EO',  # LO or EO
    '(SUN) Blue Cave Entrance 3': 'LO | EO',  # LO or EO
    '(SUN) Central Sewer - Central Chest': 'DLA',  # DL+
    '(SUN) Central Sewer - Lower East Chest': 'DLA',  # DL+
    '(SUN) East - Lever Chest': 'DLA',  # DL+
    '(SUN) East - Water Orb Chest': 'WO',  # WO
    '(SUN) Slime Statue Room - Switch Chest': 'HB & BW',  # HB + BW
    '(SUN) South - Fire Orb Chest': 'FO & IO',  # FO + IO
    '(SUN) South - Ice Orb Chest': 'FO & IO',  # FO + IO
    '(SUN) West - Floating Ledge Chest': 'DLA',  # DL+
    '(SUN) West - Mount Door Chest': 'M',  # M
    '(SUN) West Pool - Platform Chest': 'DLA',  # DL+
    '(SUN) West Sewers - Heavy Block Chest': 'HB',  # HB
    '(SUN) West Sewers - Maze Chest 2': 'S',  # S
    '(SUN) West Sewers East Hidden Area': 'GA',  # GA
    '(SUN) West Sewers West Hidden Area 1': 'BW',  # BW
    '(SUN) West Sewers West Hidden Area 2': 'BW',  # BW
    '(UW) Center Cave': 'BW',  # BW
    '(UW) Crystal Room': 'GA & DL',  # GA + DL
    '(UW) East Catacomb - Basement Chest 1': 'GA & HB',  # GA + HB
    '(UW) East Catacomb - Basement Chest 2': 'GA',  # GA
    '(UW) East Catacomb - Peak Chest 1': 'GSA',  # GS+
    '(UW) East Catacomb - Peak Chest 2': 'GSA',  # GS+
    '(UW) Morph Ball Room 1': 'NC',  # NC
    '(UW) Morph Ball Room 2': 'NC',  # NC
    '(UW) West Catacomb - East Roof': 'GA',  # GA
    '(UW) West Catacomb - Treasure Room 1': 'BW',  # BW
}
