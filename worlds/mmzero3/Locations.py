from typing import Callable, Container, Dict, List, NamedTuple, Optional, Set, TYPE_CHECKING

from BaseClasses import Location

from .data import Data

if TYPE_CHECKING:
    from . import MMZero3World


class MMZero3Location(Location):
    game = "Mega Man Zero 3"


class MMZero3LocationData(NamedTuple):
    region: str
    address: Optional[int] = None
    can_create: Callable[["MMZero3World"], bool] = lambda world: True
    locked_item: Optional[str] = None


# Stage names as they appear in game order
stage_names = [
    "Derelict Spacecraft", "Aegis Volcano Base", "Oceanic Highway Ruins",
    "Weapons Repair Factory", "Old Residential", "Missile Factory",
    "Twilight Desert", "Forest of Anatre", "Frontline Ice Base",
    "Area X-2", "Energy Facility", "Snowy Plains",
    "Sunken Library", "Giant Elevator", "Sub Arcadia"
]

def extra_life_sanity_on(world: "MMZero3World") -> bool:
    return world.options.extra_life_sanity.value

def itemsanity_on(world: "MMZero3World") -> bool:
    return world.options.itemsanity.value

def legacy_stages_on(world: "MMZero3World") -> bool:
    return world.options.legacy_stages.value

def legacy_extra_life_sanity_on(world: "MMZero3World") -> bool:
    return world.options.legacy_stages.value and world.options.extra_life_sanity.value

def legacy_itemsanity_on(world: "MMZero3World") -> bool:
    return world.options.legacy_stages.value and world.options.itemsanity.value

