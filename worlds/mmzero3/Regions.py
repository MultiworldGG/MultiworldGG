from typing import Dict, List, NamedTuple


class MMZero3RegionData(NamedTuple):
    connecting_regions: List[str] = []


region_data_table: Dict[str, MMZero3RegionData] = {
    "Menu": MMZero3RegionData([
        # Hub. Contains different checks based on game progress flags.
        "Resistance Base 1",
        "Resistance Base 2",
        "Resistance Base 3",

        # Intro
        "Derelict Spacecraft",

        # First 4 selectable main stages
        "Aegis Volcano Base",
        "Oceanic Highway Ruins",
        "Weapons Repair Factory",
        "Old Residential",

        # Intermission 1
        "Missile Factory",

        # Second 3
        "Twilight Desert",
        "Forest of Anatre",
        "Frontline Ice Base",

        # Intermission 2
        "Area X-2",

        #Final 4
        "Energy Facility",
        "Snowy Plains",
        "Sunken Library",
        "Giant Elevator",

        # Intermission 3
        "Sub Arcadia",

        # Final Level
        "Abandoned Research Laboratory",

        # Zero 2's forms, can be earned in any stage when a zero 2 stage exists in the seed.
        "Zero 2 Forms",

        # Legacy stages, with legacy_stages option:
        "Sand Wilderness",
        "Computer Zone",
        "Train",
        "Power Room",
        "Forest of Dysis",
        "Residential Area",
        "Bombardment Aircraft",
        "Forest of Notus",
        "Computer Zone 2",
        "Crystal Cave",
        "Shuttle Factory",
        "Neo Arcadia Temple",
        "Temple of Flame",
        "Temple of Ice",
        "Temple of Wind",
        "Yggdrasil",
    ]),

    "Resistance Base 1": MMZero3RegionData(),
    "Resistance Base 2": MMZero3RegionData(),
    "Resistance Base 3": MMZero3RegionData(),

    "Derelict Spacecraft": MMZero3RegionData(),

    "Aegis Volcano Base": MMZero3RegionData(),
    "Oceanic Highway Ruins": MMZero3RegionData(),
    "Weapons Repair Factory": MMZero3RegionData(),
    "Old Residential": MMZero3RegionData(),

    # Crea and Prea (two baby elves)
    "Missile Factory": MMZero3RegionData(),

    "Twilight Desert": MMZero3RegionData(),
    "Forest of Anatre": MMZero3RegionData(),
    "Frontline Ice Base": MMZero3RegionData(),

    # Copy X
    "Area X-2": MMZero3RegionData(),

    "Energy Facility": MMZero3RegionData(),
    "Snowy Plains": MMZero3RegionData(),
    "Sunken Library": MMZero3RegionData(),
    "Giant Elevator": MMZero3RegionData(),

    # Crea and Prea rematch (and shadow guy)
    "Sub Arcadia": MMZero3RegionData(),

    # Final stage
    "Abandoned Research Laboratory": MMZero3RegionData(),

    "Zero 2 Forms": MMZero3RegionData(),

    "Sand Wilderness": MMZero3RegionData(),
    "Computer Zone": MMZero3RegionData(),
    "Train": MMZero3RegionData(),
    "Power Room": MMZero3RegionData(),
    "Forest of Dysis": MMZero3RegionData(),
    "Residential Area": MMZero3RegionData(),
    "Bombardment Aircraft": MMZero3RegionData(),
    "Forest of Notus": MMZero3RegionData(),
    "Computer Zone 2": MMZero3RegionData(),
    "Crystal Cave": MMZero3RegionData(),
    "Shuttle Factory": MMZero3RegionData(),
    "Neo Arcadia Temple": MMZero3RegionData(),
    "Temple of Flame": MMZero3RegionData(),
    "Temple of Ice": MMZero3RegionData(),
    "Temple of Wind": MMZero3RegionData(),
    "Yggdrasil": MMZero3RegionData(),
}