location_data_table: Dict[str, MMZero3LocationData] = {

    "Resistance Base 023: Room 02D - 1 Story Progress": MMZero3LocationData(region="Resistance Base 2", address=23),
    "Resistance Base 044: Talk to Rocinolle - 2 Story Progress": MMZero3LocationData(region="Resistance Base 3", address=44),
    "Resistance Base 058: Talk to Right Tower Soldier": MMZero3LocationData(region="Resistance Base 1", address=58),
    "Resistance Base 092: Talk to Cerveau": MMZero3LocationData(region="Resistance Base 1", address=92),
    "Resistance Base 099: Room 03D": MMZero3LocationData(region="Resistance Base 1", address=99),
    "Resistance Base 106: Left Corner of Rooftop": MMZero3LocationData(region="Resistance Base 1", address=106),
    "Resistance Base 107: Talk to Andrew - 1 Story Progress": MMZero3LocationData(region="Resistance Base 2", address=107),
    "Resistance Base 116: Talk to Alouette - 1 Story Progress": MMZero3LocationData(region="Resistance Base 2", address=116),
    "Resistance Base 165: Near Alouette": MMZero3LocationData(region="Resistance Base 1", address=165),
    "Resistance Base 166: Near Cerveau": MMZero3LocationData(region="Resistance Base 1", address=166),
    "Resistance Base 167: Talk to Rocinolle": MMZero3LocationData(region="Resistance Base 1", address=167),
    "Resistance Base 168: 2nd Floor Hall": MMZero3LocationData(region="Resistance Base 1", address=168),
    "Resistance Base 169: Talk to Hibou - 1 Story Progress": MMZero3LocationData(region="Resistance Base 2", address=169),
    "Resistance Base 170: Near Rocinolle": MMZero3LocationData(region="Resistance Base 1", address=170),
    "Resistance Base 171: Left Room on 1st Floor": MMZero3LocationData(region="Resistance Base 1", address=171),
    "Resistance Base 172: Right Room on 1st Floor": MMZero3LocationData(region="Resistance Base 1", address=172),
    "Resistance Base 173: Talk to Hirondelle - 1 Story Progress": MMZero3LocationData(region="Resistance Base 2", address=173),
    "Resistance Base 174: Talk to Doigt - 1 Story Progress": MMZero3LocationData(region="Resistance Base 2", address=174),
    "Resistance Base 175: Talk to Menart": MMZero3LocationData(region="Resistance Base 1", address=175),
    "Resistance Base 176: Near Pic": MMZero3LocationData(region="Resistance Base 1", address=176),

    "Derelict Spacecraft 133: 5th Grand Cannon Kill": MMZero3LocationData(region="Derelict Spacecraft", address=133),
    "Derelict Spacecraft 140: 3rd Shrimpolin Kill": MMZero3LocationData(region="Derelict Spacecraft", address=140),
    "Derelict Spacecraft 158: 4th Shotcounter Kill": MMZero3LocationData(region="Derelict Spacecraft", address=158),
    "Derelict Spacecraft 156: 4th Batring Kill": MMZero3LocationData(region="Derelict Spacecraft", address=156),
    "Derelict Spacecraft (1) 024: 1st Pit Secret Wall": MMZero3LocationData(region="Derelict Spacecraft", address=24),
    "Derelict Spacecraft (2) 037: Ledge Past Entrance": MMZero3LocationData(region="Derelict Spacecraft", address=37),
    "Derelict Spacecraft (3) 050: Ice Side Room": MMZero3LocationData(region="Derelict Spacecraft", address=50),
    "Derelict Spacecraft (4) 101: Ledge in Top Right": MMZero3LocationData(region="Derelict Spacecraft", address=101),
    "Derelict Spacecraft (5) 111: Final Ascent Bottom": MMZero3LocationData(region="Derelict Spacecraft", address=111),
    "Derelict Spacecraft (6) 007: Final Ascent Ledge": MMZero3LocationData(region="Derelict Spacecraft", address=7),
    
    "Aegis Volcano Base 141: 3rd Volcaire Kill": MMZero3LocationData(region="Aegis Volcano Base", address=141),
    "Aegis Volcano Base 146: 4th Lamplort Kill": MMZero3LocationData(region="Aegis Volcano Base", address=146),
    "Aegis Volcano Base (1) 047: Ledge Above Lava": MMZero3LocationData(region="Aegis Volcano Base", address=47),
    "Aegis Volcano Base (2) 102: 1st Box Inside": MMZero3LocationData(region="Aegis Volcano Base", address=102),
    "Aegis Volcano Base (3) 026: Platform Above 1st Room": MMZero3LocationData(region="Aegis Volcano Base", address=26),
    "Aegis Volcano Base (4) 114: Push 1st Container": MMZero3LocationData(region="Aegis Volcano Base", address=114),
    "Aegis Volcano Base (5) 073: Platform After Pushed Container": MMZero3LocationData(region="Aegis Volcano Base", address=73),
    "Aegis Volcano Base (6) 152: 10th Crossbyne Kill (Miniboss)": MMZero3LocationData(region="Aegis Volcano Base", address=152),
    "Aegis Volcano Base (7) 072: Lamplort Box": MMZero3LocationData(region="Aegis Volcano Base", address=72),
    "Aegis Volcano Base (8) 008: Top Gabyoall Box": MMZero3LocationData(region="Aegis Volcano Base", address=8),
    
    "Oceanic Highway Ruins 159: 4th Sharkseal X Kill": MMZero3LocationData(region="Oceanic Highway Ruins", address=159),
    "Oceanic Highway Ruins 161: 3rd Icebon Kill": MMZero3LocationData(region="Oceanic Highway Ruins", address=161),
    "Oceanic Highway Ruins 160: 4th Shelluno Kill": MMZero3LocationData(region="Oceanic Highway Ruins", address=160),
    "Oceanic Highway Ruins (1) 005: 1st Pit Breakable": MMZero3LocationData(region="Oceanic Highway Ruins", address=5),
    "Oceanic Highway Ruins (2) 075: 1st Underwater Pit": MMZero3LocationData(region="Oceanic Highway Ruins", address=75),
    "Oceanic Highway Ruins (3) 009: Above Cyber Door": MMZero3LocationData(region="Oceanic Highway Ruins", address=9),
    "Oceanic Highway Ruins (4) 059: Above 1st Spike Wall": MMZero3LocationData(region="Oceanic Highway Ruins", address=59),
    "Oceanic Highway Ruins (5) 079: Miniboss Kill": MMZero3LocationData(region="Oceanic Highway Ruins", address=79),
    "Oceanic Highway Ruins (6) 049: Spiked Platforms": MMZero3LocationData(region="Oceanic Highway Ruins", address=49),
    "Oceanic Highway Ruins (7) 113: Left of Final Button": MMZero3LocationData(region="Oceanic Highway Ruins", address=113),
    
    "Weapons Repair Factory 147: 5th Lemmingles Kill": MMZero3LocationData(region="Weapons Repair Factory", address=147),
    "Weapons Repair Factory 131: 5th Deathlock Kill": MMZero3LocationData(region="Weapons Repair Factory", address=131),
    "Weapons Repair Factory 052: 3rd Lemmingles Generator Kill": MMZero3LocationData(region="Weapons Repair Factory", address=52),
    "Weapons Repair Factory (1) 012: Below 3rd Hammer": MMZero3LocationData(region="Weapons Repair Factory", address=12),
    "Weapons Repair Factory (2) 115: Hit 3rd Hammer": MMZero3LocationData(region="Weapons Repair Factory", address=115),
    "Weapons Repair Factory (3) 104: Past 4th Hammer": MMZero3LocationData(region="Weapons Repair Factory", address=104),
    "Weapons Repair Factory (4) 093: Miniboss Kill": MMZero3LocationData(region="Weapons Repair Factory", address=93),
    "Weapons Repair Factory (5) 100: Behind Lemmingles Generator": MMZero3LocationData(region="Weapons Repair Factory", address=100),
    "Weapons Repair Factory (6) 084: Conveyor Descent Ledge": MMZero3LocationData(region="Weapons Repair Factory", address=84),
    "Weapons Repair Factory (7) 053: Ladder Into Junk": MMZero3LocationData(region="Weapons Repair Factory", address=53),
    
    "Old Residential 145: 5th Seimeran Kill": MMZero3LocationData(region="Old Residential", address=145),
    "Old Residential 135: 3rd Pillar Cannon Kill": MMZero3LocationData(region="Old Residential", address=135),
    "Old Residential (1) 039: 1st Door": MMZero3LocationData(region="Old Residential", address=39),
    "Old Residential (2) 001: Stump Door": MMZero3LocationData(region="Old Residential", address=1),
    "Old Residential (3) 112: Floor Breakables": MMZero3LocationData(region="Old Residential", address=112),
    "Old Residential (4) 074: Left Fork Door": MMZero3LocationData(region="Old Residential", address=74),
    "Old Residential (5) 067: Miniboss Kill": MMZero3LocationData(region="Old Residential", address=67),
    "Old Residential (6) 028: Box After Bombers": MMZero3LocationData(region="Old Residential", address=28),
    "Old Residential (7) 048: Top Right Secret Door": MMZero3LocationData(region="Old Residential", address=48),
    "Old Residential (8) 013: 2 Pits Left of Secret Door Exit": MMZero3LocationData(region="Old Residential", address=13),

    "Missile Factory 139: 4th Eye Cannon Kill": MMZero3LocationData(region="Missile Factory", address=139),
    "Missile Factory 127: 4th Pantheon Guardian Kill": MMZero3LocationData(region="Missile Factory", address=127),
    "Missile Factory 138: 4th Generator Cannon Kill": MMZero3LocationData(region="Missile Factory", address=138),
    "Missile Factory 098: 6th Generator Cannon Spawn Kill": MMZero3LocationData(region="Missile Factory", address=98),
    "Missile Factory (1) 057: Spiky Side Room": MMZero3LocationData(region="Missile Factory", address=57),
    "Missile Factory (2) 030: By Cyber Door": MMZero3LocationData(region="Missile Factory", address=30),
    "Missile Factory (3) 090: 2nd Conveyor Slopes Ledge": MMZero3LocationData(region="Missile Factory", address=90),
    "Missile Factory (4) 055: Left of 2nd Conveyor Slope": MMZero3LocationData(region="Missile Factory", address=55),
    "Missile Factory (5) 117: Above 2nd Conveyor Slope": MMZero3LocationData(region="Missile Factory", address=117),
    "Missile Factory (6) 021: Top Left Ledge": MMZero3LocationData(region="Missile Factory", address=21),
    
    "Twilight Desert 091: 5th Shrimpolin Kill": MMZero3LocationData(region="Twilight Desert", address=91),
    "Twilight Desert 153: 5th Flopper Kill": MMZero3LocationData(region="Twilight Desert", address=153),
    "Twilight Desert 154: 5th PurpleNerple Kill": MMZero3LocationData(region="Twilight Desert", address=154),
    "Twilight Desert (1) 085: After Long Quicksand": MMZero3LocationData(region="Twilight Desert", address=85),
    "Twilight Desert (2) 089: Miniboss Kill": MMZero3LocationData(region="Twilight Desert", address=89),
    "Twilight Desert (3) 031: Above 1st Pillar Cannon": MMZero3LocationData(region="Twilight Desert", address=31),
    "Twilight Desert (4) 022: Above 2nd Cyber Door": MMZero3LocationData(region="Twilight Desert", address=22),
    "Twilight Desert (5) 105: After 1st Helicopter": MMZero3LocationData(region="Twilight Desert", address=105),
    "Twilight Desert (6) 118: After 1st Helicopter": MMZero3LocationData(region="Twilight Desert", address=118),
    "Twilight Desert (7) 065: 2nd Helicopter Kill": MMZero3LocationData(region="Twilight Desert", address=65),
    
    "Forest of Anatre 157: 5th Mellnet Kill": MMZero3LocationData(region="Forest of Anatre", address=157),
    "Forest of Anatre 134: 7th Tile Cannon Kill": MMZero3LocationData(region="Forest of Anatre", address=134),
    "Forest of Anatre (1) 063: Treetops Above Start": MMZero3LocationData(region="Forest of Anatre", address=63),
    "Forest of Anatre (2) 002: Ledge Above 1st Door": MMZero3LocationData(region="Forest of Anatre", address=2),
    "Forest of Anatre (3) 071: 3rd Button Lower Path": MMZero3LocationData(region="Forest of Anatre", address=71),
    "Forest of Anatre (4) 014: Above 7th Button": MMZero3LocationData(region="Forest of Anatre", address=14),
    "Forest of Anatre (5) 119: 7th Button Lower Path": MMZero3LocationData(region="Forest of Anatre", address=119),
    "Forest of Anatre (6) 108: 8th Button Spike Pit": MMZero3LocationData(region="Forest of Anatre", address=108),
    "Forest of Anatre (7) 076: Above 9th Button": MMZero3LocationData(region="Forest of Anatre", address=76),
    "Forest of Anatre (8) 040: Breakables Below Boss Room": MMZero3LocationData(region="Forest of Anatre", address=40),
    
    "Frontline Ice Base 132: 3rd Gyro Cannon Kill": MMZero3LocationData(region="Frontline Ice Base", address=132),
    "Frontline Ice Base 128: 3rd Pantheon Aqua Kill": MMZero3LocationData(region="Frontline Ice Base", address=128),
    "Frontline Ice Base 136: 3rd Heavy Cannon Kill": MMZero3LocationData(region="Frontline Ice Base", address=136),
    "Frontline Ice Base (1) 066: Top Route Tower": MMZero3LocationData(region="Frontline Ice Base", address=66),
    "Frontline Ice Base (2) 109: Top Route Indoor Ledge": MMZero3LocationData(region="Frontline Ice Base", address=109),
    "Frontline Ice Base (3) 015: Top Route Pipe Passage": MMZero3LocationData(region="Frontline Ice Base", address=15),
    "Frontline Ice Base (4) 032: Ledge Before 2nd Door": MMZero3LocationData(region="Frontline Ice Base", address=32),
    "Frontline Ice Base (5) 035: Ledge After 2nd Door": MMZero3LocationData(region="Frontline Ice Base", address=35),
    "Frontline Ice Base (6) 120: Heavy Cannon Box": MMZero3LocationData(region="Frontline Ice Base", address=120),
    "Frontline Ice Base (7) 068: Final Ascent": MMZero3LocationData(region="Frontline Ice Base", address=68),
    
    "Area X-2 137: 4th Capsule Cannon Kill": MMZero3LocationData(region="Area X-2", address=137),
    "Area X-2 (1) 110: 1st Descent Ledge": MMZero3LocationData(region="Area X-2", address=110),
    "Area X-2 (2) 121: 1st Descent Bottom": MMZero3LocationData(region="Area X-2", address=121),
    "Area X-2 (3) 062: Ledge Above Platforms": MMZero3LocationData(region="Area X-2", address=62),
    "Area X-2 (4) 034: 1st Ascent Top": MMZero3LocationData(region="Area X-2", address=34),
    "Area X-2 (5) 042: Spiky Ascent Bottom": MMZero3LocationData(region="Area X-2", address=42),
    "Area X-2 (6) 070: Spiky Ascent Middle": MMZero3LocationData(region="Area X-2", address=70),
    "Area X-2 (7) 077: Spiky Ascent Top": MMZero3LocationData(region="Area X-2", address=77),
    "Area X-2 (8) 069: Platforms Side Room (Lower)": MMZero3LocationData(region="Area X-2", address=69),
    "Area X-2 (9) 061: Platforms Side Room (Upper)": MMZero3LocationData(region="Area X-2", address=61),
    
    "Energy Facility 155: 9th Mothjiro Kill": MMZero3LocationData(region="Energy Facility", address=155),
    "Energy Facility 150: 4th Snakecord Kill": MMZero3LocationData(region="Energy Facility", address=150),
    "Energy Facility (1) 056: Box Past 1st Cyber Door": MMZero3LocationData(region="Energy Facility", address=56),
    "Energy Facility (2) 124: 1st Ascent Right Path": MMZero3LocationData(region="Energy Facility", address=124),
    "Energy Facility (3) 082: Box After 1st Ascent": MMZero3LocationData(region="Energy Facility", address=82),
    "Energy Facility (4) 149: Miniboss Kill": MMZero3LocationData(region="Energy Facility", address=149),
    "Energy Facility (5) 064: Girder Ride Left": MMZero3LocationData(region="Energy Facility", address=64),
    "Energy Facility (6) 095: Girder Ride Right": MMZero3LocationData(region="Energy Facility", address=95),
    "Energy Facility (7) 078: Snakecord Guarded Secret Wall": MMZero3LocationData(region="Energy Facility", address=78),
    "Energy Facility (8) 004: Girder Maze Top Left": MMZero3LocationData(region="Energy Facility", address=4),
    
    "Snowy Plains 162: 4th Shellcrawler Kill": MMZero3LocationData(region="Snowy Plains", address=162),
    "Snowy Plains 130: 4th Pantheon Base Kill": MMZero3LocationData(region="Snowy Plains", address=130),
    "Snowy Plains (1) 003: 2nd Slope Secret Wall": MMZero3LocationData(region="Snowy Plains", address=3),
    "Snowy Plains (2) 029: 1st Rail Set Start": MMZero3LocationData(region="Snowy Plains", address=29),
    "Snowy Plains (3) 025: 1st Rail Set Middle": MMZero3LocationData(region="Snowy Plains", address=25),
    "Snowy Plains (4) 103: 1st Rail Set 2nd Pit Secret Wall": MMZero3LocationData(region="Snowy Plains", address=103),
    "Snowy Plains (5) 046: 5th Miniboss Snowball Kill": MMZero3LocationData(region="Snowy Plains", address=46),
    "Snowy Plains (6) 060: Miniboss Kill": MMZero3LocationData(region="Snowy Plains", address=60),
    "Snowy Plains (7) 123: 2nd Rail Set Start": MMZero3LocationData(region="Snowy Plains", address=123),
    "Snowy Plains (8) 086: 2nd Rail Set Middle": MMZero3LocationData(region="Snowy Plains", address=86),
    
    "Sunken Library (1) 125: Ledge Above 1st Pool": MMZero3LocationData(region="Sunken Library", address=125),
    "Sunken Library (2) 051: Under 2nd Pool": MMZero3LocationData(region="Sunken Library", address=51),
    "Sunken Library (3) 043: Last Exposed Wire": MMZero3LocationData(region="Sunken Library", address=43),
    "Sunken Library (4) 033: Past Exposed Wires": MMZero3LocationData(region="Sunken Library", address=33),
    "Sunken Library (5) 094: End of 1st Passage": MMZero3LocationData(region="Sunken Library", address=94),
    "Sunken Library (6) 096: Above 1st Door": MMZero3LocationData(region="Sunken Library", address=96),
    "Sunken Library 010: Dr. Weil Data": MMZero3LocationData(region="Sunken Library", address=10),
    "Sunken Library 017: Omega Data": MMZero3LocationData(region="Sunken Library", address=17),
    "Sunken Library 016: Dark Elf Data": MMZero3LocationData(region="Sunken Library", address=16),
    "Sunken Library 018: Elf Wars Data": MMZero3LocationData(region="Sunken Library", address=18),
    
    "Giant Elevator 148: 5th Cattatank Kill": MMZero3LocationData(region="Giant Elevator", address=148),
    "Giant Elevator 144: 6th Shotloid Kill": MMZero3LocationData(region="Giant Elevator", address=144),
    "Giant Elevator 129: 4th Pantheon Fist Kill": MMZero3LocationData(region="Giant Elevator", address=129),
    "Giant Elevator (1) 045: 1st Passage High Ledges": MMZero3LocationData(region="Giant Elevator", address=45),
    "Giant Elevator (2) 041: 1st Passage High Ledges": MMZero3LocationData(region="Giant Elevator", address=41),
    "Giant Elevator (3) 080: 1st Passage High Ledges": MMZero3LocationData(region="Giant Elevator", address=80),
    "Giant Elevator (4) 054: 1st Passage High Ledges": MMZero3LocationData(region="Giant Elevator", address=54),
    "Giant Elevator (5) 122: 1st Descent Ledge": MMZero3LocationData(region="Giant Elevator", address=122),
    "Giant Elevator (6) 027: 1st Descent Bottom Left Breakable": MMZero3LocationData(region="Giant Elevator", address=27),
    "Giant Elevator (7) 088: Miniboss Kill": MMZero3LocationData(region="Giant Elevator", address=88),
    
    "Sub Arcadia 163: 5th Cannonhopper Kill": MMZero3LocationData(region="Sub Arcadia", address=163),
    "Sub Arcadia 143: 3rd Petatria Kill": MMZero3LocationData(region="Sub Arcadia", address=143),
    "Sub Arcadia 142: 5th Claveker Kill": MMZero3LocationData(region="Sub Arcadia", address=142),
    "Sub Arcadia (1) 036: 1st Descent Ledge": MMZero3LocationData(region="Sub Arcadia", address=36),
    "Sub Arcadia (2) 081: Platforms Room Under Start": MMZero3LocationData(region="Sub Arcadia", address=81),
    "Sub Arcadia (3) 038: Platforms Room Top Left": MMZero3LocationData(region="Sub Arcadia", address=38),
    "Sub Arcadia (4) 006: Phantom Kill, Cyberspace Top Left": MMZero3LocationData(region="Sub Arcadia", address=6),
    "Sub Arcadia (5) 180: Platforms Room Bottom": MMZero3LocationData(region="Sub Arcadia", address=180),
    "Sub Arcadia (6) 087: Box Past 1st Door": MMZero3LocationData(region="Sub Arcadia", address=87),
    "Sub Arcadia (7) 083: Final Descent Left": MMZero3LocationData(region="Sub Arcadia", address=83),
    
    "Abandoned Research Laboratory 126: 5th Pantheon Hunter Kill": MMZero3LocationData(region="Abandoned Research Laboratory", address=126),
    "Abandoned Research Laboratory (1) 097: 1st Box": MMZero3LocationData(region="Abandoned Research Laboratory", address=97),
    "Abandoned Research Laboratory (2) 177: Ledge Above Spike Zone": MMZero3LocationData(region="Abandoned Research Laboratory", address=177),
    "Abandoned Research Laboratory (3) 151: Ice Zone Box": MMZero3LocationData(region="Abandoned Research Laboratory", address=151),
    "Abandoned Research Laboratory (4) 019: Ice Zone Box": MMZero3LocationData(region="Abandoned Research Laboratory", address=19),
    "Abandoned Research Laboratory (5) 020: Ice Zone Box": MMZero3LocationData(region="Abandoned Research Laboratory", address=20),
    "Abandoned Research Laboratory (6) 178: Ice Zone Alarm Ledge": MMZero3LocationData(region="Abandoned Research Laboratory", address=178),
    "Abandoned Research Laboratory (7) 164: Ice Zone Box": MMZero3LocationData(region="Abandoned Research Laboratory", address=164),
    "Abandoned Research Laboratory (8) 179: Final Section Box": MMZero3LocationData(region="Abandoned Research Laboratory", address=179),
    "Abandoned Research Laboratory (9) 011: Final Section Box": MMZero3LocationData(region="Abandoned Research Laboratory", address=11),

    # Completion conditions. These ones aren't actually related to anything in game,
    # and are just included so that the amount of items and locations stay 1-1
    "Complete Derelict Spacecraft": MMZero3LocationData(region="Derelict Spacecraft", address=181),
    "Complete Aegis Volcano Base": MMZero3LocationData(region="Aegis Volcano Base", address=182),
    "Complete Oceanic Highway Ruins": MMZero3LocationData(region="Oceanic Highway Ruins", address=183),
    "Complete Weapons Repair Factory": MMZero3LocationData(region="Weapons Repair Factory", address=184),
    "Complete Old Residential": MMZero3LocationData(region="Old Residential", address=185),
    "Complete Missile Factory": MMZero3LocationData(region="Missile Factory", address=186),
    "Complete Twilight Desert": MMZero3LocationData(region="Twilight Desert", address=187),
    "Complete Forest of Anatre": MMZero3LocationData(region="Forest of Anatre", address=188),
    "Complete Frontline Ice Base": MMZero3LocationData(region="Frontline Ice Base", address=189),
    "Complete Area X-2": MMZero3LocationData(region="Area X-2", address=190),
    "Complete Energy Facility": MMZero3LocationData(region="Energy Facility", address=191),
    "Complete Snowy Plains": MMZero3LocationData(region="Snowy Plains", address=192),
    "Complete Sunken Library": MMZero3LocationData(region="Sunken Library", address=193),
    "Complete Giant Elevator": MMZero3LocationData(region="Giant Elevator", address=194),
    "Complete Sub Arcadia": MMZero3LocationData(region="Sub Arcadia", address=195),

    "Complete Abandoned Research Laboratory": MMZero3LocationData(
        region="Abandoned Research Laboratory",
        locked_item="Victory",
        address=196,
    ),

    # Chips
    "Collect Ice Body Chip": MMZero3LocationData(region="Oceanic Highway Ruins", address=197),
    "Collect Thunder Body Chip": MMZero3LocationData(region="Weapons Repair Factory", address=198),
    "Collect Flame Body Chip": MMZero3LocationData(region="Aegis Volcano Base", address=199),
    "Collect Light Body Chip": MMZero3LocationData(region="Old Residential", address=200),
    "Collect Absorber Body Chip": MMZero3LocationData(region="Giant Elevator", address=201),
    "Collect Spike Foot Chip": MMZero3LocationData(region="Snowy Plains", address=202),
    "Collect Quick Foot Chip": MMZero3LocationData(region="Area X-2", address=203),
    "Collect Double Jump Foot Chip": MMZero3LocationData(region="Energy Facility", address=204),
    "Collect Shadow Dash Foot Chip": MMZero3LocationData(region="Sunken Library", address=205),

    # EX Skills
    "A+ Rank Clear: Derelict Spacecraft": MMZero3LocationData(region="Derelict Spacecraft", address=206),
    "A+ Rank Clear: Aegis Volcano Base": MMZero3LocationData(region="Aegis Volcano Base", address=207),
    "A+ Rank Clear: Oceanic Highway Ruins": MMZero3LocationData(region="Oceanic Highway Ruins", address=208),
    "A+ Rank Clear: Weapons Repair Factory": MMZero3LocationData(region="Weapons Repair Factory", address=209),
    "A+ Rank Clear: Old Residential": MMZero3LocationData(region="Old Residential", address=210),
    "A+ Rank Clear: Missile Factory": MMZero3LocationData(region="Missile Factory", address=211),
    "A+ Rank Clear: Twilight Desert": MMZero3LocationData(region="Twilight Desert", address=212),
    "A+ Rank Clear: Forest of Anatre": MMZero3LocationData(region="Forest of Anatre", address=213),
    "A+ Rank Clear: Frontline Ice Base": MMZero3LocationData(region="Frontline Ice Base", address=214),
    "A+ Rank Clear: Area X-2": MMZero3LocationData(region="Area X-2", address=215),
    "A+ Rank Clear: Energy Facility": MMZero3LocationData(region="Energy Facility", address=216),
    "A+ Rank Clear: Snowy Plains": MMZero3LocationData(region="Snowy Plains", address=217),
    "A+ Rank Clear: Sunken Library": MMZero3LocationData(region="Sunken Library", address=218),
    "A+ Rank Clear: Giant Elevator": MMZero3LocationData(region="Giant Elevator", address=219),
    "A+ Rank Clear: Sub Arcadia": MMZero3LocationData(region="Sub Arcadia", address=220),

    # Sub Tanks
    "Old Residential Subtank: Top Left Past Bombers": MMZero3LocationData(region="Old Residential", address=221),
    "Forest of Anatre Subtank: Climb Extending Wall": MMZero3LocationData(region="Forest of Anatre", address=222),

    # Weapons
    "Collect Recoil Rod": MMZero3LocationData(region="Resistance Base 1", address=226),
    "Collect Shield Boomerang": MMZero3LocationData(region="Resistance Base 1", address=227),

    # Extra Lives
    "Oceanic Highway Ruins 1-UP: 1st Section Platforms": MMZero3LocationData(region="Oceanic Highway Ruins", address=231, can_create=extra_life_sanity_on),
    "Old Residential 1-UP (1): Right of Fork": MMZero3LocationData(region="Old Residential", address=232, can_create=extra_life_sanity_on),
    "Old Residential 1-UP (2): Left Fork Door": MMZero3LocationData(region="Old Residential", address=233, can_create=extra_life_sanity_on),
    "Missile Factory 1-UP: Towards End of Missile": MMZero3LocationData(region="Missile Factory", address=234, can_create=extra_life_sanity_on),
    "Forest of Anatre 1-UP: In Tree Near Start": MMZero3LocationData(region="Forest of Anatre", address=235, can_create=extra_life_sanity_on),
    "Energy Facility 1-UP: Girder Maze Top Left": MMZero3LocationData(region="Energy Facility", address=236, can_create=extra_life_sanity_on),
    "Snowy Plains 1-UP: Pit Before 2nd Rail Set": MMZero3LocationData(region="Snowy Plains", address=237, can_create=extra_life_sanity_on), 
    "Giant Elevator 1-UP: 1st Passage High Ledges": MMZero3LocationData(region="Giant Elevator", address=238, can_create=extra_life_sanity_on),
    "Sub Arcadia 1-UP: Above Exit Door in Spike Room": MMZero3LocationData(region="Sub Arcadia", address=239, can_create=extra_life_sanity_on),
    "Resistance Base 1-UP: In Locked Room by Andrew": MMZero3LocationData(region="Resistance Base 1", address=240, can_create=extra_life_sanity_on),

    # Minibosses
    "Weapons Repair Factory Miniboss: Bee Server": MMZero3LocationData(region="Weapons Repair Factory", address=242),
    "Oceanic Highway Ruins Miniboss: Modified Pantheon Aqua": MMZero3LocationData(region="Oceanic Highway Ruins", address=243),
    "Old Residential Miniboss: Megamilpa": MMZero3LocationData(region="Old Residential", address=244),
    "Twilight Desert Miniboss: Or Wormer": MMZero3LocationData(region="Twilight Desert", address=245),
    "Snowy Plains Miniboss: Blanc Wormer": MMZero3LocationData(region="Snowy Plains", address=246),
    "Energy Facility Miniboss: Locomo-If": MMZero3LocationData(region="Energy Facility", address=247),
    "Energy Facility Port Room 1: Reactor Core": MMZero3LocationData(region="Energy Facility", address=248),
    "Energy Facility Port Room 2: Reactor Core": MMZero3LocationData(region="Energy Facility", address=249),
    "Giant Elevator Miniboss: Spearook": MMZero3LocationData(region="Giant Elevator", address=250),
    "Sub Arcadia Miniboss: Phantom": MMZero3LocationData(region="Sub Arcadia", address=251),
    "Aegis Volcano Base Miniboss: Crossbynes": MMZero3LocationData(region="Aegis Volcano Base", address=252),

    # Itemsanity:
    "Derelict Spacecraft E-Crystal: Ice Side Room": MMZero3LocationData(region="Derelict Spacecraft", address=301, can_create=itemsanity_on),
    "Derelict Spacecraft Energy: Ledge After Entrance": MMZero3LocationData(region="Derelict Spacecraft", address=302, can_create=itemsanity_on),

    "Aegis Volcano Base E-Crystal (1): Ledge Above Lava": MMZero3LocationData(region="Aegis Volcano Base", address=303, can_create=itemsanity_on),
    "Aegis Volcano Base Energy: Platform Above 1st Room": MMZero3LocationData(region="Aegis Volcano Base", address=304, can_create=itemsanity_on), #mobility
    "Aegis Volcano Base E-Crystal (2): Push 1st Container": MMZero3LocationData(region="Aegis Volcano Base", address=305, can_create=itemsanity_on), #recoil
    "Aegis Volcano Base E-Crystal (3): Push 1st Container": MMZero3LocationData(region="Aegis Volcano Base", address=306, can_create=itemsanity_on), #recoil
    "Aegis Volcano Base E-Crystal (4): After Mini Boss": MMZero3LocationData(region="Aegis Volcano Base", address=307, can_create=itemsanity_on),
    "Aegis Volcano Base E-Crystal (5): Ascent After Mini Boss": MMZero3LocationData(region="Aegis Volcano Base", address=308, can_create=itemsanity_on),
    "Aegis Volcano Base E-Crystal (6): After 2nd Lava Blocks": MMZero3LocationData(region="Aegis Volcano Base", address=309, can_create=itemsanity_on),

    "Oceanic Highway Ruins E-Crystal (1): 1st Pit Breakable": MMZero3LocationData(region="Oceanic Highway Ruins", address=310, can_create=itemsanity_on), #recoil
    "Oceanic Highway Ruins E-Crystal (2): 1st Pit Breakable": MMZero3LocationData(region="Oceanic Highway Ruins", address=311, can_create=itemsanity_on), #recoil
    "Oceanic Highway Ruins E-Crystal (3): 1st Underwater Pit": MMZero3LocationData(region="Oceanic Highway Ruins", address=312, can_create=itemsanity_on),
    "Oceanic Highway Ruins E-Crystal (4): 1st Underwater Pit": MMZero3LocationData(region="Oceanic Highway Ruins", address=313, can_create=itemsanity_on),
    "Oceanic Highway Ruins E-Crystal (5): Above Cyber Door": MMZero3LocationData(region="Oceanic Highway Ruins", address=314, can_create=itemsanity_on),
    "Oceanic Highway Ruins E-Crystal (6): Above Cyber Door": MMZero3LocationData(region="Oceanic Highway Ruins", address=315, can_create=itemsanity_on),
    "Oceanic Highway Ruins Energy (1): 1st Section Platforms": MMZero3LocationData(region="Oceanic Highway Ruins", address=316, can_create=itemsanity_on),
    "Oceanic Highway Ruins Energy (2): Destroy Box Using Boss": MMZero3LocationData(region="Oceanic Highway Ruins", address=317, can_create=itemsanity_on),
    "Oceanic Highway Ruins Energy (3): Platform After 2nd Pressure Pad": MMZero3LocationData(region="Oceanic Highway Ruins", address=318, can_create=itemsanity_on),
    "Oceanic Highway Ruins E-Crystal (7): Spiked Platforms": MMZero3LocationData(region="Oceanic Highway Ruins", address=319, can_create=itemsanity_on),

    "Weapons Repair Factory Energy (1): Before 1st Junk Pit": MMZero3LocationData(region="Weapons Repair Factory", address=320, can_create=itemsanity_on),
    "Weapons Repair Factory E-Crystal (1): Hit 3rd Hammer": MMZero3LocationData(region="Weapons Repair Factory", address=321, can_create=itemsanity_on), #recoil
    "Weapons Repair Factory E-Crystal (2): Hit 3rd Hammer": MMZero3LocationData(region="Weapons Repair Factory", address=322, can_create=itemsanity_on), #recoil
    "Weapons Repair Factory Energy (2): In Junk Pit": MMZero3LocationData(region="Weapons Repair Factory", address=323, can_create=itemsanity_on),
    "Weapons Repair Factory E-Crystal (3): Before Mini Boss Door": MMZero3LocationData(region="Weapons Repair Factory", address=324, can_create=itemsanity_on),
    "Weapons Repair Factory E-Crystal (4): Before Mini Boss Door": MMZero3LocationData(region="Weapons Repair Factory", address=325, can_create=itemsanity_on),
    "Weapons Repair Factory Energy (3): After Mini Boss": MMZero3LocationData(region="Weapons Repair Factory", address=326, can_create=itemsanity_on),
    "Weapons Repair Factory E-Crystal (5): Before Conveyor Descent": MMZero3LocationData(region="Weapons Repair Factory", address=327, can_create=itemsanity_on),
    "Weapons Repair Factory E-Crystal (6): Before Conveyor Descent": MMZero3LocationData(region="Weapons Repair Factory", address=328, can_create=itemsanity_on),
    "Weapons Repair Factory E-Crystal (7): Ladder Into Junk": MMZero3LocationData(region="Weapons Repair Factory", address=329, can_create=itemsanity_on),

    "Old Residential E-Crystal (1): Stump Door": MMZero3LocationData(region="Old Residential", address=330, can_create=itemsanity_on), #fire
    "Old Residential Energy (1): Stump Door": MMZero3LocationData(region="Old Residential", address=331, can_create=itemsanity_on), #fire
    "Old Residential E-Crystal (2): Above 1st Door": MMZero3LocationData(region="Old Residential", address=332, can_create=itemsanity_on),
    "Old Residential E-Crystal (3): Above 1st Door": MMZero3LocationData(region="Old Residential", address=333, can_create=itemsanity_on),
    "Old Residential E-Crystal (4): Door After Cutscene": MMZero3LocationData(region="Old Residential", address=334, can_create=itemsanity_on), #fire
    "Old Residential E-Crystal (5): Door After Cutscene": MMZero3LocationData(region="Old Residential", address=335, can_create=itemsanity_on), #fire
    "Old Residential E-Crystal (6): Door After Cutscene": MMZero3LocationData(region="Old Residential", address=336, can_create=itemsanity_on), #fire
    "Old Residential Energy (2): Top Right Secret Door": MMZero3LocationData(region="Old Residential", address=337, can_create=itemsanity_on),
    "Old Residential E-Crystal (7): Top Right Secret Door": MMZero3LocationData(region="Old Residential", address=338, can_create=itemsanity_on),
    "Old Residential E-Crystal (8): Top Right Secret Door": MMZero3LocationData(region="Old Residential", address=339, can_create=itemsanity_on),
    "Old Residential Energy (3): Falling Platforms": MMZero3LocationData(region="Old Residential", address=340, can_create=itemsanity_on),
    "Old Residential E-Crystal (9): Falling Platforms": MMZero3LocationData(region="Old Residential", address=341, can_create=itemsanity_on),
    "Old Residential E-Crystal (10): Falling Platforms": MMZero3LocationData(region="Old Residential", address=342, can_create=itemsanity_on),
    "Old Residential E-Crystal (11): Falling Platforms": MMZero3LocationData(region="Old Residential", address=343, can_create=itemsanity_on),
    "Old Residential E-Crystal (12): Falling Platforms": MMZero3LocationData(region="Old Residential", address=344, can_create=itemsanity_on),
    "Old Residential E-Crystal (13): Top Left Past Bombers": MMZero3LocationData(region="Old Residential", address=345, can_create=itemsanity_on), #mobility
    "Old Residential Energy (4): Climb After Miniboss": MMZero3LocationData(region="Old Residential", address=346, can_create=itemsanity_on),
    "Old Residential Energy (5): Before Top Right Secret Door": MMZero3LocationData(region="Old Residential", address=347, can_create=itemsanity_on),
    "Old Residential Energy (6): Breakable Blocks by Bombers": MMZero3LocationData(region="Old Residential", address=348, can_create=itemsanity_on), # rod

    "Missile Factory E-Crystal (1): Pit Under Ladder": MMZero3LocationData(region="Missile Factory", address=349, can_create=itemsanity_on),
    "Missile Factory E-Crystal (2): Pit Under Ladder": MMZero3LocationData(region="Missile Factory", address=350, can_create=itemsanity_on),
    "Missile Factory E-Crystal (3): Missile Top Path": MMZero3LocationData(region="Missile Factory", address=351, can_create=itemsanity_on),
    "Missile Factory Energy (1): Missile Bottom Path": MMZero3LocationData(region="Missile Factory", address=352, can_create=itemsanity_on),
    "Missile Factory Energy (2): Missile Top Right": MMZero3LocationData(region="Missile Factory", address=353, can_create=itemsanity_on), #Technically nothing, but double jump anyway

    "Twilight Desert Energy: Above 2nd Pillar Cannon": MMZero3LocationData(region="Twilight Desert", address=354, can_create=itemsanity_on),

    "Forest of Anatre Energy (1): Treetops Above Generator Cannon": MMZero3LocationData(region="Forest of Anatre", address=355, can_create=itemsanity_on), # fire
    "Forest of Anatre Energy (2): 7th Button Upper Path": MMZero3LocationData(region="Forest of Anatre", address=356, can_create=itemsanity_on),
    "Forest of Anatre Energy (3): Breakables Below Boss Room": MMZero3LocationData(region="Forest of Anatre", address=357, can_create=itemsanity_on), # recoil

    "Frontline Ice Base Energy: Top Route Tower": MMZero3LocationData(region="Frontline Ice Base", address=358, can_create=itemsanity_on), # splash
    "Frontline Ice Base E-Crystal (1): Bottom Route Cave": MMZero3LocationData(region="Frontline Ice Base", address=359, can_create=itemsanity_on),
    "Frontline Ice Base E-Crystal (2): Bottom Route Cave": MMZero3LocationData(region="Frontline Ice Base", address=360, can_create=itemsanity_on),
    "Frontline Ice Base E-Crystal (3): Ledge After 2nd Door": MMZero3LocationData(region="Frontline Ice Base", address=361, can_create=itemsanity_on),

    "Area X-2 Energy (1): 1st Descent Ledge": MMZero3LocationData(region="Area X-2", address=362, can_create=itemsanity_on),
    "Area X-2 Energy (2): 1st Ascent Left": MMZero3LocationData(region="Area X-2", address=363, can_create=itemsanity_on),
    "Area X-2 Energy (3): Spiky Ascent Middle": MMZero3LocationData(region="Area X-2", address=364, can_create=itemsanity_on),
    "Area X-2 Energy (4): Spiky Ascent Top": MMZero3LocationData(region="Area X-2", address=365, can_create=itemsanity_on),

    "Energy Facility Energy (1): 1st Ascent Right Path": MMZero3LocationData(region="Energy Facility", address=366, can_create=itemsanity_on),
    "Energy Facility Energy (2): Ladder Descent": MMZero3LocationData(region="Energy Facility", address=367, can_create=itemsanity_on),
    "Energy Facility Energy (3): Ascent After 1st Reactor": MMZero3LocationData(region="Energy Facility", address=368, can_create=itemsanity_on),
    "Energy Facility E-Crystal (1): Ascent After 1st Reactor": MMZero3LocationData(region="Energy Facility", address=369, can_create=itemsanity_on),
    "Energy Facility E-Crystal (2): Ascent After 1st Reactor": MMZero3LocationData(region="Energy Facility", address=370, can_create=itemsanity_on),
    "Energy Facility Energy (4): Before 2nd Reactor": MMZero3LocationData(region="Energy Facility", address=371, can_create=itemsanity_on),

    "Sunken Library Energy (1): Ledge Above 1st Pool": MMZero3LocationData(region="Sunken Library", address=372, can_create=itemsanity_on),
    "Sunken Library Energy (2): Incorrect Room": MMZero3LocationData(region="Sunken Library", address=373, can_create=itemsanity_on),
    "Sunken Library E-Crystal (1): Incorrect Room": MMZero3LocationData(region="Sunken Library", address=374, can_create=itemsanity_on),
    "Sunken Library Energy (3): Incorrect Room": MMZero3LocationData(region="Sunken Library", address=375, can_create=itemsanity_on),
    "Sunken Library E-Crystal (2): Incorrect Room": MMZero3LocationData(region="Sunken Library", address=376, can_create=itemsanity_on),
    "Sunken Library E-Crystal (3): Incorrect Room": MMZero3LocationData(region="Sunken Library", address=377, can_create=itemsanity_on),

    "Giant Elevator E-Crystal (1): 1st Passage High Ledges": MMZero3LocationData(region="Giant Elevator", address=378, can_create=itemsanity_on),
    "Giant Elevator E-Crystal (2): 1st Descent Ledge": MMZero3LocationData(region="Giant Elevator", address=379, can_create=itemsanity_on),
    "Giant Elevator Energy: Final Descent Ledge": MMZero3LocationData(region="Giant Elevator", address=380, can_create=itemsanity_on),

    "Sub Arcadia E-Crystal: Pit Near Start": MMZero3LocationData(region="Sub Arcadia", address=381, can_create=itemsanity_on),
    "Sub Arcadia Energy: Final Descent Near Top": MMZero3LocationData(region="Sub Arcadia", address=382, can_create=itemsanity_on),

    # Legacy stages:
    # TODO: Refine location names
    "Complete Sand Wilderness": MMZero3LocationData(region="Sand Wilderness", address=400, can_create=legacy_stages_on),
    "A+ Rank Clear: Sand Wilderness": MMZero3LocationData(region="Sand Wilderness", address=401, can_create=legacy_stages_on),
    "Sand Wilderness Cyber Elf Arnue: Rock Alcove": MMZero3LocationData(region="Sand Wilderness", address=402, can_create=legacy_stages_on),
    "Sand Wilderness Cyber Elf M-orina: 3rd Spiked Tower Kill": MMZero3LocationData(region="Sand Wilderness", address=403, can_create=legacy_stages_on),
    "Sand Wilderness Cyber Elf Itemeter: 4th Spiked Ball Kill": MMZero3LocationData(region="Sand Wilderness", address=404, can_create=legacy_stages_on),
    "Sand Wilderness Cyber Elf Birwin: 5th Robot Vulture Kill": MMZero3LocationData(region="Sand Wilderness", address=405, can_create=legacy_stages_on),
    "Sand Wilderness Cyber Elf Stoccum: 2nd Golem's Drop": MMZero3LocationData(region="Sand Wilderness", address=406, can_create=legacy_stages_on),

    "Complete Computer Zone": MMZero3LocationData(region="Computer Zone", address=416, can_create=legacy_stages_on),
    "A+ Rank Clear: Computer Zone": MMZero3LocationData(region="Computer Zone", address=417, can_create=legacy_stages_on),
    "Computer Zone Cyber Elf Ishilar: 3rd Ice Platform": MMZero3LocationData(region="Computer Zone", address=418, can_create=legacy_stages_on),
    "Computer Zone Cyber Elf Fuppie: Frost Golem Room": MMZero3LocationData(region="Computer Zone", address=419, can_create=legacy_stages_on),
    "Computer Zone Cyber Elf Acool: Upper Alcove Past Golem": MMZero3LocationData(region="Computer Zone", address=420, can_create=legacy_stages_on),
    "Computer Zone Cyber Elf Stickie: 5th Mechanical Fish Kill": MMZero3LocationData(region="Computer Zone", address=421, can_create=legacy_stages_on),
    "Computer Zone Cyber Elf Fubuffa: 4th Bulldozer Kill": MMZero3LocationData(region="Computer Zone", address=422, can_create=legacy_stages_on),
    "Computer Zone Cyber Elf Atti: 4th Pipe Crawler Kill": MMZero3LocationData(region="Computer Zone", address=423, can_create=legacy_stages_on),
    "Computer Zone Cyber Elf Hafmardo: Frost Golem Kill": MMZero3LocationData(region="Computer Zone", address=424, can_create=legacy_stages_on),

    "Complete Train": MMZero3LocationData(region="Train", address=432, can_create=legacy_stages_on),
    "A+ Rank Clear: Train": MMZero3LocationData(region="Train", address=433, can_create=legacy_stages_on),
    "Train Cyber Elf Emick: Front of Train": MMZero3LocationData(region="Train", address=434, can_create=legacy_stages_on),
    "Train Cyber Elf Clockle: Car After Supplies": MMZero3LocationData(region="Train", address=435, can_create=legacy_stages_on),
    "Train Cyber Elf Biraero: 10th Spikings Kill": MMZero3LocationData(region="Train", address=436, can_create=legacy_stages_on),
    "Train Cyber Elf M-orapp: 4th Crab Kill": MMZero3LocationData(region="Train", address=437, can_create=legacy_stages_on),

    "Complete Power Room": MMZero3LocationData(region="Power Room", address=448, can_create=legacy_stages_on),
    "A+ Rank Clear: Power Room": MMZero3LocationData(region="Power Room", address=449, can_create=legacy_stages_on),
    "Power Room Cyber Elf Stocttus: Pipes Near Start": MMZero3LocationData(region="Power Room", address=450, can_create=legacy_stages_on),
    "Power Room Cyber Elf Grandie: Secret Upper Corridor": MMZero3LocationData(region="Power Room", address=451, can_create=legacy_stages_on),
    "Power Room Cyber Elf Culoppe: Pink Pipe Room": MMZero3LocationData(region="Power Room", address=452, can_create=legacy_stages_on),
    "Power Room Cyber Elf Lanite: Kill Flame Golem": MMZero3LocationData(region="Power Room", address=453, can_create=legacy_stages_on),
    "Power Room Cyber Elf Beelanch: 1st Reactor's Drop": MMZero3LocationData(region="Power Room", address=454, can_create=legacy_stages_on),
    "Power Room Cyber Elf Bomphew: 4th Mine Kill": MMZero3LocationData(region="Power Room", address=455, can_create=legacy_stages_on),
    "Power Room Cyber Elf Beestin: 7th Copter Kill": MMZero3LocationData(region="Power Room", address=456, can_create=legacy_stages_on),
    "Power Room Cyber Elf Dable: Destroy U4": MMZero3LocationData(region="Power Room", address=457, can_create=legacy_stages_on),

    "Complete Forest of Dysis": MMZero3LocationData(region="Forest of Dysis", address=464, can_create=legacy_stages_on),
    "A+ Rank Clear: Forest of Dysis": MMZero3LocationData(region="Forest of Dysis", address=465, can_create=legacy_stages_on),
    "Forest of Dysis Cyber Elf Yeppie: Forest Treetop": MMZero3LocationData(region="Forest of Dysis", address=466, can_create=legacy_stages_on),
    "Forest of Dysis Cyber Elf Ashiro: Forest Treetop (2)": MMZero3LocationData(region="Forest of Dysis", address=467, can_create=legacy_stages_on),
    "Forest of Dysis Cyber Elf Kereff: Ruins Ceiling": MMZero3LocationData(region="Forest of Dysis", address=468, can_create=legacy_stages_on),
    "Forest of Dysis Cyber Elf Beeshot: 10th Bee Kill": MMZero3LocationData(region="Forest of Dysis", address=469, can_create=legacy_stages_on),
    "Forest of Dysis Cyber Elf Bomserow: 3rd Bee Carrier Kill": MMZero3LocationData(region="Forest of Dysis", address=470, can_create=legacy_stages_on),
    "Forest of Dysis Cyber Elf Menite: 4th Mole Kill": MMZero3LocationData(region="Forest of Dysis", address=471, can_create=legacy_stages_on),
    "Forest of Dysis Cyber Elf Stickah: 3rd Spider Kill": MMZero3LocationData(region="Forest of Dysis", address=472, can_create=legacy_stages_on),
    "Forest of Dysis Cyber Elf Putick: Mid-Boss": MMZero3LocationData(region="Forest of Dysis", address=473, can_create=legacy_stages_on),

    "Complete Residential Area": MMZero3LocationData(region="Residential Area", address=480, can_create=legacy_stages_on),
    "A+ Rank Clear: Residential Area": MMZero3LocationData(region="Residential Area", address=481, can_create=legacy_stages_on),
    "Residential Area Cyber Elf Rireff: 1st Upper Ledge": MMZero3LocationData(region="Residential Area", address=482, can_create=legacy_stages_on),
    "Residential Area Cyber Elf Estan: 2nd Upper Ledge": MMZero3LocationData(region="Residential Area", address=483, can_create=legacy_stages_on),
    "Residential Area Cyber Elf Bircarry: 5th Gli-Eye Kill": MMZero3LocationData(region="Residential Area", address=484, can_create=legacy_stages_on),
    "Residential Area Cyber Elf Beebite: 8th Pantheon Guardian Kill": MMZero3LocationData(region="Residential Area", address=485, can_create=legacy_stages_on),

    "Complete Bombardment Aircraft": MMZero3LocationData(region="Bombardment Aircraft", address=496, can_create=legacy_stages_on),
    "A+ Rank Clear: Bombardment Aircraft": MMZero3LocationData(region="Bombardment Aircraft", address=497, can_create=legacy_stages_on),
    "Bombardment Aircraft Cyber Elf Peatan: After Golem Room": MMZero3LocationData(region="Bombardment Aircraft", address=498, can_create=legacy_stages_on),
    "Bombardment Aircraft Cyber Elf Stockel: Alcove Before Lasers": MMZero3LocationData(region="Bombardment Aircraft", address=499, can_create=legacy_stages_on),
    "Bombardment Aircraft Cyber Elf Aterner: Top of Box Filled Room": MMZero3LocationData(region="Bombardment Aircraft", address=500, can_create=legacy_stages_on),
    "Bombardment Aircraft Cyber Elf Reloppe: Above Pylon": MMZero3LocationData(region="Bombardment Aircraft", address=501, can_create=legacy_stages_on),

    "Complete Forest of Notus": MMZero3LocationData(region="Forest of Notus", address=512, can_create=legacy_stages_on),
    "A+ Rank Clear: Forest of Notus": MMZero3LocationData(region="Forest of Notus", address=513, can_create=legacy_stages_on),
    "Forest of Notus Cyber Elf Iterex: Treetop at Start": MMZero3LocationData(region="Forest of Notus", address=514, can_create=legacy_stages_on),
    "Forest of Notus Cyber Elf Hafmarmn: Atop Grapple Platforms": MMZero3LocationData(region="Forest of Notus", address=515, can_create=legacy_stages_on),
    "Forest of Notus Cyber Elf Mappie: Secret Tunnel Below Entryway": MMZero3LocationData(region="Forest of Notus", address=516, can_create=legacy_stages_on),
    "Forest of Notus Cyber Elf Mitick: Above Breakable Block": MMZero3LocationData(region="Forest of Notus", address=517, can_create=legacy_stages_on),
    "Forest of Notus Cyber Elf Tomilar: In Ruins Wall": MMZero3LocationData(region="Forest of Notus", address=518, can_create=legacy_stages_on),
    "Forest of Notus Cyber Elf Cloctell: In Final Spike Pit": MMZero3LocationData(region="Forest of Notus", address=519, can_create=legacy_stages_on),
    "Forest of Notus Cyber Elf Kelon: 5th Tree Frog Kill": MMZero3LocationData(region="Forest of Notus", address=520, can_create=legacy_stages_on),
    "Forest of Notus Cyber Elf Birhang: 6th Leaper Kill": MMZero3LocationData(region="Forest of Notus", address=521, can_create=legacy_stages_on),

    "Complete Computer Zone 2": MMZero3LocationData(region="Computer Zone 2", address=528, can_create=legacy_stages_on),
    "A+ Rank Clear: Computer Zone 2": MMZero3LocationData(region="Computer Zone 2", address=529, can_create=legacy_stages_on),
    "Computer Zone 2 Cyber Elf Mureff: Ledge Behind Start": MMZero3LocationData(region="Computer Zone 2", address=530, can_create=legacy_stages_on),
    "Computer Zone 2 Cyber Elf Remilar: Ledge Before Descent": MMZero3LocationData(region="Computer Zone 2", address=531, can_create=legacy_stages_on),
    "Computer Zone 2 Cyber Elf Beefire: 5th Snowball Thrower Kill": MMZero3LocationData(region="Computer Zone 2", address=532, can_create=legacy_stages_on),
    "Computer Zone 2 Cyber Elf Stickoo: 4th Robot Wolf Kill": MMZero3LocationData(region="Computer Zone 2", address=533, can_create=legacy_stages_on),
    "Computer Zone 2 Cyber Elf Bomblow: 3rd Flopper Kill": MMZero3LocationData(region="Computer Zone 2", address=534, can_create=legacy_stages_on),
    "Computer Zone 2 Cyber Elf Bomgrow: 20th Mine Kill": MMZero3LocationData(region="Computer Zone 2", address=535, can_create=legacy_stages_on),

    "Complete Crystal Cave": MMZero3LocationData(region="Crystal Cave", address=544, can_create=legacy_stages_on),
    "A+ Rank Clear: Crystal Cave": MMZero3LocationData(region="Crystal Cave", address=545, can_create=legacy_stages_on),
    "Crystal Cave Cyber Elf (4) Itemass: Behind Golem": MMZero3LocationData(region="Crystal Cave", address=546, can_create=legacy_stages_on),
    "Crystal Cave Cyber Elf (1) Charnue: Hidden Passage Before Cave": MMZero3LocationData(region="Crystal Cave", address=547, can_create=legacy_stages_on),
    "Crystal Cave Cyber Elf (3) Clocsule: Ledge Above Spikes": MMZero3LocationData(region="Crystal Cave", address=548, can_create=legacy_stages_on),
    "Crystal Cave Cyber Elf (2) Miloppe: Top of Cliff": MMZero3LocationData(region="Crystal Cave", address=549, can_create=legacy_stages_on),
    "Crystal Cave Cyber Elf Birflow: 12th Mini-Hottalook Kill": MMZero3LocationData(region="Crystal Cave", address=550, can_create=legacy_stages_on),
    "Crystal Cave Cyber Elf Beehitt: 3rd Pantheon Hopper Kill": MMZero3LocationData(region="Crystal Cave", address=551, can_create=legacy_stages_on),

    "Complete Shuttle Factory": MMZero3LocationData(region="Shuttle Factory", address=560, can_create=legacy_stages_on),
    "A+ Rank Clear: Shuttle Factory": MMZero3LocationData(region="Shuttle Factory", address=561, can_create=legacy_stages_on),
    "Shuttle Factory Cyber Elf Stoctem: Hidden in Pipes": MMZero3LocationData(region="Shuttle Factory", address=562, can_create=legacy_stages_on),
    "Shuttle Factory Cyber Elf Euppie: Right Side of Climb": MMZero3LocationData(region="Shuttle Factory", address=563, can_create=legacy_stages_on),
    "Shuttle Factory Cyber Elf M-orossa: 3rd Signaloid Kill": MMZero3LocationData(region="Shuttle Factory", address=564, can_create=legacy_stages_on),
    "Shuttle Factory Cyber Elf Jettah: 3rd Shield Guard Kill": MMZero3LocationData(region="Shuttle Factory", address=565, can_create=legacy_stages_on),

    "Complete Neo Arcadia Temple": MMZero3LocationData(region="Neo Arcadia Temple", address=576, can_create=legacy_stages_on),
    "A+ Rank Clear: Neo Arcadia Temple": MMZero3LocationData(region="Neo Arcadia Temple", address=577, can_create=legacy_stages_on),
    "Neo Arcadia Temple Cyber Elf Nureff: 1st Upper Alcove": MMZero3LocationData(region="Neo Arcadia Temple", address=578, can_create=legacy_stages_on),
    "Neo Arcadia Temple Cyber Elf Parick: Late Upper Alcove": MMZero3LocationData(region="Neo Arcadia Temple", address=579, can_create=legacy_stages_on),
    "Neo Arcadia Temple Cyber Elf Beellet: 3rd Ring Cannon Kill": MMZero3LocationData(region="Neo Arcadia Temple", address=580, can_create=legacy_stages_on),

    "Complete Temple of Flame": MMZero3LocationData(region="Temple of Flame", address=592, can_create=legacy_stages_on),
    "A+ Rank Clear: Temple of Flame": MMZero3LocationData(region="Temple of Flame", address=593, can_create=legacy_stages_on),
    "Temple of Flame Cyber Elf Satick: Ledge on Descent": MMZero3LocationData(region="Temple of Flame", address=594, can_create=legacy_stages_on),
    "Temple of Flame Cyber Elf Stocpuss: Ledge Over Lava Corridor": MMZero3LocationData(region="Temple of Flame", address=595, can_create=legacy_stages_on),
    "Temple of Flame Cyber Elf Stickoh: 5th Wall Shell Kill": MMZero3LocationData(region="Temple of Flame", address=596, can_create=legacy_stages_on),

    "Complete Temple of Ice": MMZero3LocationData(region="Temple of Ice", address=608, can_create=legacy_stages_on),
    "A+ Rank Clear: Temple of Ice": MMZero3LocationData(region="Temple of Ice", address=609, can_create=legacy_stages_on),
    "Temple of Ice Cyber Elf Oreff: 1st Flooded Room": MMZero3LocationData(region="Temple of Ice", address=610, can_create=legacy_stages_on),
    "Temple of Ice Cyber Elf Meloppe: Icy Room Alcove": MMZero3LocationData(region="Temple of Ice", address=611, can_create=legacy_stages_on),
    "Temple of Ice Cyber Elf Clocpull: Ledge Beside Shaft": MMZero3LocationData(region="Temple of Ice", address=612, can_create=legacy_stages_on),

    "Complete Temple of Wind": MMZero3LocationData(region="Temple of Wind", address=624, can_create=legacy_stages_on),
    "A+ Rank Clear: Temple of Wind": MMZero3LocationData(region="Temple of Wind", address=625, can_create=legacy_stages_on),
    "Temple of Wind Cyber Elf M-oreno: 2nd Laser Room Lower": MMZero3LocationData(region="Temple of Wind", address=626, can_create=legacy_stages_on),
    "Temple of Wind Cyber Elf Stocpell: Far Right Alcove": MMZero3LocationData(region="Temple of Wind", address=627, can_create=legacy_stages_on),
    "Temple of Wind Cyber Elf Beesult: 8th Pantheon Hunter Kill": MMZero3LocationData(region="Temple of Wind", address=628, can_create=legacy_stages_on),
    "Temple of Wind Cyber Elf Birhelp: 5th Barrier Ship Kill": MMZero3LocationData(region="Temple of Wind", address=629, can_create=legacy_stages_on),

    "Complete Yggdrasil": MMZero3LocationData(region="Yggdrasil", address=640, can_create=legacy_stages_on),
    "A+ Rank Clear: Yggdrasil": MMZero3LocationData(region="Yggdrasil", address=641, can_create=legacy_stages_on),
    "Proto Form": MMZero3LocationData(region="Yggdrasil", address=390, can_create=legacy_stages_on),

    # Legacy stages' minibosses
    "Sand Wilderness Miniboss: 1st Golem Type E": MMZero3LocationData(region="Sand Wilderness", address=656, can_create=legacy_stages_on),
    "Sand Wilderness Miniboss: 2nd Golem Type E": MMZero3LocationData(region="Sand Wilderness", address=657, can_create=legacy_stages_on),
    "Computer Zone Miniboss: Golem Type I": MMZero3LocationData(region="Computer Zone", address=658, can_create=legacy_stages_on),
    "Power Room Miniboss: 1st Gazamir": MMZero3LocationData(region="Power Room", address=659, can_create=legacy_stages_on),
    "Power Room Miniboss: 2nd Gazamir": MMZero3LocationData(region="Power Room", address=660, can_create=legacy_stages_on),
    "Power Room Miniboss: Golem Type F": MMZero3LocationData(region="Power Room", address=661, can_create=legacy_stages_on),
    "Power Room Miniboss: Power Reactor, 1st Room": MMZero3LocationData(region="Power Room", address=662, can_create=legacy_stages_on),
    "Power Room Miniboss: Power Reactor, 2nd Room": MMZero3LocationData(region="Power Room", address=663, can_create=legacy_stages_on),
    "Power Room Miniboss: Power Reactor, 3rd Room": MMZero3LocationData(region="Power Room", address=664, can_create=legacy_stages_on),
    "Power Room Miniboss: Power Reactor, 4th Room": MMZero3LocationData(region="Power Room", address=665, can_create=legacy_stages_on),
    "Forest of Dysis Miniboss: Pinofeel": MMZero3LocationData(region="Forest of Dysis", address=666, can_create=legacy_stages_on),
    "Residential Area Miniboss: Golem Type E": MMZero3LocationData(region="Residential Area", address=667, can_create=legacy_stages_on),
    "Residential Area Miniboss: Golem Type F": MMZero3LocationData(region="Residential Area", address=668, can_create=legacy_stages_on),
    "Residential Area Miniboss: Golem Type I": MMZero3LocationData(region="Residential Area", address=669, can_create=legacy_stages_on),
    "Bombardment Aircraft Miniboss: Tentolancer": MMZero3LocationData(region="Bombardment Aircraft", address=670, can_create=legacy_stages_on),
    "Bombardment Aircraft Miniboss: Golem Type E": MMZero3LocationData(region="Bombardment Aircraft", address=671, can_create=legacy_stages_on),
    "Forest of Notus Miniboss: Pinofeel": MMZero3LocationData(region="Forest of Notus", address=672, can_create=legacy_stages_on),
    "Crystal Cave Miniboss: Golem Type E": MMZero3LocationData(region="Crystal Cave", address=673, can_create=legacy_stages_on),
    
    # Legacy stages' 1-UPs
    "Sand Wilderness 1-UP: Cliff Alcove": MMZero3LocationData(region="Sand Wilderness", address=674, can_create=legacy_extra_life_sanity_on),
    "Computer Zone 1-UP (1): Final Ice Platform": MMZero3LocationData(region="Computer Zone", address=675, can_create=legacy_extra_life_sanity_on),
    "Computer Zone 1-UP (2): Ledge by Spiked Wall": MMZero3LocationData(region="Computer Zone", address=676, can_create=legacy_extra_life_sanity_on),
    "Power Room 1-UP (1): Upper Left Spike Room": MMZero3LocationData(region="Power Room", address=677, can_create=legacy_extra_life_sanity_on),
    "Power Room 1-UP (2): Flame Golem Room": MMZero3LocationData(region="Power Room", address=678, can_create=legacy_extra_life_sanity_on),
    "Forest of Dysis 1-UP (1): Forest Treetop": MMZero3LocationData(region="Forest of Dysis", address=679, can_create=legacy_extra_life_sanity_on),
    "Forest of Dysis 1-UP (2): Room Behind Midboss": MMZero3LocationData(region="Forest of Dysis", address=680, can_create=legacy_extra_life_sanity_on),
    "Bombardment Aircraft 1-UP: Ledge Before Golem Door": MMZero3LocationData(region="Bombardment Aircraft", address=681, can_create=legacy_extra_life_sanity_on),
    "Forest of Notus 1-UP (1): In Cliffside": MMZero3LocationData(region="Forest of Notus", address=682, can_create=legacy_extra_life_sanity_on),
    "Forest of Notus 1-UP (2): Top of Outer Ruins": MMZero3LocationData(region="Forest of Notus", address=683, can_create=legacy_extra_life_sanity_on),
    "Computer Zone 2 1-UP: Above Boss Door": MMZero3LocationData(region="Computer Zone 2", address=684, can_create=legacy_extra_life_sanity_on),
    "Crystal Cave 1-UP: Hidden Passage Before Cave": MMZero3LocationData(region="Crystal Cave", address=685, can_create=legacy_extra_life_sanity_on),
    "Neo Arcadia Temple 1-UP: Between Spikes": MMZero3LocationData(region="Neo Arcadia Temple", address=686, can_create=legacy_extra_life_sanity_on),
    "Temple of Flame 1-UP: 2nd Pillar Room": MMZero3LocationData(region="Temple of Flame", address=687, can_create=legacy_extra_life_sanity_on),
    "Temple of Ice 1-UP (1): Icy Room Spike Wall": MMZero3LocationData(region="Temple of Ice", address=688, can_create=legacy_extra_life_sanity_on),
    "Temple of Ice 1-UP (2): Above Boss Door": MMZero3LocationData(region="Temple of Ice", address=689, can_create=legacy_extra_life_sanity_on),
    "Temple of Wind 1-UP (1): Leftmost Pillar": MMZero3LocationData(region="Temple of Wind", address=690, can_create=legacy_extra_life_sanity_on),
    "Temple of Wind 1-UP (2): 2nd Laser Room Upper": MMZero3LocationData(region="Temple of Wind", address=691, can_create=legacy_extra_life_sanity_on),
    "Temple of Wind 1-UP (3): Top Left 1st Room": MMZero3LocationData(region="Temple of Wind", address=692, can_create=legacy_extra_life_sanity_on),
    "Temple of Wind 1-UP (4): Roof of 1st Building": MMZero3LocationData(region="Temple of Wind", address=693, can_create=legacy_extra_life_sanity_on),
    "Yggdrasil 1-UP: Above Spikes": MMZero3LocationData(region="Yggdrasil", address=694, can_create=legacy_extra_life_sanity_on),
    # Missed this one before, oops
    "Shuttle Factory 1-UP: Behind Hanging Pipe": MMZero3LocationData(region="Shuttle Factory", address=695, can_create=legacy_extra_life_sanity_on),

    # Legacy stages' sub tanks
    "Forest of Dysis Subtank: Inside Spike Pit": MMZero3LocationData(region="Forest of Dysis", address=696, can_create=legacy_stages_on),
    "Forest of Notus Subtank: Past Spike Pit": MMZero3LocationData(region="Forest of Notus", address=697, can_create=legacy_stages_on),

    # Yggdrasil's refights
    "Yggdrasil Refight: Hyleg Ourobockle": MMZero3LocationData(region="Yggdrasil", address=698, can_create=legacy_stages_on),
    "Yggdrasil Refight: Poler Kamrous": MMZero3LocationData(region="Yggdrasil", address=699, can_create=legacy_stages_on),
    "Yggdrasil Refight: Phoenix Magnion": MMZero3LocationData(region="Yggdrasil", address=700, can_create=legacy_stages_on),
    "Yggdrasil Refight: Panter Flauclaws": MMZero3LocationData(region="Yggdrasil", address=701, can_create=legacy_stages_on),
    "Yggdrasil Refight: Anchus Brothers": MMZero3LocationData(region="Yggdrasil", address=702, can_create=legacy_stages_on),
    "Yggdrasil Refight: Burble Hekelot": MMZero3LocationData(region="Yggdrasil", address=703, can_create=legacy_stages_on),

    # Legacy itemsanity:
    "Sand Wilderness Energy: Crumbling Rocks": MMZero3LocationData(region="Sand Wilderness", address=794, can_create=legacy_itemsanity_on),

    "Computer Zone E-Crystal (1): Above Facility Entrance": MMZero3LocationData(region="Computer Zone", address=795, can_create=legacy_itemsanity_on),
    "Computer Zone Energy (1): Before Midboss Door": MMZero3LocationData(region="Computer Zone", address=796, can_create=legacy_itemsanity_on),
    "Computer Zone E-Crystal (2): Climb Bottom by Spikes": MMZero3LocationData(region="Computer Zone", address=797, can_create=legacy_itemsanity_on),
    "Computer Zone Energy (2): Top of Final Climb": MMZero3LocationData(region="Computer Zone", address=798, can_create=legacy_itemsanity_on),

    "Train Energy (1): Inside 4th Car": MMZero3LocationData(region="Train", address=799, can_create=legacy_itemsanity_on),
    "Train E-Crystal: Inside Box Car": MMZero3LocationData(region="Train", address=800, can_create=legacy_itemsanity_on),
    "Train Energy (2): Middle Train Coupling": MMZero3LocationData(region="Train", address=801, can_create=legacy_itemsanity_on),
    "Train Energy (3): Last Box Car": MMZero3LocationData(region="Train", address=802, can_create=legacy_itemsanity_on),

    "Power Room Energy (1): Lower Before 1st Reactor": MMZero3LocationData(region="Power Room", address=803, can_create=legacy_itemsanity_on),
    "Power Room Energy (2): Upper Left Spike Room": MMZero3LocationData(region="Power Room", address=804, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (1): Secret Upper Corridor": MMZero3LocationData(region="Power Room", address=805, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (2): Cubby After 1st Gazamir": MMZero3LocationData(region="Power Room", address=806, can_create=legacy_itemsanity_on),
    "Power Room Energy (3): Upper Floor Cubbies": MMZero3LocationData(region="Power Room", address=807, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (3): Upper Floor Cubbies": MMZero3LocationData(region="Power Room", address=808, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (4): Upper Floor Cubbies": MMZero3LocationData(region="Power Room", address=809, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (5): Upper Floor Cubbies": MMZero3LocationData(region="Power Room", address=810, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (6): Upper Floor Cubbies": MMZero3LocationData(region="Power Room", address=811, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (7): Pink Pipe Room": MMZero3LocationData(region="Power Room", address=812, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (8): Pink Pipe Room": MMZero3LocationData(region="Power Room", address=813, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (9): Pink Pipe Room": MMZero3LocationData(region="Power Room", address=814, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (10): Pink Pipe Room": MMZero3LocationData(region="Power Room", address=815, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (11): Pink Pipe Room": MMZero3LocationData(region="Power Room", address=816, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (12): Pink Pipe Room": MMZero3LocationData(region="Power Room", address=817, can_create=legacy_itemsanity_on),
    "Power Room Energy (4): Flame Golem Room": MMZero3LocationData(region="Power Room", address=818, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (13): Flame Golem Room": MMZero3LocationData(region="Power Room", address=819, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (14): Flame Golem Room": MMZero3LocationData(region="Power Room", address=820, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (15): Flame Golem Room": MMZero3LocationData(region="Power Room", address=821, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (16): Flame Golem Room": MMZero3LocationData(region="Power Room", address=822, can_create=legacy_itemsanity_on),
    "Power Room Energy (5): Cubby After Pink Pipe Room": MMZero3LocationData(region="Power Room", address=823, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (17): After Pink Pipe Room": MMZero3LocationData(region="Power Room", address=824, can_create=legacy_itemsanity_on),
    "Power Room E-Crystal (18): Pink Ladder Room": MMZero3LocationData(region="Power Room", address=825, can_create=legacy_itemsanity_on),
    "Power Room Energy (6): Pink Ladder Room": MMZero3LocationData(region="Power Room", address=826, can_create=legacy_itemsanity_on),

    "Forest of Dysis E-Crystal (1): Treetops Near Start": MMZero3LocationData(region="Forest of Dysis", address=827, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (2): Treetops Near Start": MMZero3LocationData(region="Forest of Dysis", address=828, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (3): Forest Floor Roots": MMZero3LocationData(region="Forest of Dysis", address=829, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (4): Forest Treetop": MMZero3LocationData(region="Forest of Dysis", address=830, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (5): Forest Treetop": MMZero3LocationData(region="Forest of Dysis", address=831, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (6): Forest Treetop": MMZero3LocationData(region="Forest of Dysis", address=832, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (7): Treetop Before Ruins": MMZero3LocationData(region="Forest of Dysis", address=833, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (8): Cliffside Ledge": MMZero3LocationData(region="Forest of Dysis", address=834, can_create=legacy_itemsanity_on),
    "Forest of Dysis Energy (1): Cliffside Ledge": MMZero3LocationData(region="Forest of Dysis", address=835, can_create=legacy_itemsanity_on),
    "Forest of Dysis Energy (2): Upper Ruins Corridor": MMZero3LocationData(region="Forest of Dysis", address=836, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (9): Room Behind Midboss": MMZero3LocationData(region="Forest of Dysis", address=837, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (10): Room Behind Midboss": MMZero3LocationData(region="Forest of Dysis", address=838, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (11): Room Behind Midboss": MMZero3LocationData(region="Forest of Dysis", address=839, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (12): Room Behind Midboss": MMZero3LocationData(region="Forest of Dysis", address=840, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (13): Room Behind Midboss": MMZero3LocationData(region="Forest of Dysis", address=841, can_create=legacy_itemsanity_on),
    "Forest of Dysis E-Crystal (14): Room Behind Midboss": MMZero3LocationData(region="Forest of Dysis", address=842, can_create=legacy_itemsanity_on),
    "Forest of Dysis Energy (3): Ruins After Spikes": MMZero3LocationData(region="Forest of Dysis", address=843, can_create=legacy_itemsanity_on),
    "Forest of Dysis Energy (4): Ceiling Crusher Hallway": MMZero3LocationData(region="Forest of Dysis", address=844, can_create=legacy_itemsanity_on),

    "Residential Area E-Crystal: Gap Between Buildings": MMZero3LocationData(region="Residential Area", address=845, can_create=legacy_itemsanity_on),
    "Residential Area Energy: Gap Between Buildings": MMZero3LocationData(region="Residential Area", address=846, can_create=legacy_itemsanity_on),

    "Bombardment Aircraft Energy (1): Between Hull Fins": MMZero3LocationData(region="Bombardment Aircraft", address=847, can_create=legacy_itemsanity_on),
    "Bombardment Aircraft E-Crystal (1): Aircraft Entrance": MMZero3LocationData(region="Bombardment Aircraft", address=848, can_create=legacy_itemsanity_on),
    "Bombardment Aircraft E-Crystal (2): Aircraft Entrance": MMZero3LocationData(region="Bombardment Aircraft", address=849, can_create=legacy_itemsanity_on),
    "Bombardment Aircraft E-Crystal (3): Laser Corridor": MMZero3LocationData(region="Bombardment Aircraft", address=850, can_create=legacy_itemsanity_on),
    "Bombardment Aircraft E-Crystal (4): Laser Corridor": MMZero3LocationData(region="Bombardment Aircraft", address=851, can_create=legacy_itemsanity_on),
    "Bombardment Aircraft Energy (2): Laser Corridor": MMZero3LocationData(region="Bombardment Aircraft", address=852, can_create=legacy_itemsanity_on),
    "Bombardment Aircraft E-Crystal (5): After Golem Room": MMZero3LocationData(region="Bombardment Aircraft", address=853, can_create=legacy_itemsanity_on),
    "Bombardment Aircraft Energy (3): Bottom of Left Shaft": MMZero3LocationData(region="Bombardment Aircraft", address=854, can_create=legacy_itemsanity_on),
    "Bombardment Aircraft Energy (4): Below Pylon": MMZero3LocationData(region="Bombardment Aircraft", address=855, can_create=legacy_itemsanity_on),

    "Forest of Notus E-Crystal (1): Treetop at Start": MMZero3LocationData(region="Forest of Notus", address=856, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (2): Forest Treetops": MMZero3LocationData(region="Forest of Notus", address=857, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (3): Forest Treetops": MMZero3LocationData(region="Forest of Notus", address=858, can_create=legacy_itemsanity_on),
    "Forest of Notus Energy (1): Forest Treetops": MMZero3LocationData(region="Forest of Notus", address=859, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (4): Top of Outer Ruins": MMZero3LocationData(region="Forest of Notus", address=860, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (5): Top of Outer Ruins": MMZero3LocationData(region="Forest of Notus", address=861, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (6): Above Ruins Entrance": MMZero3LocationData(region="Forest of Notus", address=862, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (7): Above Ruins Entrance": MMZero3LocationData(region="Forest of Notus", address=863, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (8): 1st Hall Wall Cubby": MMZero3LocationData(region="Forest of Notus", address=864, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (9): 1st Hall Wall Cubby": MMZero3LocationData(region="Forest of Notus", address=865, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (10): 1st Hall Ceiling": MMZero3LocationData(region="Forest of Notus", address=866, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (11): 1st Hall Ceiling": MMZero3LocationData(region="Forest of Notus", address=867, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (12): Cubby Above Breakable Block": MMZero3LocationData(region="Forest of Notus", address=868, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (13): Cubby Above Breakable Block": MMZero3LocationData(region="Forest of Notus", address=869, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (14): Lower Wall Cubby": MMZero3LocationData(region="Forest of Notus", address=870, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (15): Lower Wall Cubby": MMZero3LocationData(region="Forest of Notus", address=871, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (16): Lower Wall Cubby": MMZero3LocationData(region="Forest of Notus", address=872, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (17): Middle Wall Cubby": MMZero3LocationData(region="Forest of Notus", address=873, can_create=legacy_itemsanity_on),
    "Forest of Notus Energy (2): Top Wall Cubby": MMZero3LocationData(region="Forest of Notus", address=874, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (18): After Miniboss, Behind Block": MMZero3LocationData(region="Forest of Notus", address=875, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (19): After Miniboss, Behind Block": MMZero3LocationData(region="Forest of Notus", address=876, can_create=legacy_itemsanity_on),
    "Forest of Notus Energy (3): Upper Ruins Cubby": MMZero3LocationData(region="Forest of Notus", address=877, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (20): Upper Cubby Above Spikes": MMZero3LocationData(region="Forest of Notus", address=878, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (21): Upper Cubby Above Spikes": MMZero3LocationData(region="Forest of Notus", address=879, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (22): Lower Cubby Above Spikes": MMZero3LocationData(region="Forest of Notus", address=880, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (23): Lower Cubby Above Spikes": MMZero3LocationData(region="Forest of Notus", address=881, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (24): Lower Cubby Above Spikes": MMZero3LocationData(region="Forest of Notus", address=882, can_create=legacy_itemsanity_on),
    "Forest of Notus Energy (4): Ruins Drop": MMZero3LocationData(region="Forest of Notus", address=883, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (25): Mid Wall Pocket": MMZero3LocationData(region="Forest of Notus", address=884, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (26): Mid Wall Pocket": MMZero3LocationData(region="Forest of Notus", address=885, can_create=legacy_itemsanity_on),
    "Forest of Notus Energy (5): Final Cubby": MMZero3LocationData(region="Forest of Notus", address=886, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (27): Hidden Ceiling Passage": MMZero3LocationData(region="Forest of Notus", address=887, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (28): Hidden Ceiling Passage": MMZero3LocationData(region="Forest of Notus", address=888, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (29): Hidden Ceiling Passage": MMZero3LocationData(region="Forest of Notus", address=889, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (30): Hidden Ceiling Passage": MMZero3LocationData(region="Forest of Notus", address=890, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (31): Hidden Ceiling Passage": MMZero3LocationData(region="Forest of Notus", address=891, can_create=legacy_itemsanity_on),
    "Forest of Notus E-Crystal (32): Hidden Ceiling Passage": MMZero3LocationData(region="Forest of Notus", address=892, can_create=legacy_itemsanity_on),

    "Computer Zone 2 Energy (1): Ledge After Pipe": MMZero3LocationData(region="Computer Zone 2", address=893, can_create=legacy_itemsanity_on),
    "Computer Zone 2 Energy (2): Dip in Snowy Slope": MMZero3LocationData(region="Computer Zone 2", address=894, can_create=legacy_itemsanity_on),
    "Computer Zone 2 E-Crystal (1): Bottom of Descent": MMZero3LocationData(region="Computer Zone 2", address=895, can_create=legacy_itemsanity_on),
    "Computer Zone 2 E-Crystal (2): Bottom of Descent": MMZero3LocationData(region="Computer Zone 2", address=896, can_create=legacy_itemsanity_on),

    "Crystal Cave E-Crystal (1): Ledge in Surface Pit": MMZero3LocationData(region="Crystal Cave", address=897, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (2): Upper Crystal Pillars": MMZero3LocationData(region="Crystal Cave", address=898, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (3): Upper Crystal Pillars": MMZero3LocationData(region="Crystal Cave", address=899, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (4): Upper Crystal Pillars": MMZero3LocationData(region="Crystal Cave", address=900, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (5): Upper Crystal Pillars": MMZero3LocationData(region="Crystal Cave", address=901, can_create=legacy_itemsanity_on),
    "Crystal Cave Energy (1): Ledge on Left Cave Wall": MMZero3LocationData(region="Crystal Cave", address=902, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (6): Behind Golem": MMZero3LocationData(region="Crystal Cave", address=903, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (7): Behind Golem": MMZero3LocationData(region="Crystal Cave", address=904, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (8): Behind Golem": MMZero3LocationData(region="Crystal Cave", address=905, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (9): Rock Chasm Before Ship": MMZero3LocationData(region="Crystal Cave", address=906, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (10): Ship's Left Fins": MMZero3LocationData(region="Crystal Cave", address=907, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (11): Ship's Left Fins": MMZero3LocationData(region="Crystal Cave", address=908, can_create=legacy_itemsanity_on),
    "Crystal Cave Energy (2): Ship's Left Fins": MMZero3LocationData(region="Crystal Cave", address=909, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (12): Wreckage Past Ship": MMZero3LocationData(region="Crystal Cave", address=910, can_create=legacy_itemsanity_on),
    "Crystal Cave E-Crystal (13): Wreckage Past Ship": MMZero3LocationData(region="Crystal Cave", address=911, can_create=legacy_itemsanity_on),

    "Shuttle Factory E-Crystal (1): Descent From Start": MMZero3LocationData(region="Shuttle Factory", address=912, can_create=legacy_itemsanity_on),
    "Shuttle Factory E-Crystal (2): Descent From Start": MMZero3LocationData(region="Shuttle Factory", address=913, can_create=legacy_itemsanity_on),
    "Shuttle Factory E-Crystal (3): Ledges by Ladder": MMZero3LocationData(region="Shuttle Factory", address=914, can_create=legacy_itemsanity_on),
    "Shuttle Factory Energy (1): Ledges by Ladder": MMZero3LocationData(region="Shuttle Factory", address=915, can_create=legacy_itemsanity_on),
    "Shuttle Factory Energy (2): Behind Hanging Pipe": MMZero3LocationData(region="Shuttle Factory", address=916, can_create=legacy_itemsanity_on),
    "Shuttle Factory Energy (3): Bottom of Final Climb": MMZero3LocationData(region="Shuttle Factory", address=917, can_create=legacy_itemsanity_on),
    "Shuttle Factory E-Crystal (4): Right Side of Climb": MMZero3LocationData(region="Shuttle Factory", address=918, can_create=legacy_itemsanity_on),
    "Shuttle Factory Energy (4): Top of Final Climb": MMZero3LocationData(region="Shuttle Factory", address=919, can_create=legacy_itemsanity_on),

    "Neo Arcadia Temple E-Crystal (1): 1st Wall Nook": MMZero3LocationData(region="Neo Arcadia Temple", address=920, can_create=legacy_itemsanity_on),
    "Neo Arcadia Temple E-Crystal (2): In Spike Pit": MMZero3LocationData(region="Neo Arcadia Temple", address=921, can_create=legacy_itemsanity_on),
    "Neo Arcadia Temple E-Crystal (3): In Spike Pit": MMZero3LocationData(region="Neo Arcadia Temple", address=922, can_create=legacy_itemsanity_on),
    "Neo Arcadia Temple E-Crystal (4): In Spike Pit": MMZero3LocationData(region="Neo Arcadia Temple", address=923, can_create=legacy_itemsanity_on),
    "Neo Arcadia Temple E-Crystal (5): Above Spike Pit": MMZero3LocationData(region="Neo Arcadia Temple", address=924, can_create=legacy_itemsanity_on),

    "Temple of Ice Energy (1): 1st Flooded Room Pillar": MMZero3LocationData(region="Temple of Ice", address=925, can_create=legacy_itemsanity_on),
    "Temple of Ice Energy (2): Pit After 1st Flooded Room": MMZero3LocationData(region="Temple of Ice", address=926, can_create=legacy_itemsanity_on),
    "Temple of Ice Energy (3): 2nd Flooded Room": MMZero3LocationData(region="Temple of Ice", address=927, can_create=legacy_itemsanity_on),

    "Temple of Wind E-Crystal (1): 1st Laser Room": MMZero3LocationData(region="Temple of Wind", address=928, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (2): 1st Laser Room": MMZero3LocationData(region="Temple of Wind", address=929, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (3): Far Right Alcove": MMZero3LocationData(region="Temple of Wind", address=930, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (4): Far Right Alcove": MMZero3LocationData(region="Temple of Wind", address=931, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (5): 2nd Laser Room Entrance": MMZero3LocationData(region="Temple of Wind", address=932, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (6): 2nd Laser Room Upper": MMZero3LocationData(region="Temple of Wind", address=933, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (7): 2nd Laser Room Upper": MMZero3LocationData(region="Temple of Wind", address=934, can_create=legacy_itemsanity_on),
    "Temple of Wind Energy (1): 2nd Laser Room Lower": MMZero3LocationData(region="Temple of Wind", address=935, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (8): 2nd Laser Room Exit": MMZero3LocationData(region="Temple of Wind", address=936, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (9): 2nd Laser Room Exit": MMZero3LocationData(region="Temple of Wind", address=937, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (10): 2nd Laser Room Exit": MMZero3LocationData(region="Temple of Wind", address=938, can_create=legacy_itemsanity_on),
    "Temple of Wind E-Crystal (11): Roof of 2nd Building": MMZero3LocationData(region="Temple of Wind", address=939, can_create=legacy_itemsanity_on),
    "Temple of Wind Energy (2): Start of Pillar Climb": MMZero3LocationData(region="Temple of Wind", address=940, can_create=legacy_itemsanity_on),

    "Yggdrasil Energy (1): Cubby by Ladder": MMZero3LocationData(region="Yggdrasil", address=941, can_create=legacy_itemsanity_on),
    "Yggdrasil Energy (2): Cubby by Spikes": MMZero3LocationData(region="Yggdrasil", address=942, can_create=legacy_itemsanity_on),
    "Yggdrasil Energy (3): Cubby by Ladder": MMZero3LocationData(region="Yggdrasil", address=943, can_create=legacy_itemsanity_on),
    "Yggdrasil Energy (4): Ledge Before Boss": MMZero3LocationData(region="Yggdrasil", address=944, can_create=legacy_itemsanity_on),
}

# Cerveau's shop
# Max 90 slots, locations 704 to 793
def shop_slot_is_stocked(slot: int) -> Callable[["MMZero3World"], bool]:
    """Slots past shop_slots are not created in the seed."""
    def can_create(world: "MMZero3World") -> bool:
        return slot < world.options.shop_slots.value

    return can_create

shop_location_names: List[str] = []
for slot_number in range(Data.AP_SHOP_SLOTS_MAX):
    shop_name = f"Cerveau's Shop Slot {slot_number + 1}"
    shop_location_names.append(shop_name)
    location_data_table[shop_name] = MMZero3LocationData(
        region="Resistance Base 1",
        address=Data.AP_SHOP_LOCATION_FIRST + slot_number,
        can_create=shop_slot_is_stocked(slot_number),
    )

# Zero 2's forms, for if Zero 2 stages in the seed
form_names = ["Energy Form", "Erase Form", "Defense Form", "Rise Form", "Power Form", "Active Form", "X Form"]
for form_number, form_name in enumerate(form_names):
    location_data_table[form_name] = MMZero3LocationData(
        region="Zero 2 Forms",
        address=Data.AP_LOC_FORM_FIRST + form_number,
        can_create=legacy_stages_on,
    )

# Location groups for `!hint` and tracker filtering.
location_categories: Dict[str, Container[int]] = {
    "Secret Disks": range(1, 181),
    "Chips": range(197, 206),
    "Subtanks": [221, 222, Data.AP_LOC_IMPORT_SUBTANK_FIRST, Data.AP_LOC_IMPORT_SUBTANK_FIRST + 1],
    "Weapons": range(226, 228),
    "1-UPs": [*range(Data.AP_LOC_EXLIFE_FIRST, Data.AP_LOC_EXLIFE_FIRST + Data.AP_EXLIFE_COUNT),
              *range(Data.AP_LOC_IMPORT_EXLIFE_FIRST, Data.AP_LOC_IMPORT_EXLIFE_FIRST + Data.AP_IMPORT_EXLIFE_COUNT)],
    "Minibosses": [*range(242, 253), *range(Data.AP_LOC_IMPORT_MINIBOSS_FIRST,
                                            Data.AP_LOC_IMPORT_MINIBOSS_FIRST + Data.AP_IMPORT_MINIBOSS_COUNT)],
    "Refights": range(Data.AP_LOC_IMPORT_REFIGHT_FIRST, Data.AP_LOC_IMPORT_REFIGHT_FIRST + 6),
    "Itemsanity": [*range(Data.AP_LOC_ITEMSANITY_FIRST, Data.AP_LOC_ITEMSANITY_FIRST + Data.AP_ITEMSANITY_COUNT),
                   *range(Data.AP_LOC_IMPORT_ITEMSANITY_FIRST,
                          Data.AP_LOC_IMPORT_ITEMSANITY_FIRST + Data.AP_IMPORT_ITEMSANITY_COUNT)],
    "Shop": range(Data.AP_SHOP_LOCATION_FIRST,
                  Data.AP_SHOP_LOCATION_FIRST + Data.AP_SHOP_SLOTS_MAX),
    "Forms": range(383, 391),
}


def build_location_name_groups() -> Dict[str, Set[str]]:
    """Location groups by stage and by type of check."""
    groups: Dict[str, Set[str]] = {}

    for name, data in location_data_table.items():
        # The base is three regions since its checks are gated on Story Progress,
        # but I still feel like a player asking resistance base is asking for all 3 together.
        stage = "Resistance Base" if data.region.startswith("Resistance Base") else data.region
        groups.setdefault(stage, set()).add(name)

        if name.startswith("Complete "):
            groups.setdefault("Stage Clears", set()).add(name)
        if name.startswith("A+ Rank Clear: "):
            groups.setdefault("A+ Rank Clears", set()).add(name)
        if "Cyber Elf" in name:
            groups.setdefault("Cyber Elves", set()).add(name)

        if data.address is None:
            continue
        for group, ids in location_categories.items():
            if data.address in ids:
                groups.setdefault(group, set()).add(name)

    return groups


location_name_groups = build_location_name_groups()

location_table = {name: data.address for name, data in location_data_table.items() if data.address is not None}
locked_locations = {name: data for name, data in location_data_table.items() if data.locked_item}
